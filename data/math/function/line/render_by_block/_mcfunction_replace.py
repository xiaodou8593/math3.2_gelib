#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量替换 .mcfunction 里的指定行。

递归搜索指定目录（默认：本脚本所在目录）下所有 *.mcfunction，
把“某一行”替换成“另一行”。

两种匹配方式：
    1) 整行一致   —— 行的内容（忽略首尾空白）等于你输入的内容，整行换掉
    2) 行内片段   —— 行里包含该片段，就把片段替换掉（其余部分保留）

替换内容留空 = 删除该行。

交互用法（双击 .bat）：
    python _mcfunction_replace.py

命令行用法（不弹提示，适合批量/自动化）：
    python _mcfunction_replace.py "旧行内容" "新行内容"
    python _mcfunction_replace.py "旧" "新" --root math3.2 --contains --yes
    python _mcfunction_replace.py "旧行内容" --delete  # 删除这一行
    python _mcfunction_replace.py "旧" "新" --dry-run  # 只看预览不写盘

说明：整行替换时，新行按你输入的内容原样写入（不沿用原行的缩进），
      预览里会同时显示原行和新行，执行前请看一眼。
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SUFFIX = ".mcfunction"


# ---------------------------------------------------------------- 扫描 / 替换

@dataclass
class Match:
    path: Path
    lineno: int
    before: str      # 原行（不含换行符）
    after: str       # 新行（不含换行符）


def iter_mcfunctions(root: Path):
    for p in sorted(root.rglob(f"*{SUFFIX}")):
        if p.is_file():
            yield p


def read_lines(path: Path):
    """返回 (行列表[保留换行符], 是否有 BOM)；解码失败返回 (None, False)。"""
    raw = path.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    if has_bom:
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None, False
    return text.splitlines(keepends=True), has_bom


def split_eol(raw: str) -> tuple[str, str]:
    body = raw.rstrip("\r\n")
    return body, raw[len(body):]


def plan(root: Path, old: str, new: str, contains: bool) -> tuple[list[Match], list[str], int]:
    """扫描并生成待替换清单；返回 (清单, 跳过原因列表, 扫描文件数)。"""
    matches: list[Match] = []
    skipped: list[str] = []
    scanned = 0

    old_key = old if contains else old.strip()
    if not old_key:
        return matches, skipped, scanned

    for path in iter_mcfunctions(root):
        scanned += 1
        lines, _ = read_lines(path)
        if lines is None:
            skipped.append(f"{path}（不是 UTF-8 文本，已跳过）")
            continue

        for idx, raw in enumerate(lines, 1):
            body, eol = split_eol(raw)
            if contains:
                if old_key and old_key in body:
                    new_body = body.replace(old_key, new)
                    if new_body != body:
                        matches.append(Match(path, idx, body, new_body))
            else:
                if body.strip() == old_key:
                    matches.append(Match(path, idx, body, new))

    return matches, skipped, scanned


def apply(matches: list[Match]) -> tuple[int, int]:
    """按文件分组写回；返回 (改动文件数, 改动行数)。"""
    by_file: dict[Path, list[Match]] = {}
    for m in matches:
        by_file.setdefault(m.path, []).append(m)

    files_changed = 0
    lines_changed = 0

    for path, items in by_file.items():
        lines, has_bom = read_lines(path)
        if lines is None:      # 理论上不会发生（plan 阶段已过滤）
            continue

        # 从后往前改，行号不会错位
        for m in sorted(items, key=lambda x: x.lineno, reverse=True):
            i = m.lineno - 1
            _, eol = split_eol(lines[i])
            if m.after == "":
                del lines[i]                       # 空内容 = 删除整行
            else:
                lines[i] = m.after + eol           # 保留该行原来的换行符

        data = "".join(lines).encode("utf-8")
        if has_bom:
            data = b"\xef\xbb\xbf" + data
        path.write_bytes(data)
        files_changed += 1
        lines_changed += len(items)

    return files_changed, lines_changed


# ---------------------------------------------------------------- 预览 / 输出

def show_preview(root: Path, matches: list[Match], limit: int = 20) -> None:
    print()
    print(f"命中 {len(matches)} 行，分布在 {len({m.path for m in matches})} 个文件：")
    for m in matches[:limit]:
        try:
            rel = m.path.relative_to(root)
        except ValueError:
            rel = m.path
        print(f"  {rel}:{m.lineno}")
        print(f"      - {m.before}")
        print(f"      + {m.after if m.after else '（删除此行）'}")
    if len(matches) > limit:
        print(f"  ... 还有 {len(matches) - limit} 行未列出")


def report(root: Path, files_changed: int, lines_changed: int) -> None:
    print()
    print(f"完成：改动 {files_changed} 个文件、{lines_changed} 行（搜索根目录 {root}）")


# ---------------------------------------------------------------- 交互

def prompt_dir(default: Path) -> Path:
    while True:
        raw = input(f"搜索目录（回车 = {default}）：").strip().strip('"')
        root = default if not raw else Path(raw).expanduser().resolve()
        if root.is_dir():
            return root
        print(f"  ! 目录不存在：{root}")


def prompt_line(label: str, allow_empty: bool = False) -> str:
    while True:
        try:
            raw = input(label)
        except EOFError:
            return ""
        if raw.strip() or allow_empty:
            return raw.strip() if not allow_empty else raw.rstrip("\r\n")
        print("  ! 不能为空")


def prompt_mode() -> bool:
    while True:
        raw = input("匹配方式 [1] 整行一致（默认）  [2] 行内片段：").strip()
        if raw in ("", "1"):
            print("  → 整行一致")
            return False
        if raw == "2":
            print("  → 行内片段")
            return True
        print("  ! 请输入 1 或 2")


def wizard() -> int:
    print()
    print("=== mcfunction 批量替换 ===")
    print(f"递归搜索 *{SUFFIX}；替换内容留空 = 删除该行。")
    print()

    root = prompt_dir(SCRIPT_DIR)
    old = prompt_line("要查找的行内容：")
    new = input("替换为（留空 = 删除该行）：").rstrip("\r\n")
    contains = prompt_mode()

    if not old.strip():
        print("\n没有输入查找内容，已退出。")
        return 0

    if new.strip() == old.strip() and not contains:
        print("\n新旧内容相同，无需替换。")
        return 0

    matches, skipped, scanned = plan(root, old, new, contains)
    print(f"\n扫描了 {scanned} 个 *{SUFFIX} 文件。")
    for s in skipped:
        print(f"  ! {s}")

    if not matches:
        print(f"\n在 {root} 下没有找到匹配的行。")
        return 0

    show_preview(root, matches)
    try:
        ok = input("\n确认执行替换？(y/N) ").strip().lower()
    except EOFError:
        ok = ""
    if ok not in ("y", "yes"):
        print("已取消，未改动任何文件。")
        return 0

    files_changed, lines_changed = apply(matches)
    report(root, files_changed, lines_changed)
    return 0


# ---------------------------------------------------------------- 命令行

def main() -> int:
    if len(sys.argv) == 1:
        try:
            return wizard()
        finally:
            print()
            try:
                input("按回车键关闭窗口 ...")
            except (EOFError, KeyboardInterrupt):
                pass

    parser = argparse.ArgumentParser(
        description="递归替换 .mcfunction 里的指定行",
    )
    parser.add_argument("old", help="要查找的行内容（--contains 时为片段）")
    parser.add_argument("new", nargs="?", default=None, help="替换为的内容；用 --delete 时省略")
    parser.add_argument("--delete", action="store_true", help="删除匹配到的行（不需要 new）")
    parser.add_argument("--root", default=".", help="搜索根目录，默认当前目录")
    parser.add_argument("--contains", action="store_true", help="按行内片段替换，而不是整行")
    parser.add_argument("--yes", action="store_true", help="不询问确认，直接写盘")
    parser.add_argument("--dry-run", action="store_true", help="只打印预览，不写盘")
    args = parser.parse_args()

    if args.delete and args.new is not None:
        parser.error("--delete 和 new 不能同时指定")
    if not args.delete and args.new is None:
        parser.error("缺少替换内容：给出 new，或用 --delete 删除匹配行")
    new = "" if args.delete else args.new

    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        print(f"目录不存在：{root}", file=sys.stderr)
        return 1

    matches, skipped, scanned = plan(root, args.old, new, args.contains)
    print(f"扫描了 {scanned} 个 *{SUFFIX} 文件（根目录 {root}）")
    for s in skipped:
        print(f"跳过：{s}")

    if not matches:
        print(f"没有匹配的行（根目录 {root}）")
        return 0

    show_preview(root, matches)
    if args.dry_run:
        print("\n--dry-run：未写盘。")
        return 0
    if not args.yes:
        try:
            ok = input("\n确认执行替换？(y/N) ").strip().lower()
        except EOFError:
            ok = ""
        if ok not in ("y", "yes"):
            print("已取消，未改动任何文件。")
            return 0

    files_changed, lines_changed = apply(matches)
    report(root, files_changed, lines_changed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

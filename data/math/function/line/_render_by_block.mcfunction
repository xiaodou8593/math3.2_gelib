#math:line/_render_by_block
# 逐个方块渲染线
# 输入storage math:io render_command
# 需要以世界实体为执行者

data modify storage math:io sstemp_len set compute default float math:line/_norm_len
execute store result score sstemp_kx int run compute default float math:line/_norm_ux 10000
execute store result score sstemp_ky int run compute default float math:line/_norm_uy 10000
execute store result score sstemp_kz int run compute default float math:line/_norm_uz 10000

# 计算偏移方向
scoreboard players set sstemp_sx int 1
scoreboard players set sstemp_sy int 1
scoreboard players set sstemp_sz int 1
execute if score sstemp_kx int matches ..-1 run scoreboard players set sstemp_sx int -1
execute if score sstemp_ky int matches ..-1 run scoreboard players set sstemp_sy int -1
execute if score sstemp_kz int matches ..-1 run scoreboard players set sstemp_sz int -1

# 计算xyz方向单位长度
scoreboard players set sstemp_dx int 100000000
scoreboard players set sstemp_dy int 100000000
scoreboard players set sstemp_dz int 100000000
scoreboard players operation sstemp_dx int *= sstemp_sx int
scoreboard players operation sstemp_dy int *= sstemp_sy int
scoreboard players operation sstemp_dz int *= sstemp_sz int
scoreboard players operation sstemp_dx int /= sstemp_kx int
scoreboard players operation sstemp_dy int /= sstemp_ky int
scoreboard players operation sstemp_dz int /= sstemp_kz int

# 计算xyz方向初始步进距离
execute store result storage math:io xyz[0] double 0.0001 run scoreboard players operation sstemp_lx int = x int
execute store result storage math:io xyz[1] double 0.0001 run scoreboard players operation sstemp_ly int = y int
execute store result storage math:io xyz[2] double 0.0001 run scoreboard players operation sstemp_lz int = z int
data modify entity @s Pos set from storage math:io xyz
scoreboard players operation sstemp_lx int %= 10000 int
scoreboard players operation sstemp_ly int %= 10000 int
scoreboard players operation sstemp_lz int %= 10000 int
scoreboard players operation sstemp_lx int *= -1 int
scoreboard players operation sstemp_ly int *= -1 int
scoreboard players operation sstemp_lz int *= -1 int
execute if score sstemp_kx int matches 1.. run scoreboard players add sstemp_lx int 10000
execute if score sstemp_ky int matches 1.. run scoreboard players add sstemp_ly int 10000
execute if score sstemp_kz int matches 1.. run scoreboard players add sstemp_lz int 10000
scoreboard players operation sstemp_lx int *= 10000 int
scoreboard players operation sstemp_ly int *= 10000 int
scoreboard players operation sstemp_lz int *= 10000 int
scoreboard players operation sstemp_lx int /= sstemp_kx int
scoreboard players operation sstemp_ly int /= sstemp_ky int
scoreboard players operation sstemp_lz int /= sstemp_kz int
execute if score sstemp_kx int matches 0 run scoreboard players set sstemp_lx int 2147483647
execute if score sstemp_ky int matches 0 run scoreboard players set sstemp_ly int 2147483647
execute if score sstemp_kz int matches 0 run scoreboard players set sstemp_lz int 2147483647

# 选择分支进入递归
execute store result storage math:io sx int 1 run scoreboard players get sstemp_sx int
execute store result storage math:io sy int 1 run scoreboard players get sstemp_sy int
execute store result storage math:io sz int 1 run scoreboard players get sstemp_sz int
execute store result score sstemp_max int run data get storage math:io sstemp_len
execute at @s align xyz positioned ~0.5 ~0.5 ~0.5 run function math:line/render_by_block/search with storage math:io {}

# 区块安全
tp @s 0 0 0
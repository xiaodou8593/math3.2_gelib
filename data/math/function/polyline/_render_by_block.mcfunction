#math:polyline/_render_by_block
# 逐个方块渲染线段
# 输入storage math:io render_command
# 需要以世界实体为执行者

data modify storage math:io temp set from storage math:io points
execute store result score sssloop int run data get storage math:io temp
execute if score sssloop int matches 2.. run function math:polyline/render_by_block_loop
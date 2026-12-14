#math:polyline/render_by_block_loop
# math:polyline/_render_by_block调用

# 构造一条math:line
execute store result score x int run data get storage math:io temp[0][0] 10000
execute store result score y int run data get storage math:io temp[0][1] 10000
execute store result score z int run data get storage math:io temp[0][2] 10000
execute store result score line_dx int run data get storage math:io temp[1][0] 10000
execute store result score line_dy int run data get storage math:io temp[1][1] 10000
execute store result score line_dz int run data get storage math:io temp[1][2] 10000
function math:line/_render_by_block

data remove storage math:io temp[0]
scoreboard players remove sssloop int 1
execute if score sssloop int matches 2.. run function math:polyline/render_by_block_loop
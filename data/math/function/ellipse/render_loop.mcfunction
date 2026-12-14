#math:ellipse/render_loop
# math:ellipse/_render调用

# 计算sstemp_x, sstemp_z
execute store result score sstemp_x int run compute default float math:ellipse/_calc_sx
execute store result score sstemp_z int run compute default float math:ellipse/_calc_sz
execute store result storage math:io xyz[0] double 0.0001 run scoreboard players operation sstemp_x int += x int
execute store result storage math:io xyz[2] double 0.0001 run scoreboard players operation sstemp_z int += z int
data modify entity @s Pos set from storage math:io xyz
execute at @s run function math:render_run with storage math:io {}

scoreboard players remove ssloop int 1
execute if score ssloop int matches 1.. run function math:ellipse/render_loop
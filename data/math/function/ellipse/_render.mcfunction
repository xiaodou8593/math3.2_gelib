#math:ellipse/_render
# 渲染椭圆
# 输入采样点数量<inp,int>
# 输入storage math:io render_command
# 传入世界实体为执行者

execute store result storage math:io xyz[1] double 0.0001 run scoreboard players get y int

scoreboard players operation ssloop int = inp int
execute if score ssloop int matches 1.. run function math:ellipse/render_loop
#math:polyline/_render
# 渲染线段
# 输入storage math:io render_command
# 输入<render_density,int>控制渲染精细度
# 需要以世界实体为执行者

data modify storage math:io temp set from storage math:io points
execute store result score sssloop int run data get storage math:io temp
execute if score sssloop int matches 2.. run function math:polyline/render_loop
#math:ellipse/_to_uvec
# 计算椭圆上一点的射线方向向量
# 输出math:uvec{...}

execute store result score uvec_x int run compute default float math:ellipse/_norm_x 10000
execute store result score uvec_z int run compute default float math:ellipse/_norm_z 10000
scoreboard players set uvec_y int 0
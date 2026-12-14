#math:line/render_by_block/-1_-1_-1/init
# math:line/render_by_block/search调用

function math:render_run with storage math:io {}

execute if score sstemp_lx int < sstemp_ly int if score sstemp_lx int < sstemp_lz int positioned ~-1 ~ ~ run return run function math:line/render_by_block/-1_-1_-1/loop_x
execute if score sstemp_ly int < sstemp_lz int positioned ~ ~-1 ~ run return run function math:line/render_by_block/-1_-1_-1/loop_y
execute positioned ~ ~ ~-1 run function math:line/render_by_block/-1_-1_-1/loop_z
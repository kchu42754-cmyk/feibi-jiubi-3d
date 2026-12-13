# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
sub('motion')
sc.render.film_transparent=False
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=1
sc.render.resolution_percentage=100
sc.render.resolution_x=590;sc.render.resolution_y=700;sc.eevee.taa_render_samples=8
cam=sc.camera
cam.data.ortho_scale=1.30
def render_sample(f,n):
    sc.frame_set(f)
    sc.render.filepath=str(QA/(n+'.png'))
    bpy.ops.render.render(write_still=True)
wave_motion()
for f in [1,7,8,13,19,43,67,102,103,115,132]:
    render_sample(f,'f%d'%f)
    print('testpose',f,rig['表情'],rig['眨眼'],[k for k in ('微笑 | 脸颊','闭眼笑 | 脸颊','气鼓鼓 | 脸颊','星星眼 | 脸颊') if not bpy.data.objects[k].hide_render])


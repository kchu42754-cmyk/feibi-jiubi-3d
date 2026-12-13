# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
sub('motion')
sc.render.resolution_percentage=100
sc.render.resolution_x=1800;sc.render.resolution_y=2160;sc.eevee.taa_render_samples=40
cam=sc.camera
cam.data.ortho_scale=1.31
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=1
def store_rig(suffix):
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    sc.render.filepath='//../02_预览/单帧重渲.png'
    sc.frame_set(1)
    update()
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.wm.save_as_mainfile(filepath=str(DIR/'01_工程'/('菲比啾比_'+suffix+'.blend')),compress=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    print('STORED',suffix)
sc.render.film_transparent=True
store_rig('骨骼')
wave_motion()
sc.render.film_transparent=False
store_rig('动作示范')
if 'still' in ARGS:
    for f,title in [(19,'02_星星眼托脸'),(67,'03_闭眼抬脚'),(115,'04_气鼓鼓')]:
        sc.frame_set(f)
        sc.render.film_transparent=True
        sc.render.filepath=str(DIR/'02_预览'/(title+'.png'))
        bpy.ops.render.render(write_still=True)


# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Render a small pose sheet from evaluated geometry, without changing the source .blend."""
import bpy,os
from pathlib import Path
from math import pi
from mathutils import Matrix,Vector
DIR=Path(__file__).resolve().parent.parent
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
stage=bpy.data.scenes.new('演示图')
stage.render.resolution_percentage=100
stage.render.engine='BLENDER_EEVEE_NEXT';stage.eevee.taa_render_samples=32
stage.render.filter_size=.94
stage.view_settings.view_transform='Standard';stage.view_settings.look='None'
stage.world=sc.world.copy();stage.world.use_nodes=True
bg=stage.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=1
camera=bpy.data.cameras.new('图册相机');cam=bpy.data.objects.new('图册相机',camera)
stage.collection.objects.link(cam);stage.camera=cam
cam.location=(0,-5,.53);cam.rotation_euler=(pi*.5,0,0);camera.type='ORTHO'
def pose(f,x):
    sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    for src in sc.objects:
        if src.type!='MESH' or src.hide_render:continue
        obj=src.evaluated_get(dg)
        mesh=bpy.data.meshes.new_from_object(obj,depsgraph=dg)
        show=bpy.data.objects.new('造型',mesh);stage.collection.objects.link(show)
        show.matrix_world=Matrix.Translation((x,0,0))@obj.matrix_world
def render(title,w,h,scale):
    camera.ortho_scale=scale
    stage.render.resolution_x=w;stage.render.resolution_y=h
    stage.render.filepath=str(DIR/'02_预览'/title)
    bpy.ops.render.render(write_still=True,scene=stage.name)
    bpy.context.window.scene=sc
def wipe():
    for ob in list(stage.objects):
        if ob!=cam:bpy.data.objects.remove(ob,do_unlink=True)
def line(name,points,colour,width):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=width;c.bevel_resolution=3
    s=c.splines.new('POLY');s.points.add(len(points)-1)
    for p,co in zip(s.points,points):p.co=(*co,1)
    m=bpy.data.materials.new('控制器');m.use_nodes=True
    n=m.node_tree.nodes;n.clear();out=n.new('ShaderNodeOutputMaterial');emit=n.new('ShaderNodeEmission')
    emit.inputs[0].default_value=(*colour,1);m.node_tree.links.new(emit.outputs[0],out.inputs[0]);c.materials.append(m)
    ob=bpy.data.objects.new(name,c);stage.collection.objects.link(ob)
for x,f in [(-.945,67),(0,115),(.945,43)]:pose(f,x)
render('00_动作一览.png',3660,1550,3.114)
wipe()
pose(1,0)
for b in rig.pose.bones:
    if not b.custom_shape or not any(cc.is_visible for cc in b.bone.collections):continue
    shape=b.custom_shape.data
    clr={'Root':(.86,.35,.016),'Head':(.34,.055,.84)}.get(b.name,
        (.024,.31,.91) if b.name.endswith('.L') else (.96,.044,.165) if b.name.endswith('.R') else (.92,.37,.027))
    points=[]
    for e in shape.edges:
        i,j=e.vertices
        if not points:points.append(b.matrix@shape.vertices[i].co)
        points.append(b.matrix@shape.vertices[j].co)
        if j<i:
            coords=[(p.x,-.59,p.z) for p in points]
            if max(p[2] for p in coords)-min(p[2] for p in coords)>.01:
                line(b.name,coords,clr,.0024)
            points=[]
render('05_基础控制器示意.png',1680,1920,1.31)


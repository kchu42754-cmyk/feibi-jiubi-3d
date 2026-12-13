# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Export an engine-neutral collision preset for the T-pose FBXs.
All coordinates are explicit bind-space points, so bone-axis conversions on
FBX import do not change the intended anchor locations or lengths.
"""
import bpy,os,sys,csv,json
from pathlib import Path
from mathutils import Vector
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
import jubi_physics as j
out=src.parent
arm=j.getrig(bpy.context.scene)
with open(out/'骨骼对照.csv',encoding='utf-8-sig') as f:
    names={r['Blender']:r['FBX'] for r in csv.DictReader(f) if r['FBX']}
def point(v):return [round(v.x,7),round(v.z,7),round(-v.y,7)]
def export_pt(b,p):
    if b.split('.')[0] not in ('Arm','Forearm','Hand'):return point(p)
    sign=1 if b.endswith('L') else -1
    d=b[-2:];base=arm.data.bones['Arm'+d].head_local.copy()
    for joint in ['Arm','Forearm','Hand']:
        bone=arm.data.bones[joint+d]
        direction=Vector((sign,0.,0.))
        if b==bone.name:
            rot=(bone.tail_local-bone.head_local).rotation_difference(direction)
            return point(base+rot@(p-bone.head_local))
        base+=direction*bone.length
data={'model':'Jubi T-pose','units':'metres','space':'T-pose model space. X character left, Y up, Z forward. End points denote capsule sphere centres. Convert points to bone-local coordinates in the target rig at bind time.',
      'timing':{'target_hz':96,'constraint_iterations':5},'margin':.003,
      'layers':{'hair':['limbs','torso','hem','ground'],'hem':['limbs','ground']},
      'capsules':[],'chains':[],'neighbour_pairs':[]}
for title,n,a,b,r,mask in j.collision_shapes(arm):
    data['capsules'].append(dict(bone=names[n],a=export_pt(n,a),b=export_pt(n,b),radius=r,layer='torso' if mask==1 else 'limbs'))
for chain in j.H+[[k] for k in j.S]:
    ishair=len(chain)==3
    row={'group':'hair' if ishair else 'hem','segments':[]}
    for idx,n in enumerate(chain):
        bone=arm.data.bones[n]
        row['segments'].append({'bone':names[n],'parent':names[bone.parent.name],'head':point(bone.head_local),'tail':point(bone.tail_local),
            'contact_radius':j.radius(n),'stiffness_s2':[150,168,178][idx] if ishair else 310,
            'drag_s':10.3 if ishair else 14.2,'effective_gravity':1.7 if ishair else 1.1,
            'swing_degrees':[24,24,28][idx] if ishair else 32})
    data['chains'].append(row)
for i in range(12):data['neighbour_pairs'].append([names[j.HAIR[i]],names[j.HAIR[i+3]],.020])
for i in range(8):data['neighbour_pairs'].append([names[j.S[i]],names[j.S[(i+1)%8]],.013])
path=out/'06_Game'/'Jubi_Physics.json'
path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
for suffix in ('Hat','Bare'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path.parent/suffix/('Jubi_'+suffix+'.fbx')))
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    def coord(name):return point(rig.matrix_world@rig.pose.bones[name].head)
    assert all(o['bone'] in rig.data.bones for o in data['capsules'])
    for chain in data['chains']:
        for seg in chain['segments']:
            assert (Vector(coord(seg['bone']))-Vector(seg['head'])).length<.0001
            assert rig.data.bones[seg['bone']].parent.name==seg['parent']
    for row in data['capsules']:
        n=row['bone']
        if n.endswith('Arm'):
            assert (Vector(row['a'])-Vector(coord(n))).length<.011
    print('T POSE PRESET PASS',suffix)


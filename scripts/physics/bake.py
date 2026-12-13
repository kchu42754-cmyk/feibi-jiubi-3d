# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Retarget the evaluated Blender armature. Sample at 30 Hz for VMD and FBX."""
from mathutils import Quaternion
with bpy.data.libraries.load(str(DIR/'01_工程'/'菲比啾比_动作示范.blend')) as (lib,received):
    received.actions=[k for k in lib.actions if '小步舞' in k]
assert len(received.actions)==1
rig.animation_data_create().action=received.actions[0]
jpSim.active_constraints(rig,False)
def qconvert(q):
    return -q.x,-q.z,-q.y,q.w
def sj(s,n):
    a=s.encode('cp932')
    assert len(a)<=n
    return a.ljust(n,b'\0')
linear=bytes([20]*8+[107]*8)
curve=b''.join(linear[k:]+bytes(k) for k in range(4))
rows=[];live=[];mrows=[];samples=[];prev={}
gameinv={n:gameRest[n].to_quaternion().inverted() for n in game}
pminv={n:pmRest[n].to_quaternion().inverted() for n in order}
for frame in range(181):
    t=frame*.8+1
    sc.frame_set(int(t),subframe=t-int(t))
    src=rig.pose.bones
    deform={n:(src[n].matrix.to_quaternion()@src[n].bone.matrix_local.to_quaternion().inverted()).normalized() for n in order}
    move=src['Hips'].head-src['Hips'].bone.head_local
    gameq={n:deform[n]@gameinv[n] for n in game}
    vq={n:deform[n]@pminv[n] for n in order}
    vq['Center']=deform['Hips'];vq['Groove']=deform['Hips']
    travel={'Center':move+(deform['Hips']@Vector((0,0,-.013)))-Vector((0,0,-.013))}
    for d in ('.R','.L'):
        vq['FootBase'+d]=Quaternion()
        vq['FootIK'+d]=deform['Foot'+d]
        vq['ToeIK'+d]=deform['Foot'+d]
        travel['FootIK'+d]=src['FootIK'+d].head-src['FootIK'+d].bone.head_local
    if hat:
        for n in seq:
            parent=pmxbones[n][2]
            q=(vq[parent].inverted()@vq[n]) if parent else vq[n].copy()
            q.normalize()
            if n in prev and q.dot(prev[n])<0:q.negate()
            prev[n]=q.copy()
            if n.startswith(('FootBase','ToeIK')) or n in ('Root','Groove','Eyes'):continue
            pos=pm(travel.get(n,(0,0,0)))
            rows.append(struct.pack('<15sI3f4f64s',sj(jp[n],15),frame,*pos,*qconvert(q),curve))
            if n not in controls:live.append(rows[-1])
    b=rig['眨眼'];h=rig['视线左右']*(1.-b);v=rig['视线上下']*(1.-b)
    values=[b,rig['张嘴'],max(0,-h),max(0,h),max(0,v),max(0,-v)]
    samples.append((move.copy(),gameq,values))
    if hat:
        for n,value in zip(jpkeys,values):mrows.append(struct.pack('<15sIf',sj(n,15),frame,value))
if hat:
    for filename,stream in [('Jubi_Step.vmd',live),('Jubi_Baked.vmd',rows)]:
      with open(DIR/'05_MMD'/filename,'wb') as f:
        f.write(struct.pack('<30s20sI',b'Vocaloid Motion Data 0002',sj('菲比啾比',20),len(stream)))
        f.writelines(stream);f.write(struct.pack('<I',len(mrows)));f.writelines(mrows)
        f.write(struct.pack('<IIII',0,0,0,0))
    print('VMD',len(rows),len(mrows))
sc.frame_set(1)


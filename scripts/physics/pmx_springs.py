# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Write PMX 2.0 native 6-DOF springs. All setup positions are in PMX bind pose."""
import json
sys.path.insert(0,str(SRC))
import jubi_physics as jpSim
controls=jpSim.DYN
bodies=[];links=[];rb={}
def xyz3(v):return tuple(float(x) for x in v)
def body(key,n,a,b,r,group,mode=0,mass=0,lind=.7,angd=.75):
    # Bit set means this pair may collide. Anchors, same-layer neighbours
    # and the upper torso vs hem are excluded.
    masks=[4,12,11,6,0]
    rb[key]=len(bodies)
    u=b-a;center=(a+b)*.5
    rot=Vector((0.,0.,0.))
    if u.length>1.e-6:
        q=Vector((0.,0.,1.)).rotation_difference(u.normalized())
        rot=Vector(q.to_euler('YXZ'))
    bodies.append((key,n,group,masks[group],0 if u.length<1e-6 else 2,(r*12.5,u.length*12.5,0),pm(center),pm(rot,-1),mass,lind,angd,.0,.4,mode))
def joint(k,i,j,p,ang,rot_stiff,dist=(0,0,0),stiff=(0,0,0)):
    # Translation in PMX units, rotation in radians. All constraints use the model axes.
    extent=pm(Vector(dist));angle=pm(Vector(ang),math.pi/180.)
    links.append((k,rb[i],rb[j],pm(p),[0,0,0],-extent,extent,-angle,angle,pm(Vector(stiff),1),pm(Vector(rot_stiff),1)))
for i,(label,bn,a,b,r,mask) in enumerate(jpSim.collision_shapes(rig)):
    transform=pmRest[bn]
    body('Body%02d'%i,bn,transform@a,transform@b,r,0 if mask==1 else 1)
for key,bn in [('Crown','Head'),('Belt','Hem')]:
    pos=pmxbones[bn][0]
    body(key,bn,pos,pos,.007,4)
for n in controls:
    a,b,parent=pmxbones[n]
    hair=n in jpSim.HAIR
    idx=jpSim.HAIR.index(n)%3 if hair else 0
    # Small distal contact bodies sit entirely behind the head.
    location=a.lerp(b,.88 if hair else .98)
    r=jpSim.radius(n)
    body(n,n,location,location,r,2 if hair else 3,2,[.42,.31,.22][idx] if hair else .24,.78 if hair else .82,.82 if hair else .86)
    prev='Crown' if hair and not idx else parent if hair else 'Belt'
    if hair:
        joint(n,prev,n,a,[(13,18,9),(14,17,9),(17,19,10)][idx],[(11,10,6),(7,7,4),(4,4,3)][idx])
    else:joint(n,prev,n,a,(21,21,12),(14,14,9))
for i in range(12):
    n1,n2=jpSim.HAIR[i],jpSim.HAIR[i+3]
    p=(pmxbones[n1][1]+pmxbones[n2][1])*.5
    joint('Weft%02d'%i,n1,n2,p,(19,22,17),(1,1,1),(.022,.023,.018),(8,9,8))
for i in range(8):
    n1,n2=jpSim.S[i],jpSim.S[(i+1)%8]
    p=(pmxbones[n1][1]+pmxbones[n2][1])*.5
    joint('Seam%02d'%i,n1,n2,p,(28,28,19),(1,1,1),(.025,.025,.019),(9,9,8))
pack('i',len(bodies))
for key,bn,grp,mask,typ,size3,location,rotation,mass,ld,ad,restitution,friction,mode in bodies:
    titles(jp[bn]+'剛体' if bn in controls else key,key)
    pack('iBHB3f3f3f5fB',bi[bn],grp,mask,typ,*size3,*location,*rotation,mass,ld,ad,restitution,friction,mode)
pack('i',len(links))
for k,i1,i2,*values in links:
    titles(k,k)
    pack('Bii',0,i1,i2)
    for v in values:pack('3f',*v)
print('PHYSICS',len(bodies),'bodies',len(links),'joints')
if hat:
    config={'coordinates':'Blender armature rest space XYZ, metres, Z up, front -Y. Capsule endpoints denote sphere centres.',
        'body_capsules':[dict(label=label,bone=bn,a=xyz3(a),b=xyz3(b),radius=r,affects=['hair','hem'] if mask==3 else ['hair']) for label,bn,a,b,r,mask in jpSim.collision_shapes(rig)],
        'chains':jpSim.H+[[n] for n in jpSim.S],
        'particles':[dict(bone=n,tail=xyz3(rig.data.bones[n].tail_local),radius=jpSim.radius(n)) for n in controls],
        'physics_groups':{'PMX':{'0':'torso','1':'limbs','2':'hair','3':'hem','4':'anchors'}},
        'spring_joints':[dict(name=key,bodyA=bodies[ia][0],bodyB=bodies[ib][0],anchor_pmx=xyz3(pos),max_translation_pmx=xyz3(mx),max_rotation_rad_pmx=xyz3(ma),spring_translation_pmx=xyz3(st),spring_rotation_pmx=xyz3(sr)) for key,ia,ib,pos,rot,mn,mx,mi,ma,st,sr in links]}
    (DIR/'03_物理设置'/'碰撞体与关节.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')


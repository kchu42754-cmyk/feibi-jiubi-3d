# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Binary PMX 2.0 skin and morph export. No runtime dependency on Blender drivers."""
def pm(v,k=12.5):
    return np.asarray(v)[...,[0,2,1]]*k
pmxbones,px,pmRest=pose(45)
a,b,parent=pmxbones['Spine']
pmxbones['Spine']=a,b,'Groove'
# Insert roll axes into the arm chain, keeping each wrist on the twist axis.
for d in ('.R','.L'):
    for n,parent in [('Forearm','ArmTwist'),('Hand','ForearmTwist')]:
        a,b,_=pmxbones[n+d]
        pmxbones[n+d]=a,b,parent+d
    foot=pmxbones['Foot'+d][0];toe=pmxbones['Toes'+d][0]
    basepoint=Vector((foot.x,foot.y,.002))
    pmxbones['FootBase'+d]=(basepoint,basepoint+Vector((0,.048,0)),'Root')
    pmxbones['FootIK'+d]=(foot,foot+Vector((0,.082,0)),'FootBase'+d)
    pmxbones['ToeIK'+d]=(toe,toe+Vector((0,-.053,0)),'FootIK'+d)
# Topological sort after moving the wrist and elbow below their respective twists.
seq=[]
while len(seq)<len(pmxbones):
    old=len(seq)
    for n,(_,_,par) in pmxbones.items():
        if n not in seq and (not par or par in seq):seq.append(n)
    assert len(seq)>old
bi={n:i for i,n in enumerate(seq)}
assert len({jp[k] for k in seq})==len(seq)
verts=np.column_stack([tri.ravel(),np.rint(uv.reshape(-1,2)*size*2).astype(int)])
un,ix=np.unique(verts,axis=0,return_inverse=True)
ref=un[:,0]
coords=un[:,1:]/(2*size)
faces=ix.reshape(-1,3)[:,::-1].astype('<u4')
tmp=mesh_data(px)
norm=get(tmp.vertices,'normal',3)
bpy.data.meshes.remove(tmp)
norm[np.linalg.norm(norm,axis=1)<.01]=[0,-1,0]
dtype=[('p','<f4',3),('n','<f4',3),('uv','<f4',2),('typ','u1'),('j','<i4',4),('w','<f4',4),('edge','<f4')]
vs=np.zeros(len(ref),dtype)
vs['p']=pm(px[ref]);vs['n']=pm(norm[ref],1);vs['uv']=coords
vs['typ']=2
vs['j']=np.array([bi[n] for n in order])[J[ref]]
vs['w']=W[ref];vs['edge']=0.
# BDEF4. Fill zero slots with a valid influencing index.
for i in range(1,4):vs['j'][:,i]=np.where(vs['w'][:,i]>0,vs['j'][:,i],vs['j'][:,0])
assert np.isfinite(vs['p']).all() and faces.max()<len(vs)
f=open(mmd/('Jubi_'+tag+'.pmx'),'wb')
def pack(fmt,*args):f.write(struct.pack('<'+fmt,*args))
def string(v):
    enc=v.encode('utf-16-le')
    pack('i',len(enc));f.write(enc)
def titles(j,e):string(j);string(e)
f.write(b'PMX ')
pack('f9B',2.,8,0,0,4,4,4,4,4,4)
titles('菲比啾比','Jubi '+tag)
titles('菲比啾比 ／ 非公式ファン作品 ／ モデルの商用利用禁止 ／ CC BY-NC-SA 4.0（第三者の権利を除く）','Unofficial fan work by kchu42754-cmyk. CC BY-NC-SA 4.0 for contributed material only. Third-party rights excluded. https://github.com/kchu42754-cmyk/feibi-jiubi-3d')
pack('i',len(vs));f.write(vs.tobytes())
pack('i',faces.size);f.write(faces.tobytes())
pack('i',1);string(tex)
pack('i',1);titles('彩色','JubiPaint')
pack('4f3ff3fB',1.,1.,1.,1.,0.,0.,0.,1.,.5,.5,.5,0)
pack('5fiiBBi',0.,0.,0.,0.,0.,0,-1,0,0,-1)
string('');pack('i',faces.size)
pack('i',len(seq))
for n in seq:
    a,b,parent=pmxbones[n]
    ik=n.startswith(('FootIK','ToeIK'))
    movable=ik or n in ('Root','Center','Groove') or n.startswith('FootBase')
    twist='Twist' in n
    flags=0x1a | (4 if movable else 0) | (32 if ik else 0) | (1024 if twist else 0)
    titles(jp[n],n)
    layer=2 if n.startswith('ToeIK') else 1 if n.startswith('FootIK') else 0
    pack('3fiiH3f',*pm(a),bi.get(parent,-1),layer,flags,*pm(b-a))
    if twist:pack('3f',*pm((b-a).normalized(),1))
    if ik:
        d=n[-2:]
        if n.startswith('FootIK'):
            pack('iifi',bi['Foot'+d],48,.7,2)
            pack('iB6f',bi['Shin'+d],1,-3.10,0.,0.,-.002,0.,0.)
            pack('iB',bi['Thigh'+d],0)
        else:
            pack('iifi',bi['Toes'+d],12,.72,1)
            pack('iB',bi['Foot'+d],0)
jpkeys=['まばたき','あ','左見る','右見る','上見る','下見る']
pack('i',len(morphs))
for i,k in enumerate(morphs):
    titles(jpkeys[i],k)
    dd=pm(delta[ref,i])
    good=np.flatnonzero(np.linalg.norm(dd,axis=1)>1e-7)
    assert len(good)>0
    targets=np.empty(len(good),[('i','<u4'),('p','<f4',3)])
    targets['i']=good;targets['p']=dd[good]
    pack('BBi',3 if i==1 else 2,1,len(good));f.write(targets.tobytes())
panels=[('Root','Root',['Root']),('表情','Exp',morphs),('体','Body',[]),('ＩＫ','IK',[]),('腕','Arms',[]),('足','Legs',[]),('髪','Hair',[]),('服','Cloth',[])]
for n in seq[1:]:
    idx=2
    if n.startswith(('FootBase','FootIK','ToeIK')):idx=3
    elif n.startswith(('Arm','Shoulder','Forearm','Hand','Thumb','Fingers')):idx=4
    elif n.startswith(('Thigh','Shin','Foot','Toes')):idx=5
    elif n.startswith(('Hair','Temple','Fringe')):idx=6
    elif n.startswith(('Hem','Charm','Sash','Scarf','Hat')):idx=7
    panels[idx][2].append(n)
pack('i',len(panels))
for i,(ja,en,items) in enumerate(panels):
    titles(ja,en)
    pack('Bi',int(i<2),len(items))
    for item in items:pack('Bi',int(i==1),morphs.index(item) if i==1 else bi[item])
sub('pmx_springs')
f.close()
print('PMX',tag,len(seq),len(vs),len(faces),len(morphs))


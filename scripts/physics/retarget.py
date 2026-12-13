# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Generate the two retargeting assets from the neutral .blend in Blender 4.5.
Reduce only complete grid intervals. Keep the same ordering for ink and colour.
Run with -- hat or -- bare. No third-party modules are required by the exporter.
"""
import os,sys,bpy,math,struct,csv,zlib,shutil
from mathutils import Vector, Matrix
from pathlib import Path
import numpy as np
SRC=Path(__file__).resolve().parent
DIR=SRC.parent
QA=Path(os.environ.get('PHOEBE_QA',str(DIR/'02_预览')))
hat='bare' not in sys.argv
tag='Hat' if hat else 'Bare'
folder=DIR/'06_Game'/tag
mmd=DIR/'05_MMD'/tag
for path in [folder,mmd]:path.mkdir(exist_ok=True,parents=True)
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
rig['戴帽']=int(hat);rig.update_tag();sc.frame_set(1)
bpy.context.view_layer.update()
def sub(fn):
    p=SRC/(fn+'.py')
    exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),globals())
def get(seq,key,n,dtype=np.float32):
    a=np.empty(len(seq)*n,dtype);seq.foreach_get(key,a)
    return a.reshape(len(seq),n)
def png(path,img):
    def chunk(t,d):
        return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    h,w,_=img.shape
    data=b''.join(bytes([0])+r.tobytes() for r in img)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(data,8))+chunk(b'IEND',b''))
# Atlas charts are indexed by the ORIGINAL ring lattice. Each chart has an
# edge gutter. The two sides of a painted cuff seam get independent texels.
size=2048
atlas=np.full((size,size,3),255,np.uint8)
X=Y=bottom=0
def chart(rgb,ij):
    global X,Y,bottom
    pad=5;h,w,_=rgb.shape
    if X+2*pad+w>=size:X=0;Y=bottom
    assert Y+h+pad*2<=size
    atlas[Y:Y+h+pad*2,X:X+w+pad*2]=np.pad(rgb,((pad,pad),(pad,pad),(0,0)),mode='edge')
    ij=ij+[X+pad+.5,Y+pad+.5]
    X+=w+pad*2;bottom=max(bottom,Y+h+pad*2)
    return ij/size
def shape(o):
    m=o.data;n=len(m.vertices)
    m.calc_loop_triangles()
    tri=get(m.loop_triangles,'vertices',3,np.int32)
    col=m.color_attributes['Paint']
    colors=np.rint(255*get(col.data,'color_srgb',4)[:,:3]).astype(np.uint8)
    q=next((list(f.vertices) for f in m.polygons if len(f.vertices)==4),None)
    if not q:
        uv=chart(colors[None,:,:],np.stack((tri,tri*0),axis=2))
        return np.arange(n),tri,uv,colors[tri]
    C=max(q)-min(q)-1
    R,disc=divmod(n,C)
    assert disc in [0,1]
    name=o.name.split('  /')[0]
    dr,dc=3,3 if C>=24 else 2 if C>=14 else 1
    if name.startswith('刘海 • 锯齿'):dr,dc=3,2
    if name.startswith('帽带 • 十八'):dr,dc=3,1
    if name.startswith('帽檐'):dr,dc=3,2 if C>=15 else 1
    if name.startswith('外套'):dr,dc=2,4
    if name.startswith('蓝领巾 • 燕尾'):dr,dc=2,2
    if name.startswith('长发'):dr,dc=2,3
    if name.startswith(('圆肩','短袜')):dr,dc=2,3
    if name.startswith('微笑 | 脸颊'):dr,dc=2,2
    if name.startswith('摘帽'):dr,dc=2,2
    if disc:dr,dc=2,2
    # Strip boundaries are preserved at every jump of corner colour.
    rows=set(range(0,R,dr))|{R-1}
    if col.domain=='CORNER':
        # Establish the previous and next colours on every ring. For the
        # wavy band the discontinuities are across columns instead.
        transpose=name.startswith('帽带 • 十八')
        width=R if transpose else C
        height=C if transpose else R
        vid=get(m.loops,'vertex_index',1,np.int32)[:,0]
        rr=vid%C if transpose else vid//C
        cc=vid//C if transpose else vid%C
        lengths=get(m.polygons,'loop_total',1,np.int32)[:,0]
        start=np.cumsum(lengths)-lengths
        q4=np.repeat(lengths==4,lengths)
        rr_min=np.repeat(np.minimum.reduceat(rr,start),lengths)
        rr_max=np.repeat(np.maximum.reduceat(rr,start),lengths)
        before=(rr!=rr_min)&q4
        after=(rr!=rr_max)&q4
        def table(where):
            a=np.zeros((height,width,3),np.uint8)
            a[rr[where],cc[where]]=colors[where]
            return a
        lo=table(before);hi=table(after)
        lo[0]=hi[0];hi[-1]=lo[-1]
        if transpose:hi[-1]=lo[-1]=hi[0]
        breaks=np.max(np.abs(lo.astype(int)-hi),axis=(1,2))>3
        if not transpose:rows.update(np.flatnonzero(breaks))
    rows=sorted(rows)
    cols=list(range(0,C,dc))
    if C%dc:cols=np.rint(np.arange(round(C/dc))*C/round(C/dc)).astype(int).tolist()
    if name.startswith('刘海 • 锯齿'):cols=sorted(set(cols)|{1,35,36,53})
    if name.startswith(('长发','蓝领巾 • 燕尾')):
        cols=sorted(set(cols)|{C//4,3*C//4})
    def remap(k,keep):
        return np.array(keep)[np.searchsorted(keep,np.arange(k),side='right')-1]
    ids=np.arange(n)-disc
    rem=disc+remap(R,rows)[ids//C]*C+remap(C,cols)[ids%C]
    if disc:rem[0]=0
    t=rem[tri]
    ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,2]!=t[:,0])
    t=t[ok]
    old,new=np.unique(t,return_inverse=True)
    new=new.reshape(-1,3)
    r,c=np.divmod(np.maximum(t-disc,0),C)
    if disc:
        c[t==0]=np.tile(c.max(1)[:,None],(1,3))[t==0]
        r+=1;r[t==0]=0
    def seam(a,k):
        wrap=(a.max(1)-a.min(1)>k*.67)&(a.min(1)==0)
        return a+((a==0)&wrap[:,None])*k
    if col.domain=='POINT':
        table=colors[disc:].reshape(R,C,3)
        if disc:table=np.concatenate([np.tile(colors[0],(1,C,1)),table])
        tab=np.pad(table,((0,1),(0,1),(0,0)),mode='wrap')
        uv=chart(tab,np.stack((seam(c,C),seam(r,R+disc)),axis=2))
        rgb=colors[t]
    else:
        if transpose:c,r=r,c
        # duplicate only rows separated by a hard edge
        offset=np.cumsum(breaks.astype(int))
        tab=np.zeros((height+offset[-1],width,3),np.uint8)
        tab[np.arange(height)+offset]=hi
        tab[np.arange(height)+offset-breaks.astype(int)]=lo
        y=r+offset[r]-((r>r.min(1)[:,None])&breaks[r]).astype(int)
        x=seam(c,width)
        tab=np.pad(tab,((0,0),(0,1),(0,0)),mode='wrap')
        uv=chart(tab,np.stack((x,y),axis=2))
        rgb=tab[y,x]
    return old,new,uv,rgb
master={b.name:(b.head_local.copy(),b.tail_local.copy(),b.parent.name if b.parent else None) for b in rig.data.bones}
order=[b.name for b in rig.data.bones if b.use_deform or b.name in ('Root','Center','Groove','Eyes')]
morphs=['Blink','MouthOpen','LookLeft','LookRight','LookUp','LookDown']
def collect():
    parts=[];n=0
    for o in sc.objects:
        if o.type!='MESH' or not o.visible_get():continue
        m=o.data
        ids,t,uv,rgb=shape(o)
        xyz=get(m.vertices,'co',3)[ids]
        sk=m.shape_keys
        deltas=np.zeros((len(ids),6,3),np.float32)
        if sk:
            for i,k in enumerate(morphs):
                if k in sk.key_blocks:deltas[:,i]=get(sk.key_blocks[k].data,'co',3)[ids]-xyz
        groups=[order.index(g.name) for g in o.vertex_groups]
        joints=np.zeros((len(ids),4),np.int32);w=np.zeros((len(ids),4),np.float32)
        for i,x in enumerate(ids):
            for j,g in enumerate(m.vertices[int(x)].groups):
                joints[i,j]=groups[g.group];w[i,j]=g.weight
        parts.append((xyz,t+n,uv,rgb,joints,w,deltas))
        n+=len(ids)
    return tuple(np.concatenate(a) for a in zip(*parts))
base,tri,uv,paint,J,W,delta=collect()
print('REDUCED',len(base),len(tri),'atlas',bottom,flush=True)
assert np.allclose(W.sum(1),1.) and np.isfinite(base).all() and uv.min()>0 and uv.max()<1
# Resample to 2048 while keeping padding on both sides of every chart.
tex='Jubi_'+tag+'.png'
png(folder/tex,atlas)
shutil.copyfile(folder/tex,mmd/tex)

def pose(angle):
    from math import radians,cos,sin
    out={n:master[n] for n in order}
    mats={n:Matrix.Identity(4) for n in order}
    for s,d in [(-1,'.R'),(1,'.L')]:
        prev=master['Arm'+d][0]
        for n,extras in [('Arm',['ArmTwist']),('Forearm',['ForearmTwist']),('Hand',['Fingers','Thumb'])]:
            a,b,_=master[n+d]
            axis=Vector((s*cos(radians(angle)),0,-sin(radians(angle))))
            # Use the same bend plane on each arm, preserve lengths.
            rot=(b-a).rotation_difference(axis).to_matrix().to_4x4()
            tx=Matrix.Translation(prev)@rot@Matrix.Translation(-a)
            for bn in [n]+extras:
                src=bn+d;v1,v2,parent=master[src]
                mats[src]=tx
                out[src]=(tx@v1,tx@v2,parent)
            if s==-1 and n=='Arm':
                for src in ['Sash','Sash.End']:
                    v1,v2,parent=master[src]
                    mats[src]=tx
                    out[src]=(tx@v1,tx@v2,parent)
            prev=tx@b
    table=np.array([np.asarray(mats[n])[:3] for n in order])
    p=np.einsum('ij,ijkl,il->ik',W,table[J],np.column_stack([base,np.ones(len(base))]),optimize=True)
    return out,p.astype('f'),mats
jp={'Root':'全ての親','Center':'センター','Groove':'グルーブ','Hips':'下半身','Spine':'上半身','Chest':'上半身2','UpperChest':'上半身3','Neck':'首','Head':'頭','Eyes':'両目','Hat':'帽子','Hair.A':'後髪中１','Hair.B':'後髪中２','Hair.Tip':'後髪中３','Fringe':'前髪','Hem':'裾全体','Sash':'肩リボン','Scarf':'スカーフ','Charm':'飾り'}
generic={'Arm':'UpperArm','Forearm':'LowerArm','Hand':'Hand','Shoulder':'Shoulder','Eye':'Eye','Thumb':'ThumbProximal','Thigh':'UpperLeg','Shin':'LowerLeg','Foot':'Foot','Toes':'Toes'}
human={n:n for n in ['Hips','Spine','Chest','UpperChest','Neck','Head']}
for n in ['Scarf','Sash','Charm']:jp[n+'.End']=jp[n]+'先'
for k in range(1,9):jp['Hem.%02d'%k]='裾%02d'%k
for d,l,english in [('.R','右','Right'),('.L','左','Left')]:
    for k,v in generic.items():human[k+d]=english+v
    for k,v in {'Arm':'腕','Forearm':'ひじ','Hand':'手首','Shoulder':'肩','Thumb':'親指０','Fingers':'ミトン','Eye':'目','Thigh':'足','Shin':'ひざ','Foot':'足首','Toes':'つま先','Temple':'横髪','ArmTwist':'腕捩','ForearmTwist':'手捩','ThighTwist':'足捩','ShinTwist':'すね捩','FootBase':'足IK親','FootIK':'足ＩＫ','ToeIK':'つま先ＩＫ'}.items():jp[k+d]=l+v
    for j,t in [('Inner','内'),('Outer','外')]:
        for k in range(1,4):jp['Hair.'+j+str(k)+d]=l+'髪'+t+str(k)
game=[n for n in order if n not in ('Center','Groove','Eyes')]
gn={n:human.get(n,n.replace('.','_')) for n in game}
def gp(n):
    parent=master[n][2]
    while parent and parent not in game:parent=master[parent][2]
    return parent
def mesh_data(p):
    me=bpy.data.meshes.new('JubiMesh')
    me.from_pydata(p.tolist(),[],tri.tolist());me.update()
    me.polygons.foreach_set('use_smooth',np.ones(len(tri),dtype=bool))
    return me
sub('pmx')
# T-pose FBX, single skinned mesh, independent of Blender controls.
data,p,gameRest=pose(0)
sub('bake')
for obj in list(sc.objects):
    if obj.type not in ('CAMERA','LIGHT'):bpy.data.objects.remove(obj,do_unlink=True)
arm=bpy.data.armatures.new('JubiSkeleton')
actor=bpy.data.objects.new('Jubi',arm)
sc.collection.objects.link(actor);bpy.context.view_layer.objects.active=actor
actor.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n in game:
    a,b,_=data[n]
    ed=arm.edit_bones.new(gn[n]);ed.head=a;ed.tail=b
    if gp(n):ed.parent=arm.edit_bones[gn[gp(n)]]
bpy.ops.object.mode_set(mode='OBJECT')
me=mesh_data(p)
uvlayer=me.uv_layers.new(name='UVMap')
uvlayer.data.foreach_set('uv',((uv*[1,-1]+[0,1]).astype('f')).ravel())
vc=me.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='CORNER')
vc.data.foreach_set('color_srgb',np.column_stack([paint.reshape(-1,3)/255.,np.ones(len(tri)*3)]).astype('f').ravel())
me.color_attributes.active_color=vc
fig=bpy.data.objects.new('Jubi_'+tag,me);sc.collection.objects.link(fig)
fig.select_set(True);fig.parent=actor
for n in game:
    idx,slot=np.where((J==order.index(n))&(W>0))
    vg=fig.vertex_groups.new(name=gn[n])
    for v in np.unique(W[idx,slot]):
        vg.add(idx[W[idx,slot]==v].tolist(),float(v),'REPLACE')
mod=fig.modifiers.new('Skin','ARMATURE');mod.object=actor
fig.shape_key_add(name='Basis')
for i,k in enumerate(morphs):
    key=fig.shape_key_add(name=k,from_mix=False)
    key.data.foreach_set('co',(p+delta[:,i]).astype('f').ravel())
mat=bpy.data.materials.new('JubiPaint');mat.use_nodes=True
nodes=mat.node_tree.nodes
bsdf=nodes.get('Principled BSDF')
bsdf.inputs['Roughness'].default_value=1
node=nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(folder/tex))
mat.node_tree.links.new(node.outputs['Color'],bsdf.inputs['Base Color']);me.materials.append(mat)
def savegame(filename,animated=False):
    bpy.ops.export_scene.fbx(filepath=str(folder/filename),use_selection=True,
    object_types={'ARMATURE','MESH'},use_mesh_modifiers=False,use_armature_deform_only=True,
    add_leaf_bones=False,bake_anim=animated,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=.25,path_mode='RELATIVE',axis_forward='-Z',axis_up='Y',colors_type='SRGB')
savegame('Jubi_'+tag+'.fbx')
sub('bake_game')
print('FBX',len(arm.bones),len(me.vertices),len(me.polygons))
if hat:
    with open(DIR/'骨骼对照.csv','w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f)
        writer.writerow(['Blender','Blender 父骨','GLB','FBX','Humanoid 建议','MMD','MMD 父骨','Blender 蒙皮顶点数（微笑戴帽减面版）'])
        for n in list(master)+[k for k in pmxbones if k not in master]:
            writer.writerow([n if n in master else '',master[n][2] if n in master else '',
                n if n in game and n!='Root' else '',gn.get(n,''),human.get(n,''),jp.get(n,''),
                jp.get(pmxbones[n][2],'') if n in pmxbones else '',
                int(((J==order.index(n))&(W>0)).sum()) if n in order else 0])


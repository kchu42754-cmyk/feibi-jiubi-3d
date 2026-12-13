# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Bind the colour and outline meshes together. All coordinates below are in millimetres."""
def coords(o):
    a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a)
    return a.reshape(-1,3).astype(float)*1000.
def fade(x,lo,hi):
    k=np.clip((x-lo)/(hi-lo),0,1)
    return k*k*(3.-2.*k)
sub('weights_ext')
def add_weights(o,w):
    if isinstance(w,str):
        o.vertex_groups.new(name=w).add(list(range(len(o.data.vertices))),1.,'REPLACE')
    else:
        vs=np.stack(list(w.values()),axis=1)
        assert np.max(np.abs(vs.sum(1)-1.))<1.e-6
        # Quantise to a shared grid so the ink and the garment have identical weights.
        if vs.shape[1]>4:
            order=np.argsort(-vs,axis=1,kind='stable')
            np.put_along_axis(vs,order[:,4:],0.,axis=1)
            vs/=vs.sum(1)[:,None]
        b=np.rint(vs*1024).astype(int)
        b[np.arange(len(b)),np.argmax(b,axis=1)]+=1024-b.sum(axis=1)
        for k,key in enumerate(w):
            if not b[:,k].max():continue
            vg=o.vertex_groups.new(name=key)
            for r in np.unique(b[:,k]):
                if r:vg.add(np.flatnonzero(b[:,k]==r).tolist(),float(r)/1024,'REPLACE')
    o.parent=rig
    mod=o.modifiers.new('菲比啾比 · 形变','ARMATURE')
    mod.object=rig;mod.use_vertex_groups=True;mod.use_bone_envelopes=False
    mod.use_deform_preserve_volume=True
# Curved shape keys keep the expression on the surface as the eyes move.
headprof=np.array([(380,30,30,2),(414,147,142,0),(480,224,207,-4),(555,257,233,-7),(625,257,234,-8),(698,249,228,-12),(739,239,223,-14),(763,234,223,-21),(785,227,219,-25),(806,211,205,-25),(826,170,162,-23),(837,117,126,-19),(844,66,74,-16),(847,9,12,-16)],float)
ht=[]
for i in range(len(headprof)-1):
    b,c=headprof[i:i+2]
    a=headprof[i-1] if i else 2*b-c
    d=headprof[i+2] if i+2<len(headprof) else 2*c-b
    for t in np.arange(7)/7:
        ht.append(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*b-a-3*c+d))))
ht=np.array(ht+[headprof[-1]])
def fy(x,z):
    w,h,cy=[np.interp(1285-z,ht[:,0],ht[:,i]) for i in (1,2,3)]
    return cy-h*np.maximum(.000001,1-np.abs(x/w)**1.81)**(1/1.81)
def morph(o,name,pts,expr,fields):
    if o.data.shape_keys is None:o.shape_key_add(name='Basis',from_mix=False)
    sh=o.shape_key_add(name=name,from_mix=False)
    sh.data.foreach_set('co',(pts*.001).astype('f').ravel())
    driver(sh,'value',expr,fields)
def face_keys(o,v,mode):
    name=o.name
    x,y,z=v.T
    if '脸颊' in name or '红晕' in name or '弯眼' in name:return
    if '小嘴' in name:
        xx=x.mean()+(x-x.mean())*(1.17 if mode!=2 else 1.08)
        pz=[498,504,505,493][mode]
        zz=pz+(z-pz)*[2.24,1.57,1.31,2.25][mode]-[2.,2.,4.,5.][mode]
        yy=y+fy(xx,zz)-fy(x,z)
        morph(o,'MouthOpen',np.stack((xx,yy,zz),1),'m',{'m':'张嘴'})
        return
    sign=1 if '.L' in name else -1
    cx=(124*sign-4) if mode==3 else sign*116-5
    cz=(557+sign*1.6) if mode==3 else 560+sign*2.4
    xf=x-cx
    if '眉弓' in name:
        # Turn the brow into a smooth closed lid at the blink.
        line=cz-9-12*(xf/73.)**2
        zz=line+.63*(z-np.interp(sign*x,[55,76,97,123,148,174,196,205],
                [609,613,617,622,627,633,639,641] if mode==3 else [635,643,650,651,647,636,621,610]))
        yy=fy(cx+.90*xf,zz)-23.+.55*(y-fy(x,z)+18.)-13*fade(abs(x),155,191)
        morph(o,'Blink',np.stack((cx+.90*(x-cx),yy,zz),1),'b',{'b':'眨眼'})
        return
    px=cx+14.*sign+.55*xf
    pz=cz-9-12*((px-cx)/65.7)**2+(z-cz)*.004
    py=fy(px,pz)-5.2+.62*(y-fy(x,z))
    morph(o,'Blink',np.stack((px,py,pz),1),'b',{'b':'眨眼'})
    for key,dx,dz,pr,direction in [('LookLeft',-12,0,'视线左右',-1),('LookRight',12,0,'视线左右',1),
        ('LookUp',0,9,'视线上下',1),('LookDown',0,-9,'视线上下',-1)]:
        xx=x+dx;zz=z+dz
        yy=y+fy(xx,zz)-fy(x,z)
        morph(o,key,np.stack((xx,yy,zz),1),'max(0,g*%d)*(1-b)'%direction,{'g':pr,'b':'眨眼'})
def visibility(o,expr,fields):
    for path in ('hide_viewport','hide_render'):driver(o,path,expr,fields)
geometry={o.name:coords(o) for o in meshes}
for o in meshes:
    key=kind(o);v=geometry[o.name]
    base=o.name.split('  /')[0]
    ref=geometry.get(base,v)[:len(v)]
    if len(ref)!=len(v):ref=v
    w=weights(o,ref)
    add_weights(o,w)
    if key in ('01A','01B','01C','01D'):
        index=ord(key[2])-65
        visibility(o,'f!=%d'%index,{'f':'表情'})
        face_keys(o,v,index)
    elif key in ('03A','04'):visibility(o,'h<0.5',{'h':'戴帽'})
    elif key=='02B':visibility(o,'h>=0.5',{'h':'戴帽'})
    o.hide_select=True
update()
print('BOUND',len(meshes),'meshes',sum(len(o.data.vertices) for o in meshes),'vertices',sum(o.data.shape_keys is not None for o in meshes),'facial meshes')



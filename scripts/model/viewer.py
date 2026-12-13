# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Assemble the model's mesh layers for an offline, single-file WebGL viewer."""
import base64,zlib,struct,json,numpy as np,bpy
def make_viewer(folder,base,eyes,hats,top):
    parts=[base]+[[v] for v in eyes]+[hats,[top]]
    vert=[];colr=[];indices=[];total=0;ranges=[]
    for block in parts:
        start=sum(len(x) for x in indices)
        for c in block:
            for o in c.objects:
                if o.type!='MESH':continue
                m=o.data
                pos=np.empty((len(m.vertices),3),dtype=np.float32)
                m.vertices.foreach_get('co',pos.ravel())
                mat=np.asarray(o.matrix_world)
                pos=pos@mat[:3,:3].T+mat[:3,3]
                pos=pos[:,[0,2,1]];pos[:,2]*=-1
                attr=m.color_attributes['Paint']
                corner=attr.domain=='CORNER'
                if corner:
                    ref=np.empty(len(m.loops),np.uint32);m.loops.foreach_get('vertex_index',ref)
                    pos=pos[ref]
                rgba=np.empty((len(pos),4),dtype=np.float32)
                attr.data.foreach_get('color_srgb',rgba.ravel())
                m.calc_loop_triangles()
                ix=np.empty(len(m.loop_triangles)*3,dtype=np.uint32)
                m.loop_triangles.foreach_get('loops' if corner else 'vertices',ix)
                assert ix.max()<len(pos) and np.isfinite(pos).all()
                vert.append(pos);colr.append(rgba);indices.append(ix+total)
                total+=len(pos)
        ranges.append([start,sum(len(x) for x in indices)-start])
    p=np.vstack(vert);c=np.rint(np.clip(np.vstack(colr),0,1)*255).astype('u1');f=np.concatenate(indices)
    raw=struct.pack('<II',len(p),len(f))+p.astype('<f4').tobytes()+c.tobytes()+f.astype('<u4').tobytes()
    print('VIEWER layers',ranges,'front triangles',sum(ranges[i][1] for i in (0,1,5))//3)
    enc=base64.b64encode(zlib.compress(raw,7)).decode('ascii')
    tmpl=(folder/'05_制作脚本'/'viewer.html.in').read_text(encoding='utf-8-sig')
    (folder/'菲比啾比_互动预览.html').write_text(tmpl.replace('MODEL_DATA',enc).replace('MESH_RANGES',json.dumps(ranges)),encoding='utf-8')


# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
def tree(prefix):
    ob=next(o for o in sc.objects if o.name.startswith(prefix) and '  /' not in o.name)
    return BVHTree.FromObject(ob,dg)
def xyz(prefix):
    ob=next(o for o in sc.objects if o.name.startswith(prefix) and '  /' not in o.name)
    m=ob.evaluated_get(dg).data
    a=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',a);return a.reshape(-1,3)*1000
for f in range(1,145):
    sc.frame_set(f);dg.update()
    a=tree('外套');h=tree('长发')
    c=[sum(ia<284*45 for ia,_ in a.overlap(tree(n))) for n in ['短袜与圆头鞋.L','短袜与圆头鞋.R','皮质垂饰','长发']]
    back=[len(h.overlap(tree(n))) for n in ['圆肩 • 反折袖.L','圆肩 • 反折袖.R','连指手套.L','连指手套.R']]
    print('CHECK',f,c,back)
    if f in (1,43,67):
        for n in ['皮质垂饰','外套','短袜与圆头鞋.L']:
            p=xyz(n)
            for z in [160,190,217]:
                q=p[(abs(p[:,2]-z)<8)&(p[:,0]>57)&(p[:,0]<105)]
                if len(q):print(n,z,int(q[:,1].min()),int(q[:,1].max()))


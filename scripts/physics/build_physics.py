# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Read previous projects, save independent .blend files with editable physics."""
import bpy,os,sys,json,numpy as np
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
import jubi_physics as j
out=src.parent;qa=Path(os.environ['PHOEBE_QA'])
bpy.context.preferences.filepaths.save_version=0
for sample in (False,True):
    file='菲比啾比_'+('动作示范' if sample else '骨骼')+'.blend'
    bpy.ops.wm.open_mainfile(filepath=str(Path(os.environ.get('PHOEBE_EXT',out.parent/'菲比啾比_扩展骨骼版'))/'01_工程'/file))
    sc=bpy.context.scene;rig=j.getrig(sc)
    j.init(rig);rig['循环动作']=sample
    # Transfer the robe's two nearest fan controls to the leather tag.
    # The ink shell, studs and leather receive the same positional rule.
    for ob in sc.objects:
        if not ob.name.startswith(('皮质垂饰','皮饰')):continue
        reference=bpy.data.objects[ob.name.split('  /')[0]]
        def mix(z,a,b):
            t=min(1,max(0,(z-a)/(b-a)));return t*t*(3-2*t)
        for n in ('Hem.01','Hem.02'):
            if not ob.vertex_groups.get(n):ob.vertex_groups.new(name=n)
        for vt in ob.data.vertices:
            x,y,z=reference.data.vertices[vt.index].co
            a=mix(z,.247,.166)*.89
            w=mix(np.arctan2(x,-y),0,np.pi/4)
            wt={ob.vertex_groups[gp.group].name:(1.-a)*gp.weight for gp in vt.groups}
            wt['Hem.01']=a*(1-w);wt['Hem.02']=a*w
            wt={key:round(1024*t) for key,t in wt.items()}
            wt[max(wt,key=wt.get)]+=1024-sum(wt.values())
            for key,t in wt.items():
                if t>0:ob.vertex_groups[key].add([vt.index],t/1024,'REPLACE')
                elif key.startswith('Charm'):ob.vertex_groups[key].remove([vt.index])
            vt.co.y-=.005*mix(z,.277,.195)
    j.wire(rig,sc)
    bpy.data.texts.new('啾比物理.py').write((src/'jubi_physics.py').read_text(encoding='utf-8-sig'))
    notes=bpy.data.texts.new('00 · 衣发物理.txt')
    notes.write("""菲比啾比   /   衣发物理
示范工程已烘焙，直接按空格播放。骨骼工程供新动作使用。
要重新计算，进入 Scripting 工作区，在文本编辑器打开「啾比物理.py」，按 Alt+P。
回到布局，鼠标移至 3D 视口，按 N，打开「啾比物理」。脚本只需在本次打开工程后运行一次。
设定起止帧，调整发丝回弹、衣摆回弹、风、阻尼和碰撞间距。只有首尾相接的动作才勾选循环。
点「计算并烘焙当前帧范围」生成动作副本。上一次的动作另存，可点回退按钮。
碰撞体是骨骼跟随的线框，橙色为身体，蓝色为长发，绿色为衣摆，只在视口显示。
计算使用躯干、双臂、手套、腿和鞋的胶囊体、发尾与衣摆接触及地面碰撞。发束和衣片分别有相邻约束。
烘焙后所有 15 根长发骨和 8 根衣摆骨均由关键帧直接控制。局部修型请在最后一次烘焙之后进行。
""")
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type=='TEXT_EDITOR':area.spaces.active.text=bpy.data.texts.get('啾比物理.py')
    if sample:
        s=j.bake(sc,rig)
        rig.animation_data.action.name='菲比啾比 · 小步舞物理'
        backup=bpy.data.actions[rig['回退动作']]
        backup.name='原动作 · 未计算碰撞'
        rig['回退动作']=backup.name
        err=0.
        for i,f in enumerate(s.frames):
            sc.frame_set(f)
            for k,n in enumerate(j.DYN):
                b=rig.pose.bones[n]
                err=max(err,(rig.matrix_world@b.tail-j.Vector(s.debug[i][k])).length)
        print('SOLVER TO SKIN mm',err*1000)
        assert err<.0001
        s.report['solved_to_bone_mm']=err*1000
        (qa/'result.json').write_text(json.dumps(s.report,ensure_ascii=False,indent=2),encoding='utf-8')
        sc.frame_set(1)
    sc.name='菲比啾比 · '+('物理演示' if sample else '衣发物理')
    bpy.data.texts.new("LICENSE AND ATTRIBUTION.txt").write("""Feibi Jiubi 3D | Unofficial fan work | kchu42754-cmyk
https://github.com/kchu42754-cmyk/feibi-jiubi-3d
Contributed artwork and documentation, to the extent licensable, CC BY-NC-SA 4.0
https://creativecommons.org/licenses/by-nc-sa/4.0/
Credit the source, indicate changes, share adaptations alike. No commercial use of the artwork.
Python programs in this file only, GPL-3.0-or-later.
Third-party rights excluded. No endorsement. See LICENSE and NOTICE.md.
非官方同人。允许非商业二改，分享时标注来源、修改内容并以相同方式共享。第三方权利另计。
""")
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'01_工程'/file),compress=True)


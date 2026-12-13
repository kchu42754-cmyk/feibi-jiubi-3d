# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the project in a fresh isolated folder using Blender 4.5 LTS and Python 3.10+."""
from pathlib import Path
import argparse,os,sys,shutil,subprocess
repo=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--blender', default='blender', help='Blender 4.5 executable')
parser.add_argument('--output',type=Path,required=True,help='New output folder')
parser.add_argument('--glb',action='store_true',help='Also export the two high-detail GLBs')
a=parser.parse_args()
exe=shutil.which(a.blender)
if not exe:parser.error('Blender executable not found. Pass --blender with the full filename.')
work=a.output.expanduser().resolve()
if work.exists():parser.error('Output must be a new directory. Existing work is never overwritten.')
work.mkdir(parents=True)
model=work/'model';rig=work/'rig';phys=work/'physics';qa=work/'checks'
for d in [qa,model/'02_工程',model/'03_通用模型',model/'04_预览',rig/'01_工程',rig/'02_预览',
          phys/'01_工程',phys/'02_预览',phys/'03_物理设置',phys/'03_通用模型',phys/'05_MMD',phys/'06_Game']:
    d.mkdir(parents=True)
env=dict(os.environ,PHOEBE_QA=str(qa),PHOEBE_CHECKS=str(qa),PHOEBE_EXT=str(rig),PHOEBE_RIG=str(phys),PYTHONDONTWRITEBYTECODE='1')
for key,path in [('model',model/'05_制作脚本'),('rig',rig/'04_制作脚本'),('physics',phys/'04_制作脚本')]:
    shutil.copytree(repo/'scripts'/key,path,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
def run(file,py,*args):
    log=qa/(py.stem+'_'+'_'.join(args)+'.log')
    print('Blender',py.name,*args,flush=True)
    cmd=[exe,'-b','--factory-startup']+([str(file)] if file else [])+['--python-exit-code','1','-P',str(py),'--',*args]
    with log.open('wb') as f:result=subprocess.run(cmd,cwd=work,env=env,stdout=f,stderr=subprocess.STDOUT)
    if result.returncode:
        print(log.read_text(encoding='utf-8',errors='replace')[-1500:])
        raise SystemExit('See '+str(log))
run(None,model/'05_制作脚本/build.py')
run(model/'02_工程/菲比啾比_精修.blend',rig/'04_制作脚本/rig.py')
scripts=phys/'04_制作脚本';base=phys/'01_工程/菲比啾比_骨骼.blend';demo=phys/'01_工程/菲比啾比_动作示范.blend'
run(None,scripts/'build_physics.py')
run(base,scripts/'verify.py')
run(demo,scripts/'verify.py')
for tag in ('hat','bare'):run(base,scripts/'retarget.py',tag)
run(base,scripts/'game_preset.py')
if a.glb:
    shutil.copyfile(rig/'04_制作脚本/export.py',scripts/'export.py')
    run(base,scripts/'export.py')
print('Ready',phys)


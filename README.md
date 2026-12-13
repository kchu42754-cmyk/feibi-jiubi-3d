# 菲比啾比 · Feibi Jiubi 3D

一个可以在 Blender 里改造型、调表情、做动画的 Q 版角色工程。提供戴帽与摘帽两种外观、MMD 原生衣发物理和游戏用 FBX。

**非官方同人作品 · AI 辅助制作。** 模型和文档中有权许可的部分允许署名后非商业二改，分享改版须相同方式共享。脚本另用 GPL。第三方角色与参考作品的权利不在许可内。使用前请阅读[权利说明](NOTICE.md)。

![菲比啾比，闭眼笑、气鼓鼓与星星眼](preview/poses.png)

## 从这里开始

[下载主工程 ZIP](https://github.com/kchu42754-cmyk/feibi-jiubi-3d/archive/refs/heads/main.zip) · [按格式下载](https://github.com/kchu42754-cmyk/feibi-jiubi-3d/releases) · [6 秒舞蹈](preview/dance.mp4) · [双视角演示](preview/motion-map.mp4)

| 想做的事 | 打开文件 | 提示 |
| --- | --- | --- |
| 做自己的动画 | [Jubi_Rig.blend](Blender/Jubi_Rig.blend) | 82 根骨骼，70 根参与蒙皮，12 组控制 |
| 看现成的舞蹈 | [Jubi_Dance.blend](Blender/Jubi_Dance.blend) | 按空格播放，含已烘焙的长发和衣摆 |
| 做 MMD 视频 | [戴帽](MMD/Hat) · [摘帽](MMD/Bare) | PMX 与 PNG 放在一起，80 根骨骼、40 个刚体、43 个关节 |
| 在游戏引擎中试用 | [戴帽](Game/Hat) · [摘帽](Game/Bare) | 71 根关节，T 姿势基础模型与带动作的 FBX 各一份 |

**MMD 只需选一份动作。** 开启实时物理时载入 [Jubi_Step.vmd](MMD/Jubi_Step.vmd)。关闭物理时载入 [Jubi_Baked.vmd](MMD/Jubi_Baked.vmd)，避免重复计算。

## 头发与衣摆

![侧前方舞姿和背面骨骼位置](preview/physics.png)

长发分成五列，每列三节。八片衣摆会跟随腿部动作，相邻衣片互相牵制。Blender 工程可以调整回弹、阻尼、风力和碰撞间距。普通播放与渲染不必执行脚本。更改动作后，参考[物理面板和使用指南](docs/guide.md)重新烘焙。

[骨骼名称对照](docs/bones.csv) · [游戏用碰撞参数](Game/Jubi_Physics.json) · [验证范围](docs/verification.txt)

## 从源码重建

需要 Python 3.10 或更新版本，以及 Blender 4.5 LTS。已在 Blender 4.5.17 验证。以下命令从参数化网格开始，依次生成角色、骨架、物理工程、PMX、VMD、FBX 和 GLB，不需要参考图片或外部素材。

~~~sh
python rebuild.py --blender blender --output ./jubi-build --glb
~~~

若 Blender 不在 PATH 中，将第二个 blender 换成程序完整路径。输出目录必须为新目录。最终工程在 jubi-build/physics 下，静态表情工程和离线浏览器预览在 jubi-build/model 下。省略 --glb 可跳过高精度 GLB 导出。[重建说明](docs/build.md)

## 怎么署名和二改

| 内容 | 许可 |
| --- | --- |
| 可授权的模型、贴图、绑定、动作、图片、视频、数据与文档 | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans) · 署名、非商业性使用、相同方式共享 |
| Python、Blender 内嵌脚本、离线预览器代码 | [GPL-3.0-or-later](LICENSES/GPL-3.0.txt) · 脚本可按 GPL 商用 |
| 第三方角色、商标、参考图和参考视频 | 原权利人保留权利，本项目不代为授权 |

公开二改时请注明项目来源、作者或发布者、许可链接和改动内容。非商业许可未授权付费卖模、商业游戏或广告使用。参见[可复制的署名示例和权利反馈入口](NOTICE.md)与[分项许可](LICENSE)。

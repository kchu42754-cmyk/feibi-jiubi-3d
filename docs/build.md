# 重建和导出

## 运行环境

- Python 3.10+ 负责启动构建。外层脚本只使用标准库。
- Blender 4.5 LTS 负责建模和导出。脚本用到 Blender 自带的 NumPy 与 mathutils。
- 标准构建不需要联网，不需要下载原图、视频、字体或第三方模型。建议预留 1 GB 以上空间。
- 默认不运行可选的回读测试和带文字标注的视频渲染。测试用的 MMD Tools、字体和应用程序没有随仓库分发。

## 运行

在仓库根目录运行一次。输出目录必须尚不存在，建议放在仓库之外。

~~~sh
python rebuild.py --blender blender --output ../jubi-build --glb
~~~

Windows PowerShell 示例

~~~powershell
python .\rebuild.py --blender "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --output ..\jubi-build --glb
~~~

## 脚本结构

| 路径 | 功能 |
| --- | --- |
| [scripts/model](../scripts/model) | 生成三维网格、描边、表情、材质及静态离线预览 |
| [scripts/rig](../scripts/rig) | 创建控制器和骨骼，分配权重，设置形态键和循环动作 |
| [scripts/physics](../scripts/physics) | 衣发模拟、动作烘焙、网格简化、贴图和各格式导出 |

构建脚本复制源码至输出目录，再启动独立的 Blender 后台进程。只在输出目录下重建数据，不会覆盖仓库附带的成品。运行日志保存在 checks 目录。不同系统和 Blender 小版本可能改变压缩结果、时间戳和渲染细节。

## 结果

- model 目录包含静态精修工程、两份静态 GLB 和包含八组表情组合的离线 HTML。
- rig 保存加物理前的中间工程。physics/01_工程 保存最终绑定和舞蹈工程。
- physics/05_MMD 和 physics/06_Game 为主要交换格式。开启 --glb 后，physics/03_通用模型 另含戴帽、摘帽两份高精度蒙皮 GLB。
- 重新生成的文件可能带有本机文件浏览器或贴图绝对路径。对外分发前请检查元数据，保留署名、分项许可和第三方权利说明。

## 进一步验证

标准构建会重开两个物理工程，检查骨骼、权重、控制器、动画首尾衔接，并验证 FBX 绑定姿势的碰撞参数。附加测试请对构建目录下的工程运行。PHOEBE_QA 应指向单独的可写测试目录。涉及 MMD Tools 的测试还需设置 PHOEBE_LIB，使其中的 blender_addon 指向解压的 MMD Tools 4.5.14 模块目录，并准备其 OpenCC 依赖。

- test_panel.py 使用未写入动作的工程，检查碰撞开关、烘焙与回退。
- crossings.py 在示范工程上检查衣摆外侧与四肢等指定网格对。
- test_bullet.py 检查 PMX 与实时版 VMD，verify_baked.py 检查烘焙版 VMD 和 FBX。
- motion_map.py 的标注字体路径按 Windows 微软雅黑配置。其他系统可替换为本机可用的中文字体。

发布包中的 Blender 工程使用短英文文件名。需要重新生成导出文件时请沿用构建工作目录里的原文件名与层级。

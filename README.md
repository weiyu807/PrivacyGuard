# 隐迹 · PrivacyGuard

隐迹是一个在 Windows 本机运行的图片隐私检查工具。它可以标记截图里的姓名、电话、邮箱、地址、学号和取件码，也能定位人脸、二维码与条形码。用户可以调整选区，导出 PNG 或批量打包为 ZIP。

![隐迹工作台标出模拟取件单中的五处候选区域](docs/editor.png)

## 运行

在 Windows x64 上安装 Python 3.11，下载或克隆仓库，在仓库根目录打开 PowerShell。首次安装依赖需要联网，安装好后可在本机离线运行，无需 API 密钥。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r src\requirements.txt
.\.venv\Scripts\python.exe src\app.py
```

程序只监听本机回环地址，优先使用 Edge 显示界面。首次试用可以点击首页的快递、聊天或选课示例。示例中的个人信息均为模拟数据。

![隐迹首页](docs/home.png)

## 使用

1. 拖入图片或按 Ctrl + V 粘贴截图。通用模式同时检查文字、人脸与码图，照片模式跳过文字识别。
2. 检查候选框。用 R 补画矩形，V 移动或调整，Delete 删除，Ctrl + Z 撤销。可按需要增加自定义敏感词。
3. 预览并核对。重要信息建议用纯色覆盖。单张导出 PNG，多张可在队列中导出 ZIP。刷新或关闭页面会丢失未导出编辑。

**请在分享前人工核对。** 模糊小字、跨行地址和没有明显提示词的人名都可能漏检。模糊和马赛克只适合弱化外观。

## 实验记录

开发阶段使用 200 张模拟图调整规则，另用 32 张便签逐张生成降质版，比较同一内容在两种画质下的结果。其中 24 张便签各有两个目标，另外 8 张不含隐私。每一对只算一份原始内容。

|便签画质|目标完整覆盖|含隐私图片全部遮住|无隐私图片误报|
|---|---:|---:|---:|
|清晰|40 / 48|16 / 24|3 / 8|
|缩小、还原并压缩|33 / 48|11 / 24|3 / 8|

只要标注矩形还有一个像素未被候选框并集盖住，该目标就不算完整覆盖。以上为模拟版面上的测量结果。人脸测试使用同一张公开样图的五种尺寸，不能代表对不同人物的表现。

## 复现

原始评分与推理记录在 [05 实验](05%20实验/)。在仓库根目录执行以下第一条命令即可从已有记录复算开发集评分。其余命令按顺序生成完整样本、重跑推理、测试增强选项并生成离线查看页。重跑会更新实验目录中的对应文件，建议使用单独的仓库副本。生成样本依赖 Windows 的微软雅黑、宋体和黑体。

```powershell
.\.venv\Scripts\python.exe src\experiment.py --score
.\.venv\Scripts\python.exe src\experiment.py
.\.venv\Scripts\python.exe src\challenge.py
.\.venv\Scripts\python.exe src\enhance_test.py
.\.venv\Scripts\python.exe src\viewer.py
```

## 代码与依赖

- [app.py](src/app.py) 提供本地接口，[web](src/web/) 实现图片编辑、对比和导出。
- [engine.py](src/engine.py) 调用 [RapidOCR](https://github.com/RapidAI/RapidOCR)、[YuNet](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet) 和 [ZXing-C++](https://github.com/zxing-cpp/zxing-cpp)。YuNet 的许可见 [模型目录](src/models/YuNet-LICENSE.txt)。
- [rules.py](src/rules.py) 结合格式、相邻字段和短句相似度判断敏感区域。
- 人脸测试图来自 [scikit-image 的 NASA 宇航员公开样例](https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.astronaut)。

如需生成 Windows 程序，在完成依赖安装后执行以下命令。输出目录中的可执行文件与 `_internal` 需要放在一起。

```powershell
Set-Location src
..\.venv\Scripts\python.exe -m PyInstaller PrivacyGuard.spec
```

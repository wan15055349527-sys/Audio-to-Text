# 听稿 v0.4.0

Windows 11 x64 本地音视频转写工具。导入页与校对页采用白底、黑字和紫色像素动效。文件在本机解码、识别和保存。

## 直接使用

1. 运行 `TingGao-Setup-x64-v0.4.0.exe`。安装时可选择程序目录和是否创建桌面快捷方式。勾选后，可在安装完成页点「打开桌面」找到「听稿」。
2. 选择或拖入音频和视频。需要时选择识别语言，点击「开始转写」。
3. 点片段左边的时间回听。双击正文、修改并保存。用「整篇中文复核」生成未改片段的 Paraformer 建议，查看后可点「全部采用」。
4. 切到「纯文本」，点「复制全文」，即可复制无时间码的稿件。也可从右上角导出 TXT 或 SRT。

主要是普通话的录音可以选择「中文优先（Paraformer）」。该模式按停顿生成带时间的片段，初稿的标点可能较少。需要其他语言时使用「自动识别语言」或手动选择。

两个模型已随便携版提供。Windows 11 自带 Microsoft Edge WebView2，桌面窗口使用这个组件。若系统镜像已移除它，可从 [微软 WebView2 下载页](https://developer.microsoft.com/microsoft-edge/webview2/#download) 恢复。转写在 CPU 上运行。

工作稿和试听缓存保存在 `%LOCALAPPDATA%\TingGao`。通过「选择文件」导入会记录原始文件的位置。拖入文件时会复制一份到该目录，用于重启后重试。界面上的「停止」会在当前解码或识别步骤结束后生效。

## 修改和重新打包

- `web/index.html` 和 `web/desk.css` 控制布局与果冻主题，`web/desk.js` 控制交互。
- `engines.py` 加载本地模型，`library.py` 管理稿件和队列，`launch.py` 启动桌面窗口。
- 源码包使用 Python 3.13 x64。先运行 `python -m pip install -r requirements.txt`。
- 把便携版的 `models` 文件夹放在源码目录，运行 `python launch.py` 调试，或在 PowerShell 运行 `./build.ps1` 打包。
- 若模型目录在其他位置，把绝对路径赋给 `$env:TINGGAO_MODELS` 再运行构建脚本。输出在 `build/dist/TingGao`，发布时压缩整个文件夹。


```
# 视频拖拽转GIF工具
基于 ffmpeg + Python，支持把视频拖入程序批量转 GIF。

## 功能
- 拖拽视频文件到 exe 即可转换
- 支持一次性拖入多个视频
- 自动生成调色板，GIF 画质更好

## 使用方式
1. 打包：
```bash
python -m PyInstaller -F --console --add-binary "ffmpeg.exe;." ffmpeg-tool.py
```

2. 打包完成后，在 `dist` 找到 `ffmpeg-tool.exe`
3. 将视频文件拖拽到 exe 图标上，自动转换，输出和视频同名的 GIF

## 依赖

- Python
- ffmpeg.exe（和脚本放在同一目录）

## 说明

- 仓库仅存放源码，ffmpeg.exe 需要自行准备
- 帧率 15，宽度 600，可在代码里修改参数

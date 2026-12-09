import sys
import os
import subprocess

def get_ffmpeg_path():
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, "ffmpeg.exe")
    else:
        return "ffmpeg.exe"

def video_to_gif(input_path):
    if not os.path.exists(input_path):
        print("文件不存在")
        return False
    base, _ = os.path.splitext(input_path)
    out_gif = base + ".gif"
    ffmpeg = get_ffmpeg_path()

    cmd = [
        ffmpeg,
        "-i", input_path,
        "-filter_complex", "[0:v] fps=15,scale=600:-1,split [a][b];[a] palettegen [p];[b][p] paletteuse",
        "-y",
        out_gif
    ]
    try:
        subprocess.run(cmd, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
        print(f"✅ 完成：{out_gif}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 转换失败：{e}")
        return False

def main():
    files = sys.argv[1:]
    if not files:
        print("用法：直接把视频拖到这个程序图标上")
        input("\n按回车关闭...")
        return
    for f in files:
        video_to_gif(f)
    input("\n全部处理完毕，按回车关闭...")

if __name__ == "__main__":
    main()

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import os
import sys
import threading


class FFmpegTool:
    def __init__(self, root):
        self.root = root
        self.root.title("FFmpeg 工具箱 | M4S合并 + 视频转GIF")
        self.root.geometry("650x500")

        # 获取 ffmpeg 路径：打包后从 _MEIPASS，开发环境同目录
        if getattr(sys, "frozen", False):
            base = sys._MEIPASS
        else:
            base = os.path.dirname(__file__)
        self.ffmpeg_path = os.path.join(base, "ffmpeg.exe")

        self.notebook = ttk.Notebook(root)
        self.tab_merge = ttk.Frame(self.notebook)
        self.tab_gif = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_merge, text="M4S 合并")
        self.notebook.add(self.tab_gif, text="视频转 GIF")
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.build_merge_tab()
        self.build_gif_tab()
        self.build_log_area()

        self.root.after(100, self.check_ffmpeg)

    def check_ffmpeg(self):
        if os.path.exists(self.ffmpeg_path):
            self.log(f"✅ FFmpeg 就绪：{self.ffmpeg_path}")
        else:
            self.log("❌ 未找到 ffmpeg.exe！打包时需要把它嵌入进去")
            messagebox.showerror("缺失", "ffmpeg 不存在，请重新打包或核对文件")

    # ---------------------- M4S 合并面板 ----------------------
    def build_merge_tab(self):
        self.var_vid = tk.StringVar()
        self.var_aud = tk.StringVar()
        self.var_out_mp4 = tk.StringVar()

        ttk.Button(self.tab_merge, text="选择视频 m4s", command=self.select_vid).grid(row=0, column=0, padx=4, pady=4)
        ttk.Entry(self.tab_merge, textvariable=self.var_vid, width=52).grid(row=0, column=1, padx=4, pady=4)

        ttk.Button(self.tab_merge, text="选择音频 m4s", command=self.select_aud).grid(row=1, column=0, padx=4, pady=4)
        ttk.Entry(self.tab_merge, textvariable=self.var_aud, width=52).grid(row=1, column=1, padx=4, pady=4)

        ttk.Button(self.tab_merge, text="输出 MP4", command=self.select_out_mp4).grid(row=2, column=0, padx=4, pady=4)
        ttk.Entry(self.tab_merge, textvariable=self.var_out_mp4, width=52).grid(row=2, column=1, padx=4, pady=4)

        ttk.Button(self.tab_merge, text="开始合并", command=self.start_merge_thread).grid(row=3, column=0, columnspan=2, pady=6)

    def select_vid(self):
        p = filedialog.askopenfilename(title="视频 m4s", filetypes=[("m4s", "*.m4s"), ("全部", "*.*")])
        if p:
            self.var_vid.set(p)

    def select_aud(self):
        p = filedialog.askopenfilename(title="音频 m4s", filetypes=[("m4s", "*.m4s"), ("全部", "*.*")])
        if p:
            self.var_aud.set(p)

    def select_out_mp4(self):
        p = filedialog.asksaveasfilename(title="保存 MP4", defaultextension=".mp4", filetypes=[("MP4", "*.mp4")])
        if p:
            self.var_out_mp4.set(p)

    def start_merge_thread(self):
        threading.Thread(target=self.merge_m4s, daemon=True).start()

    def merge_m4s(self):
        v = self.var_vid.get().strip()
        a = self.var_aud.get().strip()
        o = self.var_out_mp4.get().strip()
        if not all([v, a, o]):
            self.log("【错误】请补齐全部文件路径")
            messagebox.showerror("提示", "请选择视频、音频和输出位置")
            return
        if not os.path.isfile(v):
            self.log(f"【错误】不存在：{v}")
            return
        if not os.path.isfile(a):
            self.log(f"【错误】不存在：{a}")
            return

        cmd = [self.ffmpeg_path, "-i", v, "-i", a, "-c", "copy", o]
        self.log(f"\n===== 开始合并 =====\n{' '.join(cmd)}")
        ret, _ = self.run_ffmpeg(cmd)
        if ret == 0:
            self.log("✅ 合并成功")
            messagebox.showinfo("完成", "M4S 合并完成")
        else:
            self.log(f"❌ 合并失败，返回码：{ret}")

    # ---------------------- 视频转 GIF 面板 ----------------------
    def build_gif_tab(self):
        self.var_src = tk.StringVar()
        self.var_out_gif = tk.StringVar()
        self.var_fps = tk.StringVar(value="15")
        self.var_scale = tk.StringVar(value="640")

        ttk.Button(self.tab_gif, text="选择源视频", command=self.select_src_video).grid(row=0, column=0, padx=4, pady=4)
        ttk.Entry(self.tab_gif, textvariable=self.var_src, width=52).grid(row=0, column=1, padx=4, pady=4)

        ttk.Button(self.tab_gif, text="输出 GIF", command=self.select_out_gif).grid(row=1, column=0, padx=4, pady=4)
        ttk.Entry(self.tab_gif, textvariable=self.var_out_gif, width=52).grid(row=1, column=1, padx=4, pady=4)

        ttk.Label(self.tab_gif, text="FPS:").grid(row=2, column=0, sticky="w", padx=4)
        ttk.Entry(self.tab_gif, textvariable=self.var_fps, width=8).grid(row=2, column=1, sticky="w", padx=4)
        ttk.Label(self.tab_gif, text="宽度(px):").grid(row=2, column=1, padx=60)
        ttk.Entry(self.tab_gif, textvariable=self.var_scale, width=8).grid(row=2, column=1, sticky="e", padx=4)

        ttk.Button(self.tab_gif, text="开始转GIF", command=self.start_gif_thread).grid(row=3, column=0, columnspan=2, pady=6)

    def select_src_video(self):
        p = filedialog.askopenfilename(title="源视频", filetypes=[("视频", "*.mp4 *.m4s *.mkv *.mov"), ("全部", "*.*")])
        if p:
            self.var_src.set(p)

    def select_out_gif(self):
        p = filedialog.asksaveasfilename(title="保存 GIF", defaultextension=".gif", filetypes=[("GIF", "*.gif")])
        if p:
            self.var_out_gif.set(p)

    def start_gif_thread(self):
        threading.Thread(target=self.video_to_gif, daemon=True).start()

    def video_to_gif(self):
        src = self.var_src.get().strip()
        out = self.var_out_gif.get().strip()
        try:
            fps = int(self.var_fps.get())
            w = int(self.var_scale.get())
        except ValueError:
            self.log("【错误】FPS、宽度必须是数字")
            messagebox.showerror("参数错误", "FPS 和 宽度填写整数")
            return
        if not src or not out:
            self.log("【错误】请选择源视频和输出位置")
            return
        if not os.path.isfile(src):
            self.log(f"【错误】不存在：{src}")
            return

        palette = "palette.png"
        cmd_pal = [
            self.ffmpeg_path, "-y", "-i", src,
            "-vf", f"fps={fps},scale={w}:-1:flags=lanczos,palettegen",
            palette
        ]
        cmd_gif = [
            self.ffmpeg_path, "-y", "-i", src, "-i", palette,
            "-filter_complex", f"fps={fps},scale={w}:-1:flags=lanczos [x]; [x][1:v] paletteuse",
            out
        ]
        self.log("\n===== 生成调色板 =====")
        ret1, _ = self.run_ffmpeg(cmd_pal)
        if ret1 != 0:
            self.log("❌ 调色板生成失败")
            return
        self.log("===== 渲染 GIF =====")
        ret2, _ = self.run_ffmpeg(cmd_gif)
        if os.path.exists(palette):
            os.remove(palette)
        if ret2 == 0:
            self.log("✅ GIF 转换成功")
            messagebox.showinfo("完成", "GIF 转换完成")
        else:
            self.log("❌ GIF 转换失败")

    # ---------------------- 公共运行、日志 ----------------------
    def run_ffmpeg(self, cmd):
        try:
            proc = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace"
            )
            for line in proc.stdout:
                self.log(line.rstrip())
            return proc.wait(), ""
        except FileNotFoundError:
            self.log("【致命】ffmpeg 不存在")
            return -1, ""
        except Exception as e:
            self.log(f"【异常】{e}")
            return -2, ""

    def build_log_area(self):
        frame = ttk.LabelFrame(self.root, text="运行日志")
        frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.log_text = tk.Text(frame, height=12)
        scroll = ttk.Scrollbar(frame, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scroll.set)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def log(self, msg):
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()


if __name__ == "__main__":
    app = tk.Tk()
    FFmpegTool(app)
    app.mainloop()

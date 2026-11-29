
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import subprocess
import threading
import shutil
import sys
from pathlib import Path
from datetime import datetime

class NihalRecorder:
    def __init__(self, root):
        self.root = root
        self.root.title("NIHAL RECORDER")
        self.root.geometry("540x430")
        self.root.configure(bg="#111318")
        self.process = None

        self.folder = Path.home() / "Videos" / "NIHAL RECORDER"
        self.folder.mkdir(parents=True, exist_ok=True)

        self.encoder = tk.StringVar(value="Intel Quick Sync")
        self.resolution = tk.StringVar(value="1920x1080")
        self.fps = tk.StringVar(value="60")

        tk.Label(root, text="NIHAL RECORDER",
                 font=("Segoe UI", 25, "bold"),
                 fg="#ff8a22", bg="#111318").pack(pady=18)

        tk.Label(root, text="LIGHTWEIGHT MINECRAFT RECORDING",
                 fg="white", bg="#111318").pack()

        panel = tk.Frame(root, bg="#202530", padx=20, pady=20)
        panel.pack(fill="both", expand=True, padx=20, pady=20)

        self.status = tk.Label(panel, text="Checking FFmpeg...",
                               bg="#202530", fg="#ffbb66")
        self.status.pack(pady=8)

        self.setting(panel, "Encoder", self.encoder,
                     ["Intel Quick Sync", "CPU (x264)"])

        self.setting(panel, "Resolution", self.resolution,
                     ["1920x1080", "1280x720"])

        self.setting(panel, "FPS", self.fps, ["60", "30"])

        self.folder_label = tk.Label(
            panel, text=str(self.folder),
            bg="#202530", fg="white", wraplength=450)
        self.folder_label.pack(pady=8)

        ttk.Button(panel, text="Change save folder",
                   command=self.change_folder).pack()

        buttons = tk.Frame(panel, bg="#202530")
        buttons.pack(fill="x", pady=18)

        self.start = tk.Button(
            buttons, text="START RECORDING",
            bg="#ff8a22", fg="black",
            font=("Segoe UI", 11, "bold"),
            command=self.start_recording)
        self.start.pack(side="left", expand=True, fill="x", padx=5)

        self.stop = tk.Button(
            buttons, text="STOP",
            bg="#454c5a", fg="white",
            font=("Segoe UI", 11, "bold"),
            command=self.stop_recording,
            state="disabled")
        self.stop.pack(side="left", expand=True, fill="x", padx=5)

        self.ffmpeg = self.find_ffmpeg()

        if self.ffmpeg:
            self.status.config(text="READY TO RECORD", fg="#69dc91")
        else:
            self.status.config(text="FFmpeg not found", fg="#ff6666")

    def setting(self, parent, label, variable, options):
        row = tk.Frame(parent, bg="#202530")
        row.pack(fill="x", pady=7)

        tk.Label(row, text=label, width=12,
                 anchor="w", fg="white",
                 bg="#202530").pack(side="left")

        ttk.Combobox(
            row, textvariable=variable,
            values=options, state="readonly"
        ).pack(side="right", fill="x", expand=True)

    def find_ffmpeg(self):
        locations = [
            Path(sys.executable).parent /
            "ffmpeg" / "bin" / "ffmpeg.exe",

            Path(__file__).parent /
            "ffmpeg" / "bin" / "ffmpeg.exe"
        ]

        for path in locations:
            if path.exists():
                return str(path)

        return shutil.which("ffmpeg")

    def change_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder = Path(folder)
            self.folder_label.config(text=str(folder))

    def start_recording(self):
        if self.process:
            return

        self.ffmpeg = self.find_ffmpeg()

        if not self.ffmpeg:
            messagebox.showerror(
                "NIHAL RECORDER",
                "FFmpeg is missing!")
            return

        output = self.folder / (
            "NIHAL_" +
            datetime.now().strftime("%Y%m%d_%H%M%S") +
            ".mkv"
        )

        cmd = [
            self.ffmpeg,
            "-hide_banner",
            "-y",
            "-f", "gdigrab",
            "-framerate", self.fps.get(),
            "-video_size", self.resolution.get(),
            "-i", "desktop"
        ]

        if self.encoder.get() == "Intel Quick Sync":
            cmd += [
                "-c:v", "h264_qsv",
                "-preset", "veryfast",
                "-global_quality", "28",
                "-look_ahead", "0"
            ]
        else:
            cmd += [
                "-c:v", "libx264",
                "-preset", "ultrafast",
                "-crf", "28",
                "-threads", "2"
            ]

        cmd += [
            "-pix_fmt", "nv12",
            "-f", "matroska",
            str(output)
        ]

        self.start.config(state="disabled")
        self.stop.config(state="normal")
        self.status.config(text="RECORDING...", fg="#ff8a22")

        def record():
            try:
                self.process = subprocess.Popen(
                    cmd,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )

                _, error = self.process.communicate()
                code = self.process.returncode
                error_text = error.decode(errors="replace")[-1500:]

                self.root.after(
                    0, lambda: self.finished(output, code, error_text)
                )

            except Exception as error:
                self.root.after(
                    0, lambda: self.failed(str(error))
                )

        threading.Thread(target=record, daemon=True).start()

    def stop_recording(self):
        if self.process and self.process.poll() is None:
            try:
                self.process.stdin.write(b"q\n")
                self.process.stdin.flush()
                self.status.config(text="SAVING RECORDING...")
                self.stop.config(state="disabled")
            except Exception:
                self.process.terminate()

    def finished(self, output, code, error):
        self.process = None
        self.start.config(state="normal")
        self.stop.config(state="disabled")

        if code == 0 and output.exists() and output.stat().st_size:
            self.status.config(text="RECORDING SAVED!", fg="#69dc91")
            messagebox.showinfo(
                "NIHAL RECORDER",
                "Saved successfully:\n" + str(output)
            )
        else:
            self.status.config(text="RECORDING FAILED", fg="#ff6666")
            messagebox.showerror(
                "Recording error",
                "Try CPU encoder if Quick Sync failed.\n\n" + error
            )

    def failed(self, error):
        self.process = None
        self.start.config(state="normal")
        self.stop.config(state="disabled")
        messagebox.showerror("NIHAL RECORDER", error)


if __name__ == "__main__":
    root = tk.Tk()
    app = NihalRecorder(root)
    root.mainloop()

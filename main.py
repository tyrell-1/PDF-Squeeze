import tkinter
from tkinter import ttk, filedialog, messagebox
import sv_ttk
import sys
import pywinstyles
import os
import threading
import ctypes
from ctypes import windll
from tkinterdnd2 import DND_FILES, TkinterDnD
from PIL import Image, ImageTk 

import compressor

class PDFCompressorApp(TkinterDnD.Tk): 
    def __init__(self):
        super().__init__()

        # 1. Setup Window & Assets
        self.setup_assets() 
        self.title("PDF Squeeze")
        self.geometry("600x850") 
        self.resizable(False, False)
        
        try:
            windll.shcore.SetProcessDpiAwareness(1) 
        except Exception:
            windll.user32.SetProcessDPIAware()

        if os.path.exists(self.icon_path): self.iconbitmap(self.icon_path)

        # 2. Theme & Styles
        sv_ttk.set_theme("dark")
        self.apply_theme_to_titlebar()
        self.apply_global_styles() 

        # 3. Data Variables
        self.output_folder_path = tkinter.StringVar()
        self.selected_file_path = None
        self.target_progress = 0.0 
        self.current_progress = 0.0
        self.animation_running = False

        # 4. Build UI
        self.setup_ui()

    # --- Setup & Styles ---
    def load_font_windows(self, font_path):
        try:
            ctypes.windll.gdi32.AddFontResourceExW(ctypes.create_unicode_buffer(font_path), 0x10, 0)
            return True
        except: return False

    def setup_assets(self):
        self.assets_dir = os.path.join(os.path.dirname(__file__), 'assets')
        
        font_name = "Comfortaa-Bold.ttf" 
        font_path = os.path.join(self.assets_dir, 'fonts', font_name)
        
        self.main_font = "Segoe UI"
        if os.path.exists(font_path):
            if self.load_font_windows(font_path):
                self.main_font = "Comfortaa"

        self.icon_path = os.path.join(self.assets_dir, 'icons', 'icon.ico')

        self.icons = {}
        try:
            self.icons['upload'] = self.load_image("upload.png", (64, 64))
            self.icons['pdf'] = self.load_image("pdf.png", (48, 48))
            self.icons['check'] = self.load_image("check.png", (24, 24))
        except: pass
    
    def apply_global_styles(self):
        """Force applies the custom font to Tkinter's internal option database."""
        self.option_add("*Font", (self.main_font, 10))
        
        style = ttk.Style()
        style.configure(".", font=(self.main_font, 10))
        
        # --- TYPOGRAPHY UPDATES ---
        # Much bigger, bolder title
        style.configure("Title.TLabel", font=(self.main_font, 40, "bold")) 
        # Larger, lighter subtitle for better readability
        style.configure("Subtitle.TLabel", font=(self.main_font, 14), foreground="#cccccc")
        
        style.configure("Header.TLabel", font=(self.main_font, 11, "bold"))
        style.configure("TButton", font=(self.main_font, 11, "bold"))
        style.configure("Accent.TButton", font=(self.main_font, 11, "bold"))
        style.configure("TRadiobutton", font=(self.main_font, 11))

    def load_image(self, filename, size):
        path = os.path.join(self.assets_dir, 'icons', filename)
        if os.path.exists(path):
            return ImageTk.PhotoImage(Image.open(path).resize(size, Image.Resampling.LANCZOS))
        return None

    def apply_theme_to_titlebar(self):
        version = sys.getwindowsversion()
        if version.major == 10 and version.build >= 22000: pywinstyles.change_header_color(self, "#1c1c1c")
        elif version.major == 10: pywinstyles.apply_style(self, "dark"); self.wm_attributes("-alpha", 0.99); self.wm_attributes("-alpha", 1)

    # --- UI Construction ---
    def setup_ui(self):
        self.main_frame = ttk.Frame(self, padding=40)
        self.main_frame.pack(fill="both", expand=True)

        # --- UPDATED HEADER (Direct Font Override) ---
        # We pass font=(...) directly here. This forces the size regardless of the theme.
        
        # TITLE: Size 32, Bold
        title_lbl = ttk.Label(
            self.main_frame, 
            text="PDF Squeeze", 
            font=(self.main_font, 32, "bold"),
            foreground="#ffffff" # Force white text
        )
        title_lbl.pack(anchor="center", pady=(10, 5))
        
        # DESCRIPTION: Size 14, Light Gray
        desc_lbl = ttk.Label(
            self.main_frame, 
            text="Optimize your PDFs instantly", 
            font=(self.main_font, 14), 
            foreground="#cccccc" 
        )
        desc_lbl.pack(anchor="center", pady=(5, 35))

        # --- Drop Zone ---
        self.canvas_bg = "#2d2d2d"
        self.drop_canvas = tkinter.Canvas(self.main_frame, width=500, height=200, bg=self.canvas_bg, highlightthickness=0)
        self.drop_canvas.pack(pady=(0, 20))
        self.render_empty_drop_zone()
        
        self.drop_canvas.drop_target_register(DND_FILES)
        self.drop_canvas.dnd_bind('<<Drop>>', self.handle_drop)
        self.drop_canvas.dnd_bind('<<DragEnter>>', lambda e: self.animate_hover(True))
        self.drop_canvas.dnd_bind('<<DragLeave>>', lambda e: self.animate_hover(False))

        # --- Settings Container ---
        self.settings_container = ttk.Frame(self.main_frame)
        self.settings_container.pack(fill="x")

        # 1. Output Folder
        lbl_frame_out = ttk.LabelFrame(self.settings_container, text="Output Destination", padding=15)
        lbl_frame_out.pack(fill="x", pady=5)
        
        frame_path = ttk.Frame(lbl_frame_out)
        frame_path.pack(fill="x")
        self.ent_path = ttk.Entry(frame_path, textvariable=self.output_folder_path)
        self.ent_path.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ttk.Button(frame_path, text="Browse", command=self.browse_output_folder).pack(side="right")

        # 2. Quality Settings
        lbl_frame_mode = ttk.LabelFrame(self.settings_container, text="Compression Strength", padding=15)
        lbl_frame_mode.pack(fill="x", pady=10)
        
        self.mode_var = tkinter.StringVar(value="balanced")
        modes = [("Low (Best Quality)", "low", 0), ("Balanced", "balanced", 1), ("High (Smallest Size)", "high", 2)]
        lbl_frame_mode.columnconfigure((0,1,2), weight=1)
        for text, val, col in modes:
            ttk.Radiobutton(lbl_frame_mode, text=text, variable=self.mode_var, value=val).grid(row=0, column=col)

        # 3. Advanced Settings
        lbl_frame_adv = ttk.LabelFrame(self.settings_container, text="Advanced", padding=15)
        lbl_frame_adv.pack(fill="x", pady=5)

        self.gray_var = tkinter.BooleanVar(value=False)
        toggle_frame = ttk.Frame(lbl_frame_adv)
        toggle_frame.pack(fill="x")
        
        ttk.Label(toggle_frame, text="Convert to Grayscale (Black & White)").pack(side="left")
        ttk.Checkbutton(toggle_frame, style="Switch.TCheckbutton", variable=self.gray_var).pack(side="right")

        # --- Action ---
        self.progress_var = tkinter.DoubleVar()
        self.progress = ttk.Progressbar(self.main_frame, variable=self.progress_var, maximum=100)
        self.progress.pack(fill="x", pady=(20, 5))
        
        self.compress_btn = ttk.Button(self.main_frame, text="Start Compression", state="disabled", command=self.start_compression_thread)
        self.compress_btn.pack(fill="x", pady=(5, 0), ipady=10)

        self.status_lbl = ttk.Label(self.main_frame, text="", font=(self.main_font, 9))
        self.status_lbl.pack(pady=(10,0))

    # --- Canvas & Input Handlers ---
    def render_empty_drop_zone(self):
        self.drop_canvas.delete("all")
        self.rect_id = self.drop_canvas.create_rectangle(5, 5, 495, 195, outline="#555555", width=2, dash=(10, 10))
        if self.icons.get('upload'): self.drop_canvas.create_image(250, 70, image=self.icons['upload'])
        
        self.drop_canvas.create_text(250, 120, text="Drag & Drop PDF here", font=(self.main_font, 12, "bold"), fill="#ffffff")
        
        self.browse_btn = ttk.Button(self.drop_canvas, text="Browse Files", style="Accent.TButton", command=self.browse_file)
        self.drop_canvas.create_window(250, 160, window=self.browse_btn)

    def render_file_preview(self, name, size_mb):
        self.drop_canvas.delete("all")
        self.rect_id = self.drop_canvas.create_rectangle(5, 5, 495, 195, outline="#4cc2ff", width=2)
        if self.icons.get('pdf'): self.drop_canvas.create_image(250, 60, image=self.icons['pdf'])
        
        self.drop_canvas.create_text(250, 100, text=name, font=(self.main_font, 11, "bold"), fill="#ffffff")
        self.drop_canvas.create_text(250, 125, text=f"{size_mb:.2f} MB", font=(self.main_font, 10), fill="#a0a0a0")
        
        btn = ttk.Button(self.drop_canvas, text="Change File", command=self.browse_file)
        self.drop_canvas.create_window(250, 160, window=btn)

    def animate_hover(self, state): self.drop_canvas.config(bg="#3a3a3a" if state else self.canvas_bg)

    def handle_drop(self, event):
        self.animate_hover(False)
        path = event.data
        if path.startswith('{') and path.endswith('}'): path = path[1:-1]
        self.process_file(path)

    def browse_file(self):
        path = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if path: self.process_file(path)

    def browse_output_folder(self):
        path = filedialog.askdirectory()
        if path: self.output_folder_path.set(path)

    def process_file(self, file_path):
        if not file_path.lower().endswith(".pdf"):
            messagebox.showerror("Invalid File", "Please select a PDF file.")
            return
        self.selected_file_path = file_path
        size_mb = os.path.getsize(file_path) / (1024 * 1024)
        name = os.path.basename(file_path)
        self.render_file_preview(name, size_mb)
        self.output_folder_path.set(os.path.dirname(file_path))
        self.compress_btn.config(state="normal", style="Accent.TButton")
        self.status_lbl.config(text="")
        self.progress_var.set(0)

    # --- Compression Logic ---

    def start_compression_thread(self):
        self.compress_btn.config(state="disabled", text="Initializing...")
        
        self.progress_var.set(0)
        self.current_progress = 0.0
        self.target_progress = 0.0
        self.animation_running = True
        
        self.progress.config(mode='indeterminate')
        self.progress.start(10)
        
        threading.Thread(target=self.run_compression, daemon=True).start()

    def update_progress_target(self, msg_type, value):
        if msg_type == "START":
            self.main_frame.after(0, lambda: self._init_determinate_mode(value))
        elif msg_type == "UPDATE":
            self.target_progress = value

    def _init_determinate_mode(self, total_pages):
        self.progress.stop()
        self.progress.config(mode='determinate', maximum=total_pages)
        self.compress_btn.config(text=f"Processing ({total_pages} pages)...")
        self.animate_smoothly()

    def animate_smoothly(self):
        if not self.animation_running: return
        diff = self.target_progress - self.current_progress
        if diff > 0.01:
            step = diff * 0.15 
            self.current_progress += step
            self.progress_var.set(self.current_progress)
        elif diff > 0:
             self.current_progress = self.target_progress
             self.progress_var.set(self.target_progress)
        self.after(16, self.animate_smoothly)

    def run_compression(self):
        try:
            fname = os.path.basename(self.selected_file_path)
            name, ext = os.path.splitext(fname)
            new_name = f"{name}_compressed{ext}"
            out_dir = self.output_folder_path.get()
            if not os.path.exists(out_dir): os.makedirs(out_dir)
            output_path = os.path.join(out_dir, new_name)
            
            mode = self.mode_var.get()
            grayscale = self.gray_var.get()

            success = compressor.compress_pdf(
                self.selected_file_path, 
                output_path, 
                mode, 
                grayscale,
                self.update_progress_target
            )
            
            self.after(0, lambda: self.compression_complete(success, output_path))
        except Exception as e:
             self.after(0, lambda: messagebox.showerror("Error", str(e)))
             self.after(0, lambda: self.reset_ui())

    def compression_complete(self, success, output_path):
        self.animation_running = False 
        self.progress.stop()
        self.reset_ui()
        if success:
            self.progress_var.set(self.progress['maximum']) 
            old_size = os.path.getsize(self.selected_file_path)
            new_size = os.path.getsize(output_path)
            savings = (1 - (new_size / old_size)) * 100
            self.status_lbl.config(
                text=f"Done! Reduced by {savings:.1f}%.", 
                foreground="#6cc25b"
            )
            messagebox.showinfo("Success", f"Saved to:\n{output_path}\n\nNew Size: {new_size/1024/1024:.2f} MB")
        else:
            self.status_lbl.config(text="Compression failed.", foreground="#ff5555")

    def reset_ui(self):
        self.compress_btn.config(state="normal", text="Start Compression")

if __name__ == "__main__":
    app = PDFCompressorApp()
    app.mainloop()
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import time

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.style
import matplotlib.dates as mdates
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

BG = "lightblue"
COLORS = ["blue", "red", "green", "orange", "purple", "brown"]

# Nama di combobox -> nama asli di matplotlib
STYLES = {"seaborn": "seaborn-v0_8"}
CMAPS = {"warm": "autumn"}


class DataVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Data Visualizer - Professional Data Visualization Tool")
        self.root.geometry("1200x800")
        self.root.configure(bg="white")

        # Data
        self.current_data = None
        self.realtime_data = []
        self.max_points = 50
        self.sample_index = 0
        self.after_id = None
        self.annotations = []
        self.redraw = None  # fungsi penggambar tampilan yang sedang aktif

        self.setup_status_bar()  # paling awal agar tidak terdesak panel lain
        self.setup_ui()
        self.setup_plot()
        self.setup_controls()
        self.setup_data_controls()
        self.setup_export_controls()
        self.setup_interactive_features()
        self.setup_theme_controls()
        self.create_menu_bar()
        self.setup_keyboard_shortcuts()
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.update_plot()
        self.update_status("Ready - Load data or use function generator")

    # ================== MODUL 1: LAYOUT DAN EMBEDDING ==================
    def setup_ui(self):
        main_frame = tk.Frame(self.root, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Panel kiri dibuat bisa di-scroll karena kontrolnya banyak
        side_frame = tk.Frame(main_frame, bg=BG, width=270)
        side_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        side_frame.pack_propagate(False)

        scroll_canvas = tk.Canvas(side_frame, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(side_frame, orient=tk.VERTICAL,
                                  command=scroll_canvas.yview)
        scroll_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.control_frame = tk.Frame(scroll_canvas, bg=BG)
        window = scroll_canvas.create_window((0, 0), window=self.control_frame,
                                             anchor="nw")
        self.control_frame.bind(
            "<Configure>",
            lambda e: scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all")))
        scroll_canvas.bind(
            "<Configure>",
            lambda e: scroll_canvas.itemconfig(window, width=e.width))

        # Scroll dengan mouse wheel (Windows/Mac dan Linux)
        def on_wheel(event):
            if str(event.widget).startswith(str(side_frame)):
                up = event.num == 4 or event.delta > 0
                scroll_canvas.yview_scroll(-2 if up else 2, "units")

        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.root.bind_all(sequence, on_wheel)

        # Frame untuk plot (kanan)
        self.plot_frame = tk.Frame(main_frame, bg="white")
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.add_label("KONTROL VISUALISASI", size=14, pady=20)

    def setup_plot(self):
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)

        # Toolbar dipasang lebih dulu di bawah agar tidak terpotong
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.plot_frame,
                                            pack_toolbar=False)
        self.toolbar.update()
        self.toolbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    # ================== FUNGSI BANTU ==================
    def add_label(self, text, size=12, pady=(15, 5)):
        label = tk.Label(self.control_frame, text=text,
                         font=("Arial", size, "bold"), bg=BG)
        label.pack(pady=pady)
        return label

    def add_scale(self, variable, from_, to, resolution, command=None):
        scale = tk.Scale(self.control_frame, from_=from_, to=to,
                         resolution=resolution, orient=tk.HORIZONTAL,
                         variable=variable, length=200, bg=BG)
        scale.pack(pady=5)
        # command dipasang setelah widget siap
        if command:
            self.root.update_idletasks()
            scale.config(command=command)
        return scale

    def add_combo(self, variable, values, command):
        combo = ttk.Combobox(self.control_frame, textvariable=variable,
                             values=values, state="readonly", width=18)
        combo.pack(pady=5)
        combo.bind("<<ComboboxSelected>>", command)
        return combo

    def add_value_label(self, variable):
        label = tk.Label(self.control_frame, text=f"Nilai: {variable.get()}",
                         font=("Arial", 10), bg=BG)
        label.pack()
        return label

    def reset_axes(self):
        """Kembalikan figure ke satu plot kosong."""
        self.clear_figure()
        self.ax = self.fig.add_subplot(111)

    def clear_figure(self):
        self.fig.clear()
        self.toolbar.update()
        self.fig.set_facecolor(matplotlib.rcParams["figure.facecolor"])
        self.annotations = []

    def apply_grid(self, ax):
        if self.show_grid.get():
            ax.grid(True, alpha=0.3)
        else:
            ax.grid(False)

    def get_colors(self, n_colors):
        scheme = self.color_scheme.get()
        if scheme == "default":
            return [COLORS[i % len(COLORS)] for i in range(n_colors)]
        cmap = matplotlib.colormaps[CMAPS.get(scheme, scheme)]
        return [cmap(i / max(1, n_colors - 1)) for i in range(n_colors)]

    def refresh_canvas(self):
        self.fig.tight_layout()
        self.canvas.draw()

    # ================== MODUL 2: KONTROL INTERAKTIF ==================
    def setup_controls(self):
        self.frequency = tk.DoubleVar(value=1.0)
        self.amplitude = tk.DoubleVar(value=1.0)
        self.phase = tk.DoubleVar(value=0.0)

        self.add_label("Frekuensi:")
        self.add_scale(self.frequency, 0.1, 5.0, 0.1, self.on_parameter_change)
        self.freq_value_label = self.add_value_label(self.frequency)

        self.add_label("Amplitudo:")
        self.add_scale(self.amplitude, 0.1, 3.0, 0.1, self.on_parameter_change)
        self.amp_value_label = self.add_value_label(self.amplitude)

        self.add_label("Phase:")
        self.add_scale(self.phase, 0.0, 6.28, 0.1, self.on_parameter_change)
        self.phase_value_label = self.add_value_label(self.phase)

        self.add_label("Jenis Fungsi:")
        self.function_type = tk.StringVar(value="sin")
        self.add_combo(self.function_type, ["sin", "cos", "tan", "exp", "log"],
                       self.on_function_change)

        self.add_label("Warna Garis:")
        self.line_color = tk.StringVar(value="blue")
        self.add_combo(self.line_color,
                       ["blue", "red", "green", "orange", "purple", "brown", "pink"],
                       self.on_style_change)

        self.add_label("Style Garis:")
        self.line_style = tk.StringVar(value="-")
        self.add_combo(self.line_style, ["-", "--", "-.", ":", "o-", "s-", "^-"],
                       self.on_style_change)

        self.add_label("Ketebalan Garis:")
        self.line_width = tk.DoubleVar(value=2.0)
        self.add_scale(self.line_width, 0.5, 5.0, 0.5, self.on_style_change)

    def on_parameter_change(self, value=None):
        self.freq_value_label.config(text=f"Nilai: {self.frequency.get()}")
        self.amp_value_label.config(text=f"Nilai: {self.amplitude.get()}")
        self.phase_value_label.config(text=f"Nilai: {round(self.phase.get(), 2)}")
        self.update_plot()

    def on_function_change(self, event=None):
        self.update_plot()

    def on_style_change(self, value=None):
        self.update_plot()

    def update_plot(self):
        """Plot fungsi matematika sesuai kontrol."""
        start_time = time.time()
        self.redraw = self.update_plot
        self.stop_realtime()
        if hasattr(self, "use_subplot"):
            self.use_subplot.set(False)
        self.reset_axes()

        x = np.linspace(0, 10, 100)
        freq = self.frequency.get()
        amp = self.amplitude.get()
        phase = round(self.phase.get(), 2)
        func_type = self.function_type.get()

        if func_type == "sin":
            y = amp * np.sin(freq * x + phase)
            title = f"y = {amp} × sin({freq}x + {phase})"
        elif func_type == "cos":
            y = amp * np.cos(freq * x + phase)
            title = f"y = {amp} × cos({freq}x + {phase})"
        elif func_type == "tan":
            y = np.clip(amp * np.tan(freq * x + phase), -10, 10)
            title = f"y = {amp} × tan({freq}x + {phase})"
        elif func_type == "exp":
            y = np.clip(amp * np.exp(freq * (x - 5) + phase), 0, 100)
            title = f"y = {amp} × exp({freq}(x-5) + {phase})"
        else:  # log
            y = amp * np.log(freq * x + 1) + phase
            title = f"y = {amp} × log({freq}x + 1) + {phase}"

        # "o-", "s-", "^-" berisi marker + garis, jadi dipisah
        style = self.line_style.get()
        marker = style[0] if style[0] in "os^" else None
        linestyle = "-" if marker else style

        self.ax.plot(x, y, linestyle=linestyle, marker=marker,
                     color=self.line_color.get(),
                     linewidth=self.line_width.get())
        self.ax.set_title(title, fontsize=14)
        self.ax.set_xlabel("X", fontsize=12)
        self.ax.set_ylabel("Y", fontsize=12)
        self.apply_grid(self.ax)
        self.refresh_canvas()
        self.update_performance_info(start_time)
        self.update_status("Plot ready")

    # ================== MODUL 3: DATA, SUBPLOT, REAL-TIME ==================
    def setup_data_controls(self):
        tk.Frame(self.control_frame, height=2, bg="darkblue").pack(fill=tk.X, pady=20)
        self.add_label("VISUALISASI DATA", size=14, pady=10)

        tk.Button(self.control_frame, text="Load Data CSV",
                  font=("Arial", 11, "bold"), command=self.load_data,
                  bg="orange", fg="white", width=20).pack(pady=5)
        tk.Button(self.control_frame, text="Generate Sample Data",
                  font=("Arial", 11), command=self.generate_sample_data,
                  bg="green", fg="white", width=20).pack(pady=5)

        self.data_info_label = tk.Label(
            self.control_frame, text="Belum ada data dimuat",
            font=("Arial", 9), bg=BG, wraplength=200)
        self.data_info_label.pack(pady=10)

        # Jenis plot data
        self.add_label("Jenis Plot:")
        self.plot_type = tk.StringVar(value="line")
        self.add_combo(self.plot_type, ["line", "scatter", "bar", "histogram", "box"],
                       self.on_plot_type_change)

        # Multiple subplot
        self.use_subplot = tk.BooleanVar(value=False)
        tk.Checkbutton(self.control_frame, text="Gunakan Multiple Subplot",
                       variable=self.use_subplot, command=self.toggle_subplot,
                       font=("Arial", 10), bg=BG).pack(pady=10)

        # Real-time
        self.add_label("Real-time Simulation:")
        self.realtime_active = tk.BooleanVar(value=False)
        self.realtime_btn = tk.Button(
            self.control_frame, text="Start Real-time", font=("Arial", 11),
            command=self.toggle_realtime, bg="red", fg="white", width=20)
        self.realtime_btn.pack(pady=5)

        tk.Label(self.control_frame, text="Update Speed (ms):",
                 font=("Arial", 10), bg=BG).pack(pady=(10, 2))
        self.update_speed = tk.IntVar(value=500)
        self.add_scale(self.update_speed, 100, 2000, 100)

    def load_data(self):
        file_path = filedialog.askopenfilename(
            title="Pilih file CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not file_path:
            return

        self.update_status("Loading data...")
        try:
            data = pd.read_csv(file_path)
            if data.empty:
                raise ValueError("File tidak berisi data")

            # Ubah kolom tanggal (teks) menjadi datetime
            for col in data.columns:
                if "date" in str(col).lower() or "tanggal" in str(col).lower():
                    try:
                        data[col] = pd.to_datetime(data[col])
                    except (ValueError, TypeError):
                        pass  # biarkan sebagai teks

            self.current_data = data
            rows, cols = data.shape
            self.data_info_label.config(
                text=f"Data dimuat:\n{rows} baris, {cols} kolom\n"
                     f"File: {os.path.basename(file_path)}")
            self.plot_data()
            self.update_status(f"Data loaded: {rows} rows")
        except Exception as e:
            self.update_status("Gagal memuat data")
            messagebox.showerror("Error", f"Gagal membaca file:\n{e}")

    def generate_sample_data(self):
        dates = pd.date_range(start="2023-01-01", end="2023-12-31", freq="D")
        n = len(dates)
        season = np.sin(2 * np.pi * np.arange(n) / 365.25)

        sales = np.linspace(100, 200, n) + 30 * season + np.random.normal(0, 15, n)
        temperature = 25 + 10 * season + np.random.normal(0, 5, n)

        self.current_data = pd.DataFrame({
            "Date": dates,
            "Sales": sales,
            "Temperature": temperature,
            "Category_A": sales * 0.6 + np.random.normal(0, 10, n),
            "Category_B": sales * 0.4 + np.random.normal(0, 8, n),
        })

        rows, cols = self.current_data.shape
        self.data_info_label.config(
            text=f"Sample data dibuat:\n{rows} baris, {cols} kolom\n"
                 "Data penjualan tahunan")
        self.plot_data()

    def plot_data(self):
        self.use_subplot.set(False)
        self.plot_data_advanced()

    def on_plot_type_change(self, event=None):
        if self.current_data is not None:
            self.plot_data()
        else:
            messagebox.showwarning("Peringatan", "Muat data terlebih dahulu!")

    def plot_data_advanced(self):
        if not self.validate_data_requirements():
            return
        self.safe_execute(self._plot_data, "Failed to plot data")

    def _plot_data(self):
        start_time = time.time()
        self.update_status("Plotting data...")
        self.redraw = self.plot_data_advanced
        self.stop_realtime()
        self.reset_axes()

        data = self.current_data
        numeric = data.select_dtypes(include=[np.number]).columns
        dates = data.select_dtypes(include=["datetime", "datetimetz"]).columns
        plot_type = self.plot_type.get()
        colors = self.get_colors(max(1, len(numeric)))

        if plot_type == "line":
            if len(dates) > 0:
                for i, col in enumerate(numeric[:3]):
                    self.ax.plot(data[dates[0]], data[col], color=colors[i],
                                 label=col, linewidth=2)
                locator = mdates.AutoDateLocator()
                self.ax.xaxis.set_major_locator(locator)
                self.ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
                self.ax.fmt_xdata = mdates.DateFormatter("%Y-%m-%d")
                self.ax.set_xlabel("Tanggal")
                self.ax.set_ylabel("Nilai")
                self.ax.legend()
            else:
                self.ax.plot(data[numeric[0]], color=colors[0], linewidth=2)
                self.ax.set_xlabel("Index")
                self.ax.set_ylabel(numeric[0])
        elif plot_type == "scatter":
            if len(numeric) >= 2:
                self.ax.scatter(data[numeric[0]], data[numeric[1]],
                                alpha=0.6, s=50, color=colors[0])
                self.ax.set_xlabel(numeric[0])
                self.ax.set_ylabel(numeric[1])
            else:
                messagebox.showinfo("Info", "Scatter butuh minimal 2 kolom numerik")
        elif plot_type == "bar":
            sample = data[numeric[0]].head(20)
            self.ax.bar(range(len(sample)), sample, color=colors[0])
            self.ax.set_xlabel("Index")
            self.ax.set_ylabel(numeric[0])
        elif plot_type == "histogram":
            self.ax.hist(data[numeric[0]].dropna(), bins=30, alpha=0.7,
                         color=colors[0], edgecolor="black")
            self.ax.set_xlabel(numeric[0])
            self.ax.set_ylabel("Frekuensi")
        elif plot_type == "box":
            columns = numeric[:5]
            boxes = self.ax.boxplot([data[col].dropna() for col in columns],
                                    patch_artist=True)
            for patch, color in zip(boxes["boxes"], colors):
                patch.set_facecolor(color)
            self.ax.set_xticks(range(1, len(columns) + 1))
            self.ax.set_xticklabels(columns, rotation=45)
            self.ax.set_ylabel("Nilai")

        self.ax.set_title(f"{plot_type.title()} Plot")
        self.apply_grid(self.ax)
        self.refresh_canvas()
        self.update_performance_info(start_time)
        self.update_status("Plot ready")

    def toggle_subplot(self):
        if self.current_data is None:
            messagebox.showwarning("Peringatan", "Muat data terlebih dahulu!")
            self.use_subplot.set(False)
        elif self.use_subplot.get():
            self.setup_subplot()
        else:
            self.setup_single_plot()

    def setup_single_plot(self):
        self.plot_data_advanced()

    def setup_subplot(self):
        data = self.current_data
        numeric = data.select_dtypes(include=[np.number]).columns

        if len(numeric) < 2:
            messagebox.showinfo("Info", "Minimal 2 kolom numerik diperlukan untuk subplot")
            self.use_subplot.set(False)
            self.setup_single_plot()
            return

        start_time = time.time()
        self.redraw = self.setup_subplot
        self.stop_realtime()
        self.clear_figure()

        n_plots = min(len(numeric), 6)
        colors = self.get_colors(n_plots)
        if n_plots == 2:
            rows, cols = 1, 2
        elif n_plots <= 4:
            rows, cols = 2, 2
        else:
            rows, cols = 2, 3

        for i in range(n_plots):
            ax = self.fig.add_subplot(rows, cols, i + 1)
            col = numeric[i]

            if i % 4 == 0:
                ax.plot(data[col], color=colors[i], linewidth=1.5)
                ax.set_title(f"Line: {col}")
            elif i % 4 == 1:
                ax.hist(data[col].dropna(), bins=20, alpha=0.7, color=colors[i])
                ax.set_title(f"Histogram: {col}")
            elif i % 4 == 2:
                ax.boxplot(data[col].dropna())
                ax.set_title(f"Box: {col}")
            else:
                ax.scatter(data[numeric[0]], data[col], alpha=0.6, color=colors[i])
                ax.set_title(f"Scatter: {col}")
            self.apply_grid(ax)

        self.refresh_canvas()
        self.update_performance_info(start_time)
        self.update_status("Plot ready")

    def toggle_realtime(self):
        if self.realtime_active.get():
            self.stop_realtime()
            return

        self.realtime_active.set(True)
        self.realtime_btn.config(text="Stop Real-time", bg="green")
        self.use_subplot.set(False)
        self.reset_axes()
        self.redraw = self.update_realtime_plot
        self.update_status("Real-time berjalan")
        self.realtime_loop()

    def stop_realtime(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
            self.update_status("Real-time dihentikan")
        if hasattr(self, "realtime_btn"):
            self.realtime_active.set(False)
            self.realtime_btn.config(text="Start Real-time", bg="red")

    def realtime_loop(self):
        # after() dipakai sebagai pengganti thread: Tkinter tidak aman
        # jika diakses dari thread lain
        t = self.sample_index
        self.sample_index += 1

        self.realtime_data.append({
            "timestamp": t,
            "sensor1": 50 + 20 * np.sin(t * 0.1) + np.random.normal(0, 5),
            "sensor2": 30 + 15 * np.cos(t * 0.15) + np.random.normal(0, 3),
            "sensor3": 40 + 10 * np.sin(t * 0.08) + np.random.normal(0, 4),
        })
        if len(self.realtime_data) > self.max_points:
            self.realtime_data.pop(0)

        self.update_realtime_plot()
        self.after_id = self.root.after(self.update_speed.get(), self.realtime_loop)

    def update_realtime_plot(self):
        if not self.realtime_data:
            return

        start_time = time.time()
        timestamps = [d["timestamp"] for d in self.realtime_data]
        self.ax.clear()
        self.annotations = []
        for i, color in enumerate(self.get_colors(3), start=1):
            self.ax.plot(timestamps, [d[f"sensor{i}"] for d in self.realtime_data],
                         color=color, label=f"Sensor {i}", linewidth=2)

        self.ax.set_title("Real-time Sensor Data")
        self.ax.set_xlabel("Time")
        self.ax.set_ylabel("Value")
        self.ax.legend(loc="upper left")
        self.apply_grid(self.ax)
        if len(timestamps) > 10:
            self.ax.set_xlim(timestamps[0], timestamps[-1])
        self.canvas.draw()
        self.update_performance_info(start_time)

    # ================== MODUL 4: EXPORT, ANOTASI, TEMA, STATUS ==================
    def setup_export_controls(self):
        tk.Frame(self.control_frame, height=2, bg="darkblue").pack(fill=tk.X, pady=20)
        self.add_label("EXPORT & SAVE", size=14, pady=10)

        tk.Button(self.control_frame, text="Save Plot",
                  font=("Arial", 11, "bold"), command=self.save_plot,
                  bg="purple", fg="white", width=20).pack(pady=5)

        tk.Label(self.control_frame, text="Format:",
                 font=("Arial", 10), bg=BG).pack(pady=(10, 2))
        self.export_format = tk.StringVar(value="png")
        ttk.Combobox(self.control_frame, textvariable=self.export_format,
                     values=["png", "jpg", "pdf", "svg", "eps"],
                     state="readonly", width=18).pack(pady=5)

        tk.Label(self.control_frame, text="Resolusi (DPI):",
                 font=("Arial", 10), bg=BG).pack(pady=(10, 2))
        self.dpi_setting = tk.IntVar(value=300)
        self.add_scale(self.dpi_setting, 100, 600, 50)

        tk.Button(self.control_frame, text="Export Data CSV",
                  font=("Arial", 11), command=self.export_data_csv,
                  bg="brown", fg="white", width=20).pack(pady=5)

    def save_plot(self):
        format_ext = self.export_format.get()
        dpi = self.dpi_setting.get()
        file_path = filedialog.asksaveasfilename(
            title="Simpan Plot",
            defaultextension=f".{format_ext}",
            filetypes=[(f"{format_ext.upper()} files", f"*.{format_ext}"),
                       ("All files", "*.*")])
        if not file_path:
            return

        try:
            # Warna latar mengikuti tema agar teks tema gelap tetap terbaca
            self.fig.savefig(file_path, dpi=dpi, bbox_inches="tight",
                             facecolor=self.fig.get_facecolor(), edgecolor="none")
            self.update_status("Plot disimpan")
            messagebox.showinfo(
                "Berhasil",
                f"Plot berhasil disimpan ke:\n{file_path}\nResolusi: {dpi} DPI")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal menyimpan plot:\n{e}")

    def export_data_csv(self):
        if self.current_data is None:
            messagebox.showwarning("Peringatan", "Tidak ada data untuk diekspor!")
            return

        file_path = filedialog.asksaveasfilename(
            title="Export Data ke CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not file_path:
            return

        try:
            self.current_data.to_csv(file_path, index=False)
            self.update_status("Data diekspor")
            messagebox.showinfo("Berhasil", f"Data berhasil diekspor ke:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mengekspor data:\n{e}")

    def setup_interactive_features(self):
        self.interactive_mode = tk.BooleanVar(value=False)
        self.click_cid = None

        tk.Checkbutton(self.control_frame, text="Mode Interaktif (Click to Annotate)",
                       variable=self.interactive_mode, command=self.toggle_interactive,
                       font=("Arial", 10), bg=BG, wraplength=200).pack(pady=10)
        tk.Button(self.control_frame, text="Clear Annotations",
                  font=("Arial", 10), command=self.clear_annotations,
                  bg="gray", fg="white", width=20).pack(pady=5)

    def toggle_interactive(self):
        if self.interactive_mode.get():
            self.click_cid = self.canvas.mpl_connect("button_press_event",
                                                     self.on_plot_click)
            self.update_status("Mode interaktif aktif: klik pada plot")
        elif self.click_cid is not None:
            self.canvas.mpl_disconnect(self.click_cid)
            self.click_cid = None
            self.update_status("Mode interaktif nonaktif")

    def on_plot_click(self, event):
        # Abaikan klik di luar plot atau saat zoom/pan sedang dipakai
        if event.inaxes is None or str(self.toolbar.mode):
            return

        x, y = event.xdata, event.ydata
        annotation = event.inaxes.annotate(
            f"({event.inaxes.format_xdata(x).strip()}, {y:.2f})",
            xy=(x, y), xytext=(10, 10), textcoords="offset points", color="black",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.7),
            arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0"))
        self.annotations.append(annotation)
        self.canvas.draw()

    def clear_annotations(self):
        for annotation in self.annotations:
            annotation.remove()
        self.annotations = []
        self.canvas.draw()

    def setup_theme_controls(self):
        self.add_label("TEMA & STYLE", size=14, pady=(20, 10))

        tk.Label(self.control_frame, text="Plot Style:",
                 font=("Arial", 10), bg=BG).pack(pady=(5, 2))
        self.plot_style = tk.StringVar(value="default")
        self.add_combo(self.plot_style,
                       ["default", "ggplot", "seaborn", "classic", "dark_background"],
                       self.on_theme_change)

        tk.Label(self.control_frame, text="Color Scheme:",
                 font=("Arial", 10), bg=BG).pack(pady=(10, 2))
        self.color_scheme = tk.StringVar(value="default")
        self.add_combo(self.color_scheme,
                       ["default", "viridis", "plasma", "inferno", "cool", "warm"],
                       self.on_color_scheme_change)

        self.show_grid = tk.BooleanVar(value=True)
        tk.Checkbutton(self.control_frame, text="Show Grid",
                       variable=self.show_grid, command=self.update_grid,
                       font=("Arial", 10), bg=BG).pack(pady=(5, 20))

    def on_theme_change(self, event=None):
        style = self.plot_style.get()
        try:
            matplotlib.style.use("default")  # reset agar style tidak menumpuk
            matplotlib.style.use(STYLES.get(style, style))
        except OSError:
            messagebox.showerror("Error", f"Style '{style}' tidak tersedia")
            self.plot_style.set("default")
        self.redraw_current()

    def on_color_scheme_change(self, event=None):
        self.redraw_current()

    def redraw_current(self):
        """Gambar ulang tampilan aktif dengan tema terbaru."""
        if self.redraw == self.update_realtime_plot:
            self.reset_axes()
        self.redraw()

    def update_grid(self):
        for ax in self.fig.axes:
            self.apply_grid(ax)
        self.canvas.draw()

    def setup_status_bar(self):
        status_bar = tk.Frame(self.root, bg="gray", height=30)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        status_bar.pack_propagate(False)

        self.status_label = tk.Label(status_bar, text="Ready", bg="gray",
                                     fg="white", font=("Arial", 10))
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)
        self.perf_label = tk.Label(status_bar, text="", bg="gray",
                                   fg="white", font=("Arial", 10))
        self.perf_label.pack(side=tk.RIGHT, padx=10, pady=5)

    def update_status(self, message):
        self.status_label.config(text=message)
        self.root.update_idletasks()

    def update_performance_info(self, start_time):
        duration = (time.time() - start_time) * 1000
        self.perf_label.config(text=f"Render time: {duration:.1f}ms")

    # ================== MODUL 5: MENU, SHORTCUT, ERROR HANDLING ==================
    def create_menu_bar(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Load Data CSV", command=self.load_data,
                              accelerator="Ctrl+O")
        file_menu.add_command(label="Generate Sample",
                              command=self.generate_sample_data, accelerator="Ctrl+G")
        file_menu.add_separator()
        file_menu.add_command(label="Save Plot", command=self.save_plot,
                              accelerator="Ctrl+S")
        file_menu.add_command(label="Export Data", command=self.export_data_csv,
                              accelerator="Ctrl+E")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing,
                              accelerator="Ctrl+Q")

        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_checkbutton(label="Show Grid", variable=self.show_grid,
                                  command=self.update_grid)
        view_menu.add_checkbutton(label="Interactive Mode",
                                  variable=self.interactive_mode,
                                  command=self.toggle_interactive)
        view_menu.add_checkbutton(label="Multiple Subplot", variable=self.use_subplot,
                                  command=self.toggle_subplot)
        view_menu.add_separator()
        view_menu.add_command(label="Clear Annotations", command=self.clear_annotations)
        view_menu.add_command(label="Reset View", command=self.reset_view)

        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_checkbutton(label="Real-time Mode",
                                   variable=self.realtime_active,
                                   command=self.on_menu_realtime)
        tools_menu.add_separator()
        tools_menu.add_command(label="Statistics", command=self.show_statistics)
        tools_menu.add_command(label="Data Info", command=self.show_data_info)

        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Keyboard Shortcuts", command=self.show_shortcuts)
        help_menu.add_command(label="About", command=self.show_about)

    def setup_keyboard_shortcuts(self):
        shortcuts = {
            "o": self.load_data,
            "g": self.generate_sample_data,
            "s": self.save_plot,
            "e": self.export_data_csv,
            "q": self.on_closing,
        }
        for key, action in shortcuts.items():
            # huruf besar juga diikat agar tetap jalan saat Caps Lock aktif
            for k in (key, key.upper()):
                self.root.bind(f"<Control-{k}>", lambda e, f=action: f())
        self.root.bind("<F5>", lambda e: self.refresh_plot())
        self.root.bind("<Escape>", lambda e: self.clear_annotations())

    def on_menu_realtime(self):
        # Menu sudah membalik nilai realtime_active sebelum method ini dipanggil
        if self.realtime_active.get():
            self.realtime_active.set(False)
            self.toggle_realtime()
        else:
            self.stop_realtime()

    def reset_view(self):
        self.toolbar.home()

    def refresh_plot(self):
        self.redraw_current()

    def show_text_window(self, title, content):
        window = tk.Toplevel(self.root)
        window.title(title)
        window.geometry("600x400")

        frame = tk.Frame(window)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text = tk.Text(frame, wrap=tk.NONE, font=("Courier", 10))
        scroll_y = tk.Scrollbar(frame, command=text.yview)
        scroll_x = tk.Scrollbar(frame, orient=tk.HORIZONTAL, command=text.xview)
        text.config(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        text.insert(tk.END, content)
        text.config(state=tk.DISABLED)

    def show_statistics(self):
        if not self.validate_data_requirements():
            return

        data = self.current_data
        info = "STATISTIK DATA\n" + "=" * 50 + "\n\n"
        info += f"Jumlah baris: {len(data)}\n"
        info += f"Jumlah kolom: {len(data.columns)}\n\n"

        for col in data.select_dtypes(include=[np.number]).columns:
            values = data[col].dropna()
            info += f"KOLOM: {col}\n" + "-" * 30 + "\n"
            info += f"Count: {len(values)}\n"
            info += f"Mean: {values.mean():.4f}\n"
            info += f"Std: {values.std():.4f}\n"
            info += f"Min: {values.min():.4f}\n"
            info += f"25%: {values.quantile(0.25):.4f}\n"
            info += f"50%: {values.median():.4f}\n"
            info += f"75%: {values.quantile(0.75):.4f}\n"
            info += f"Max: {values.max():.4f}\n\n"

        self.show_text_window("Statistik Data", info)

    def show_data_info(self):
        if self.current_data is None:
            messagebox.showwarning("Peringatan", "Tidak ada data yang dimuat!")
            return

        data = self.current_data
        rows, cols = data.shape
        numeric_cols = len(data.select_dtypes(include=[np.number]).columns)
        text_cols = sum(pd.api.types.is_string_dtype(data[c]) for c in data.columns)

        info = (f"INFORMASI DATA:\n\n"
                f"Dimensi: {rows} baris × {cols} kolom\n"
                f"Kolom numerik: {numeric_cols}\n"
                f"Kolom teks: {text_cols}\n\n"
                f"KOLOM YANG TERSEDIA:\n{', '.join(map(str, data.columns))}\n\n"
                f"SAMPLE DATA (5 baris pertama):\n{data.head().to_string()}")
        self.show_text_window("Informasi Data", info)

    def show_shortcuts(self):
        messagebox.showinfo("Keyboard Shortcuts", """KEYBOARD SHORTCUTS:

Ctrl+O - Load Data CSV
Ctrl+G - Generate Sample Data
Ctrl+S - Save Plot
Ctrl+E - Export Data CSV
Ctrl+Q - Exit Application
F5 - Refresh Plot
Esc - Clear Annotations

MOUSE INTERACTION:
- Click pada plot (saat Interactive Mode aktif) untuk menambah annotation
- Gunakan toolbar untuk zoom, pan, dan navigasi plot""")

    def show_about(self):
        messagebox.showinfo("About Data Visualizer", """DATA VISUALIZER v1.0

Aplikasi visualisasi data interaktif yang dibuat dengan:
- Python 3.x
- Tkinter (GUI Framework)
- Matplotlib (Plotting Library)
- NumPy & Pandas (Data Processing)

Fitur Utama:
✓ Visualisasi fungsi matematika real-time
✓ Import dan visualisasi data CSV
✓ Multiple plot types (line, scatter, bar, histogram, box)
✓ Real-time data simulation
✓ Interactive annotations
✓ Export plot dalam berbagai format
✓ Multiple themes dan color schemes

Developed for educational purposes.""")

    def safe_execute(self, func, error_message="An error occurred"):
        """Wrapper untuk menjalankan fungsi dengan error handling."""
        try:
            return func()
        except Exception as e:
            messagebox.showerror("Error",
                                 f"{error_message}\n\nTechnical details:\n{e}")
            self.update_status(f"Error: {error_message}")
            return None

    def validate_data_requirements(self, min_numeric_cols=1):
        """Validasi apakah data memenuhi syarat minimum."""
        if self.current_data is None:
            messagebox.showwarning("Data Required",
                                   "Please load or generate data first!")
            return False

        numeric = self.current_data.select_dtypes(include=[np.number]).columns
        if len(numeric) < min_numeric_cols:
            messagebox.showwarning(
                "Insufficient Data",
                f"At least {min_numeric_cols} numeric column(s) required!")
            return False
        return True

    def on_closing(self):
        if messagebox.askokcancel("Exit", "Apakah Anda yakin ingin keluar?"):
            self.stop_realtime()
            self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = DataVisualizer(root)
    root.mainloop()
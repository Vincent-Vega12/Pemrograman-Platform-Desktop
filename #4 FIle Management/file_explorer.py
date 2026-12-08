import os
import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime


# Ekstensi yang ditangani sebagai gambar (bukan sebagai file teks).
IMAGE_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".bmp",
    ".webp",
    ".ico",
    ".tif",
    ".tiff",
}


class FileExplorer:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("File Explorer - File Management Demo")
        self.window.geometry("800x600")
        self.window.configure(bg="lightsteelblue")

        self.current_file = None
        self.current_directory = os.getcwd()
        self.preview_photo = None  # Reference ke gambar pratinjau aktif

        self.buat_interface()
        self.show_directory_contents(self.current_directory)

    def buat_interface(self):
        # Header
        header_frame = tk.Frame(self.window, bg="darkblue", height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        tk.Label(
            header_frame,
            text="FILE EXPLORER",
            font=("Arial", 16, "bold"),
            fg="white",
            bg="darkblue",
        ).pack(pady=15)

        # Path / navigation bar
        nav_frame = tk.Frame(self.window, bg="lightgray", height=40)
        nav_frame.pack(fill=tk.X)
        nav_frame.pack_propagate(False)

        tk.Label(
            nav_frame,
            text="Current Directory:",
            font=("Arial", 10, "bold"),
            bg="lightgray",
        ).pack(side=tk.LEFT, padx=10, pady=10)

        self.path_label = tk.Label(
            nav_frame,
            text=self.current_directory,
            font=("Arial", 10),
            bg="lightgray",
            fg="blue",
            anchor="w",
        )
        self.path_label.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=10)

        # Toolbar
        toolbar = tk.Frame(
            self.window, bg="lightgray", relief=tk.RAISED, bd=1
        )
        toolbar.pack(fill=tk.X, padx=2, pady=2)

        tk.Button(
            toolbar,
            text="📁 Open File",
            font=("Arial", 10),
            bg="lightblue",
            command=self.open_file,
            width=12,
        ).pack(side=tk.LEFT, padx=2, pady=2)

        tk.Button(
            toolbar,
            text="📂 Open Directory",
            font=("Arial", 10),
            bg="lightgreen",
            command=self.open_directory,
            width=15,
        ).pack(side=tk.LEFT, padx=2, pady=2)

        tk.Button(
            toolbar,
            text="📄 Create File",
            font=("Arial", 10),
            bg="lightyellow",
            command=self.create_file,
            width=12,
        ).pack(side=tk.LEFT, padx=2, pady=2)

        tk.Button(
            toolbar,
            text="🗑️ Delete",
            font=("Arial", 10),
            bg="lightcoral",
            command=self.delete_file,
            width=10,
        ).pack(side=tk.LEFT, padx=2, pady=2)

        tk.Button(
            toolbar,
            text="🔄 Refresh",
            font=("Arial", 10),
            bg="lightcyan",
            command=self.refresh_view,
            width=10,
        ).pack(side=tk.LEFT, padx=2, pady=2)

        # Main content
        content_frame = tk.Frame(self.window, bg="lightsteelblue")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Left panel: file information
        left_frame = tk.LabelFrame(
            content_frame,
            text="File Information",
            font=("Arial", 12, "bold"),
            bg="lightsteelblue",
        )
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        self.info_text = tk.Text(
            left_frame,
            font=("Courier", 10),
            bg="white",
            wrap=tk.WORD,
            height=15,
        )
        info_scrollbar = tk.Scrollbar(
            left_frame, orient=tk.VERTICAL, command=self.info_text.yview
        )
        self.info_text.configure(yscrollcommand=info_scrollbar.set)
        self.info_text.pack(
            side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5
        )
        info_scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Right panel: preview
        right_frame = tk.LabelFrame(
            content_frame,
            text="File Preview",
            font=("Arial", 12, "bold"),
            bg="lightsteelblue",
        )
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

        self.preview_text = tk.Text(
            right_frame,
            font=("Courier", 9),
            bg="lightyellow",
            wrap=tk.WORD,
            height=15,
            state=tk.DISABLED,
        )
        preview_scrollbar = tk.Scrollbar(
            right_frame,
            orient=tk.VERTICAL,
            command=self.preview_text.yview,
        )
        self.preview_text.configure(yscrollcommand=preview_scrollbar.set)
        self.preview_text.pack(
            side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5
        )
        preview_scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    def set_preview(self, content):
        """Mengganti isi panel preview yang bersifat read-only."""
        self.preview_text.config(state=tk.NORMAL)
        self.preview_text.delete("1.0", tk.END)
        self.preview_text.insert("1.0", content)
        self.preview_text.config(state=tk.DISABLED)

    def set_info(self, content):
        """Mengganti isi panel informasi."""
        self.info_text.delete("1.0", tk.END)
        self.info_text.insert("1.0", content)

    def open_file(self):
        """Memilih file, lalu menampilkan informasi dan pratinjaunya."""
        file_types = [
            ("Text files", "*.txt"),
            ("Python files", "*.py"),
            ("JSON files", "*.json"),
            ("CSV files", "*.csv"),
            ("JPEG images", "*.jpg;*.jpeg"),
            ("PNG images", "*.png"),
            ("All files", "*.*"),
        ]

        filename = filedialog.askopenfilename(
            title="Select a file to open",
            filetypes=file_types,
            initialdir=self.current_directory,
        )
        if not filename:
            return

        try:
            self.current_file = os.path.abspath(filename)
            self.current_directory = os.path.dirname(self.current_file)
            self.update_directory_info()
            self.show_file_info(self.current_file)
            self.preview_file(self.current_file)
            messagebox.showinfo(
                "Success", f"File opened: {os.path.basename(self.current_file)}"
            )
        except OSError as error:
            messagebox.showerror("Error", f"Cannot open file: {error}")

    def show_file_info(self, filepath):
        """Menampilkan informasi detail file."""
        try:
            stat_info = os.stat(filepath)
            file_size = stat_info.st_size
            modified_time = datetime.fromtimestamp(stat_info.st_mtime)
            created_time = datetime.fromtimestamp(stat_info.st_ctime)
            image_size = self.get_image_dimensions(filepath)
            image_line = (
                f"Image Size: {image_size[0]} x {image_size[1]} pixels"
                if image_size
                else ""
            )

            info = f"""FILE INFORMATION
{'=' * 50}

File Name: {os.path.basename(filepath)}
Full Path: {filepath}
Directory: {os.path.dirname(filepath)}

File Size: {self.format_file_size(file_size)}
Extension: {os.path.splitext(filepath)[1] or 'No extension'}
{image_line}
Created/Metadata Time: {created_time.strftime('%Y-%m-%d %H:%M:%S')}
Modified: {modified_time.strftime('%Y-%m-%d %H:%M:%S')}

Permissions:
- Readable: {'Yes' if os.access(filepath, os.R_OK) else 'No'}
- Writable: {'Yes' if os.access(filepath, os.W_OK) else 'No'}
- Executable: {'Yes' if os.access(filepath, os.X_OK) else 'No'}

File Type: {self.get_file_type(filepath)}
"""
            self.set_info(info)
        except OSError as error:
            self.set_info(f"Error getting file information:\n{error}")

    @staticmethod
    def get_image_dimensions(filepath):
        """Mengembalikan dimensi gambar (lebar, tinggi) dalam piksel."""
        if os.path.splitext(filepath)[1].lower() not in IMAGE_EXTENSIONS:
            return None

        try:
            from PIL import Image

            with Image.open(filepath) as image:
                return image.size
        except Exception:
            return None

    @staticmethod
    def format_file_size(size_bytes):
        """Mengubah ukuran byte menjadi format yang mudah dibaca."""
        if size_bytes < 1024:
            return f"{size_bytes} bytes"
        if size_bytes < 1024 ** 2:
            return f"{size_bytes / 1024:.1f} KB"
        if size_bytes < 1024 ** 3:
            return f"{size_bytes / (1024 ** 2):.1f} MB"
        return f"{size_bytes / (1024 ** 3):.1f} GB"

    @staticmethod
    def get_file_type(filepath):
        """Menentukan jenis file berdasarkan ekstensi."""
        file_types = {
            ".txt": "Text Document",
            ".py": "Python Script",
            ".json": "JSON Data",
            ".csv": "CSV Data",
            ".html": "HTML Document",
            ".css": "CSS Stylesheet",
            ".js": "JavaScript",
            ".jpg": "JPEG Image",
            ".jpeg": "JPEG Image",
            ".png": "PNG Image",
            ".pdf": "PDF Document",
            ".docx": "Word Document",
            ".xlsx": "Excel Spreadsheet",
        }
        extension = os.path.splitext(filepath)[1].lower()
        return file_types.get(extension, "Unknown File Type")

    def update_directory_info(self):
        """Memperbarui path direktori di navigation bar."""
        self.path_label.config(text=self.current_directory)

    def preview_file(self, filepath):
        """Menampilkan pratinjau file teks, gambar, atau beberapa byte file biner."""
        try:
            file_size = os.path.getsize(filepath)

            # File gambar dirender lebih dulu, sebelum dibaca sebagai teks
            # (membaca PNG sebagai teks hanya menghasilkan dump hex).
            # preview_gambar sudah menangani fallback hex + catatan bila gagal.
            if os.path.splitext(filepath)[1].lower() in IMAGE_EXTENSIONS:
                self.preview_gambar(filepath)
                return

            if file_size > 1024 * 1024:
                preview_content = (
                    f"File too large for preview "
                    f"({self.format_file_size(file_size)}).\n"
                    "Please use an appropriate application to view this file."
                )
            else:
                try:
                    with open(filepath, "r", encoding="utf-8") as file:
                        content = file.read(5001)
                    if len(content) > 5000:
                        preview_content = (
                            content[:5000] + "\n\n... (Content truncated for preview)"
                        )
                    else:
                        preview_content = content
                except UnicodeDecodeError:
                    self.preview_hex(filepath)
                    return

            self.set_preview(preview_content)
        except OSError as error:
            self.set_preview(f"Error previewing file:\n{error}")

    def preview_hex(self, filepath, note=None):
        """Menampilkan 500 byte pertama file biner dalam format heksadesimal."""
        try:
            with open(filepath, "rb") as file:
                binary_content = file.read(500)
        except OSError as error:
            self.set_preview(f"Error reading file:\n{error}")
            return

        lines = []
        if note:
            lines.append(note)
            lines.append("")

        lines.append(
            f"Binary file detected. Showing first {len(binary_content)} bytes as hex:"
        )
        lines.append("")
        for start in range(0, len(binary_content), 16):
            chunk = binary_content[start:start + 16]
            hex_part = " ".join(f"{byte:02x}" for byte in chunk)
            ascii_part = "".join(
                chr(byte) if 32 <= byte < 127 else "." for byte in chunk
            )
            lines.append(f"{start:08x}  {hex_part:<47}  |{ascii_part}|")

        self.set_preview("\n".join(lines))

    def preview_gambar(self, filepath):
        """Menampilkan pratinjau gambar. Mengembalikan True bila berhasil."""
        try:
            from PIL import Image, ImageOps, ImageTk
        except ImportError:
            self.preview_hex(
                filepath,
                "Pillow (PIL) belum terinstall, gambar tidak bisa ditampilkan.",
            )
            return False

        try:
            image = Image.open(filepath)
            image = ImageOps.exif_transpose(image)

            # Mode di luar daftar aman dikonversi agar PhotoImage bisa dipakai.
            if image.mode not in ("1", "L", "RGB", "RGBA"):
                image = image.convert("RGBA")

            image.thumbnail((400, 400))

            photo = ImageTk.PhotoImage(image)
            self.preview_photo = photo  # Simpan reference agar tidak di-GC

            self.preview_text.config(state=tk.NORMAL)
            self.preview_text.delete("1.0", tk.END)
            self.preview_text.image_create(tk.END, image=photo)
            self.preview_text.see("1.0")
            self.preview_text.config(state=tk.DISABLED)
            return True
        except Exception as error:
            self.preview_hex(
                filepath,
                f"Gambar tidak bisa ditampilkan ({error}).",
            )
            return False

    def open_directory(self):
        """Memilih direktori dan menampilkan isi foldernya."""
        directory = filedialog.askdirectory(
            title="Select a directory",
            initialdir=self.current_directory,
        )
        if not directory:
            return

        self.current_directory = os.path.abspath(directory)
        self.current_file = None
        self.update_directory_info()
        self.show_directory_contents(self.current_directory)
        self.set_preview("Select a file using Open File to preview its contents.")
        messagebox.showinfo("Success", f"Directory opened:\n{directory}")

    def show_directory_contents(self, directory):
        """Menampilkan daftar folder dan file pada direktori."""
        try:
            items = os.listdir(directory)
            folders = []
            files = []

            for item in items:
                item_path = os.path.join(directory, item)
                if os.path.isdir(item_path):
                    folders.append(item)
                else:
                    files.append(item)

            folders.sort(key=str.lower)
            files.sort(key=str.lower)

            lines = [
                "DIRECTORY CONTENTS",
                "=" * 50,
                "",
                f"Directory: {directory}",
                f"Total Items: {len(items)} "
                f"({len(folders)} folders, {len(files)} files)",
                "",
                f"FOLDERS ({len(folders)}):",
                "-" * 30,
            ]

            for folder in folders:
                folder_path = os.path.join(directory, folder)
                try:
                    folder_size = self.get_directory_size(folder_path)
                    lines.append(
                        f"📁 {folder} ({self.format_file_size(folder_size)})"
                    )
                except OSError:
                    lines.append(f"📁 {folder} (Size unknown)")

            lines.extend(["", f"FILES ({len(files)}):", "-" * 30])
            for filename in files:
                file_path = os.path.join(directory, filename)
                try:
                    file_size = os.path.getsize(file_path)
                    extension = os.path.splitext(filename)[1]
                    lines.append(
                        f"📄 {filename} ({self.format_file_size(file_size)}) "
                        f"{extension}"
                    )
                except OSError:
                    lines.append(f"📄 {filename} (Size unknown)")

            self.set_info("\n".join(lines))
        except OSError as error:
            self.set_info(f"Error reading directory:\n{error}")

    def get_directory_size(self, directory):
        """Menghitung ukuran total file di dalam direktori dan subdirektorinya."""
        total_size = 0
        for dirpath, _dirnames, filenames in os.walk(directory):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                try:
                    total_size += os.path.getsize(filepath)
                except OSError:
                    # Lewati file yang tidak dapat diakses.
                    continue
        return total_size

    def create_file(self):
        """Membuat file kosong di lokasi yang dipilih."""
        filename = filedialog.asksaveasfilename(
            title="Create new file",
            defaultextension=".txt",
            filetypes=[
                ("Text files", "*.txt"),
                ("Python files", "*.py"),
                ("JSON files", "*.json"),
                ("All files", "*.*"),
            ],
            initialdir=self.current_directory,
        )
        if not filename:
            return

        if os.path.exists(filename):
            overwrite = messagebox.askyesno(
                "Confirm Overwrite",
                f"File '{os.path.basename(filename)}' already exists.\n"
                "Do you want to replace its contents with an empty file?",
            )
            if not overwrite:
                return

        try:
            with open(filename, "w", encoding="utf-8"):
                pass

            self.current_file = os.path.abspath(filename)
            self.current_directory = os.path.dirname(self.current_file)
            self.update_directory_info()
            self.show_file_info(self.current_file)
            self.preview_file(self.current_file)
            messagebox.showinfo(
                "Success", f"File created: {os.path.basename(self.current_file)}"
            )
        except OSError as error:
            messagebox.showerror("Error", f"Cannot create file:\n{error}")

    def delete_file(self):
        """Menghapus file yang terakhir dipilih melalui Open File atau Create File."""
        if not self.current_file:
            messagebox.showwarning(
                "Warning",
                "No file selected. Use Open File to select a file first.",
            )
            return

        if not os.path.isfile(self.current_file):
            messagebox.showwarning(
                "Warning", "The selected file no longer exists or is not a file."
            )
            self.current_file = None
            self.refresh_view()
            return

        filename = os.path.basename(self.current_file)
        confirmed = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{filename}'?\n\n"
            "This action cannot be undone.",
        )
        if not confirmed:
            return

        try:
            os.remove(self.current_file)
            deleted_name = filename
            self.current_file = None
            self.show_directory_contents(self.current_directory)
            self.set_preview("No file selected.")
            messagebox.showinfo(
                "Success", f"File '{deleted_name}' has been deleted."
            )
        except OSError as error:
            messagebox.showerror("Error", f"Cannot delete file:\n{error}")

    def refresh_view(self):
        """Memuat ulang informasi file atau isi direktori."""
        if self.current_file and os.path.isfile(self.current_file):
            self.show_file_info(self.current_file)
            self.preview_file(self.current_file)
        else:
            self.current_file = None
            if not os.path.isdir(self.current_directory):
                self.current_directory = os.path.expanduser("~")
            self.update_directory_info()
            self.show_directory_contents(self.current_directory)
            self.set_preview("Select a file using Open File to preview its contents.")

    def jalankan(self):
        """Menjalankan event loop Tkinter."""
        self.window.mainloop()


if __name__ == "__main__":
    app = FileExplorer()
    app.jalankan()

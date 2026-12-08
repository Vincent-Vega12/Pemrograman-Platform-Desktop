import tkinter as tk
from tkinter import messagebox, ttk
import re
from datetime import datetime


class RegistrasiApp:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Form Registrasi - Validasi Demo")
        self.window.geometry("700x850")
        self.window.minsize(650, 750)
        self.window.configure(bg="lightgray")

        # Variabel kontrol
        self.nama_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.confirm_password_var = tk.StringVar()
        # StringVar agar input umur yang tidak valid dapat ditangani tanpa error
        self.age_var = tk.StringVar(value="18")
        self.gender_var = tk.StringVar(value="Pria")
        self.agree_var = tk.BooleanVar(value=False)

        # Status validasi setiap field
        self.validation_status = {
            "nama": False,
            "email": False,
            "phone": False,
            "password": False,
            "confirm_password": False,
            "age": True,
            "agree": False,
        }

        self.buat_interface()
        self.setup_validation()
        self.validate_age()
        self.update_submit_button()

    def buat_interface(self):
        title_label = tk.Label(
            self.window,
            text="FORM REGISTRASI PENGGUNA",
            font=("Arial", 18, "bold"),
            bg="lightgray",
            fg="darkblue",
        )
        title_label.pack(pady=16)

        # Canvas + scrollbar agar seluruh form tetap bisa diakses pada layar kecil
        container = tk.Frame(self.window, bg="lightgray")
        container.pack(fill=tk.BOTH, expand=True, padx=18, pady=(0, 12))

        self.canvas = tk.Canvas(container, bg="lightgray", highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.main_frame = tk.Frame(self.canvas, bg="lightgray")

        self.main_frame.bind(
            "<Configure>",
            lambda event: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            ),
        )
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.main_frame, anchor="nw"
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfigure(
                self.canvas_window, width=event.width
            ),
        )

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Nama, email, nomor telepon, password, dan konfirmasi password
        self.buat_input_field(
            self.main_frame, "Nama Lengkap:", self.nama_var,
            "nama", "Minimal 3 karakter, hanya huruf dan spasi"
        )
        self.buat_input_field(
            self.main_frame, "Email:", self.email_var,
            "email", "Format: user@domain.com"
        )
        self.buat_input_field(
            self.main_frame, "Nomor Telepon:", self.phone_var,
            "phone", "Format: 08xxxxxxxxxx (10-13 digit)"
        )
        self.buat_input_field(
            self.main_frame, "Password:", self.password_var,
            "password", "Minimal 8 karakter, kombinasi huruf dan angka",
            show="*"
        )
        self.buat_input_field(
            self.main_frame, "Konfirmasi Password:", self.confirm_password_var,
            "confirm_password", "Harus sama dengan password", show="*"
        )

        # Umur
        age_frame = tk.Frame(self.main_frame, bg="lightgray")
        age_frame.pack(fill=tk.X, pady=(10, 3))

        tk.Label(
            age_frame, text="Umur:", font=("Arial", 11, "bold"),
            bg="lightgray", width=22, anchor="w"
        ).pack(side=tk.LEFT)

        self.age_spinbox = tk.Spinbox(
            age_frame, from_=13, to=100, textvariable=self.age_var,
            font=("Arial", 11), width=10
        )
        self.age_spinbox.pack(side=tk.LEFT, padx=5)

        self.age_indicator = tk.Label(
            age_frame, text="●", font=("Arial", 16),
            fg="green", bg="lightgray"
        )
        self.age_indicator.pack(side=tk.LEFT, padx=5)

        self.age_hint = tk.Label(
            self.main_frame, text="Umur harus 13–100 tahun",
            font=("Arial", 9), fg="gray", bg="lightgray", anchor="w"
        )
        self.age_hint.pack(fill=tk.X, padx=28)

        # Jenis kelamin
        gender_frame = tk.Frame(self.main_frame, bg="lightgray")
        gender_frame.pack(fill=tk.X, pady=10)

        tk.Label(
            gender_frame, text="Jenis Kelamin:",
            font=("Arial", 11, "bold"), bg="lightgray",
            width=22, anchor="w"
        ).pack(side=tk.LEFT)

        self.gender_pria = tk.Radiobutton(
            gender_frame, text="Pria", variable=self.gender_var,
            value="Pria", bg="lightgray", font=("Arial", 10)
        )
        self.gender_pria.pack(side=tk.LEFT, padx=5)

        self.gender_wanita = tk.Radiobutton(
            gender_frame, text="Wanita", variable=self.gender_var,
            value="Wanita", bg="lightgray", font=("Arial", 10)
        )
        self.gender_wanita.pack(side=tk.LEFT, padx=5)

        # Persetujuan
        self.agree_checkbox = tk.Checkbutton(
            self.main_frame,
            text="Saya menyetujui syarat dan ketentuan yang berlaku",
            variable=self.agree_var,
            font=("Arial", 10),
            bg="lightgray",
            command=self.validate_agreement,
            anchor="w",
        )
        self.agree_checkbox.pack(anchor="w", pady=12)

        # Progress bar
        progress_frame = tk.Frame(self.main_frame, bg="lightgray")
        progress_frame.pack(fill=tk.X, pady=8)

        tk.Label(
            progress_frame, text="Kelengkapan Form:",
            font=("Arial", 11, "bold"), bg="lightgray"
        ).pack(anchor="w")

        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(
            progress_frame, variable=self.progress_var,
            maximum=100, length=400
        )
        self.progress_bar.pack(fill=tk.X, pady=5)

        self.progress_label = tk.Label(
            progress_frame, text="0% Complete (0/7 fields)",
            font=("Arial", 10), bg="lightgray"
        )
        self.progress_label.pack(anchor="w")

        # Tombol submit
        self.submit_btn = tk.Button(
            self.main_frame,
            text="DAFTAR SEKARANG",
            font=("Arial", 14, "bold"),
            bg="gray",
            fg="white",
            width=20,
            height=2,
            state=tk.DISABLED,
            command=self.submit_form,
        )
        self.submit_btn.pack(pady=16)

    def buat_input_field(
        self, parent, label_text, variable, field_name, hint_text, show=None
    ):
        """Membuat satu field input beserta indikator dan petunjuk validasi."""
        field_frame = tk.Frame(parent, bg="lightgray")
        field_frame.pack(fill=tk.X, pady=(5, 0))

        tk.Label(
            field_frame, text=label_text, font=("Arial", 11, "bold"),
            bg="lightgray", width=22, anchor="w"
        ).pack(side=tk.LEFT)

        entry_frame = tk.Frame(field_frame, bg="lightgray")
        entry_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        entry = tk.Entry(
            entry_frame, textvariable=variable,
            font=("Arial", 11), width=28, show=show
        )
        entry.pack(side=tk.LEFT, padx=5)

        indicator = tk.Label(
            entry_frame, text="●", font=("Arial", 16),
            fg="red", bg="lightgray"
        )
        indicator.pack(side=tk.LEFT, padx=5)

        hint_label = tk.Label(
            parent, text=hint_text, font=("Arial", 9),
            fg="gray", bg="lightgray", anchor="w"
        )
        hint_label.pack(fill=tk.X, padx=28)

        setattr(self, f"{field_name}_indicator", indicator)
        setattr(self, f"{field_name}_entry", entry)
        setattr(self, f"{field_name}_hint", hint_label)

    def setup_validation(self):
        """Mengaktifkan validasi real-time saat isi field berubah."""
        self.nama_var.trace_add("write", lambda *_: self.validate_nama())
        self.email_var.trace_add("write", lambda *_: self.validate_email())
        self.phone_var.trace_add("write", lambda *_: self.validate_phone())
        self.password_var.trace_add("write", lambda *_: self.validate_password())
        self.confirm_password_var.trace_add(
            "write", lambda *_: self.validate_confirm_password()
        )
        self.age_var.trace_add("write", lambda *_: self.validate_age())

    def validate_nama(self):
        nama = self.nama_var.get().strip()
        if len(nama) < 3:
            self.set_validation_status("nama", False, "Nama minimal 3 karakter")
            return False
        if not re.fullmatch(r"[a-zA-Z\s]+", nama):
            self.set_validation_status(
                "nama", False, "Hanya huruf dan spasi diperbolehkan"
            )
            return False
        self.set_validation_status("nama", True, "Nama valid")
        return True

    def validate_email(self):
        email = self.email_var.get().strip()
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not email:
            self.set_validation_status("email", False, "Email tidak boleh kosong")
            return False
        if not re.fullmatch(pattern, email):
            self.set_validation_status("email", False, "Format email tidak valid")
            return False
        self.set_validation_status("email", True, "Email valid")
        return True

    def validate_phone(self):
        phone = self.phone_var.get().strip()
        if not phone:
            self.set_validation_status(
                "phone", False, "Nomor telepon tidak boleh kosong"
            )
            return False
        if not re.fullmatch(r"08\d{8,11}", phone):
            self.set_validation_status(
                "phone", False, "Gunakan 10-13 digit, diawali 08"
            )
            return False
        self.set_validation_status("phone", True, "Nomor telepon valid")
        return True

    def validate_password(self):
        password = self.password_var.get()
        if len(password) < 8:
            self.set_validation_status(
                "password", False, "Password minimal 8 karakter"
            )
            return False
        if not re.search(r"[a-zA-Z]", password) or not re.search(r"\d", password):
            self.set_validation_status(
                "password", False, "Harus kombinasi huruf dan angka"
            )
            return False
        self.set_validation_status("password", True, "Password valid")
        if self.confirm_password_var.get():
            self.validate_confirm_password()
        return True

    def validate_confirm_password(self):
        password = self.password_var.get()
        confirm = self.confirm_password_var.get()
        if not confirm:
            self.set_validation_status(
                "confirm_password", False, "Konfirmasi password wajib diisi"
            )
            return False
        if password != confirm:
            self.set_validation_status(
                "confirm_password", False, "Password tidak sama"
            )
            return False
        self.set_validation_status("confirm_password", True, "Password cocok")
        return True

    def validate_age(self):
        age_text = self.age_var.get().strip()
        if not age_text.isdigit():
            self.set_validation_status("age", False, "Umur harus berupa angka")
            return False
        age = int(age_text)
        if age < 13:
            self.set_validation_status("age", False, "Umur minimal 13 tahun")
            return False
        if age > 100:
            self.set_validation_status("age", False, "Umur maksimal 100 tahun")
            return False
        self.set_validation_status("age", True, "Umur valid")
        return True

    def validate_agreement(self):
        is_valid = self.agree_var.get()
        self.validation_status["agree"] = is_valid
        self.update_submit_button()

    def set_validation_status(self, field_name, is_valid, message):
        """Memperbarui status, indikator, petunjuk, dan progress."""
        self.validation_status[field_name] = is_valid
        indicator = getattr(self, f"{field_name}_indicator")
        hint_label = getattr(self, f"{field_name}_hint")

        if is_valid:
            indicator.config(fg="green")
            hint_label.config(fg="green", text=f"✓ {message}")
        else:
            indicator.config(fg="red")
            hint_label.config(fg="red", text=f"✗ {message}")

        self.update_submit_button()

    def update_submit_button(self):
        valid_count = sum(self.validation_status.values())
        total_fields = len(self.validation_status)
        percentage = valid_count / total_fields * 100

        if hasattr(self, "progress_var"):
            self.progress_var.set(percentage)
            self.progress_label.config(
                text=f"{percentage:.0f}% Complete ({valid_count}/{total_fields} fields)"
            )

        if hasattr(self, "submit_btn"):
            if valid_count == total_fields:
                self.submit_btn.config(state=tk.NORMAL, bg="green")
            else:
                self.submit_btn.config(state=tk.DISABLED, bg="gray")

    def submit_form(self):
        """Memvalidasi ulang data sebelum menyimulasikan registrasi."""
        try:
            if not self.final_validation():
                return

            self.show_loading()
            user_data = {
                "nama": self.nama_var.get().strip(),
                "email": self.email_var.get().strip(),
                "phone": self.phone_var.get().strip(),
                "age": int(self.age_var.get()),
                "gender": self.gender_var.get(),
                "registration_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            self.window.after(1500, lambda: self.complete_registration(user_data))
        except Exception as error:
            self.hide_loading()
            messagebox.showerror("Error", f"Terjadi kesalahan: {error}")

    def final_validation(self):
        checks = [
            self.validate_nama(),
            self.validate_email(),
            self.validate_phone(),
            self.validate_password(),
            self.validate_confirm_password(),
            self.validate_age(),
            self.agree_var.get(),
        ]
        if not all(checks):
            messagebox.showerror(
                "Validasi Gagal",
                "Periksa kembali semua input dan centang persetujuan sebelum mendaftar.",
            )
            return False
        return True

    def show_loading(self):
        self.submit_btn.config(text="MEMPROSES...", state=tk.DISABLED, bg="orange")
        for widget in (
            self.nama_entry, self.email_entry, self.phone_entry,
            self.password_entry, self.confirm_password_entry, self.age_spinbox,
        ):
            widget.config(state=tk.DISABLED)
        self.agree_checkbox.config(state=tk.DISABLED)
        self.gender_pria.config(state=tk.DISABLED)
        self.gender_wanita.config(state=tk.DISABLED)

    def hide_loading(self):
        for widget in (
            self.nama_entry, self.email_entry, self.phone_entry,
            self.password_entry, self.confirm_password_entry, self.age_spinbox,
        ):
            widget.config(state=tk.NORMAL)
        self.agree_checkbox.config(state=tk.NORMAL)
        self.gender_pria.config(state=tk.NORMAL)
        self.gender_wanita.config(state=tk.NORMAL)
        self.submit_btn.config(text="DAFTAR SEKARANG", bg="green", state=tk.NORMAL)

    def complete_registration(self, user_data):
        self.hide_loading()
        success_message = (
            "REGISTRASI BERHASIL!\n\n"
            f"Nama: {user_data['nama']}\n"
            f"Email: {user_data['email']}\n"
            f"Telepon: {user_data['phone']}\n"
            f"Umur: {user_data['age']} tahun\n"
            f"Jenis Kelamin: {user_data['gender']}\n"
            f"Tanggal Daftar: {user_data['registration_date']}\n\n"
            "Selamat datang di aplikasi kami!"
        )
        messagebox.showinfo("Registrasi Berhasil", success_message)

        if messagebox.askyesno("Reset Form", "Ingin mendaftarkan pengguna lain?"):
            self.reset_form()
        else:
            self.window.destroy()

    def reset_form(self):
        self.nama_var.set("")
        self.email_var.set("")
        self.phone_var.set("")
        self.password_var.set("")
        self.confirm_password_var.set("")
        self.age_var.set("18")
        self.gender_var.set("Pria")
        self.agree_var.set(False)

        # Reset status dan tampilan indikator
        for field in ("nama", "email", "phone", "password", "confirm_password"):
            self.validation_status[field] = False
            getattr(self, f"{field}_indicator").config(fg="red")
            getattr(self, f"{field}_hint").config(
                fg="gray",
                text={
                    "nama": "Minimal 3 karakter, hanya huruf dan spasi",
                    "email": "Format: user@domain.com",
                    "phone": "Format: 08xxxxxxxxxx (10-13 digit)",
                    "password": "Minimal 8 karakter, kombinasi huruf dan angka",
                    "confirm_password": "Harus sama dengan password",
                }[field],
            )

        self.validation_status["age"] = True
        self.age_indicator.config(fg="green")
        self.age_hint.config(fg="gray", text="Umur harus 13–100 tahun")
        self.validation_status["agree"] = False
        self.canvas.yview_moveto(0)
        self.update_submit_button()

    def jalankan(self):
        self.window.mainloop()


if __name__ == "__main__":
    app = RegistrasiApp()
    app.jalankan()

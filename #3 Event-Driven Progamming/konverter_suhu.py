
import tkinter as tk


class konvertersuhu:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Konverter Suhu - State Management Demo")
        self.window.geometry("500x560")
        self.window.configure(bg="lightblue")

        # Variabel kontrol
        self.celsius_var = tk.StringVar(value="0")
        self.fahrenheit_var = tk.StringVar(value="32")
        self.kelvin_var = tk.StringVar(value="273.15")
        self.rankine_var = tk.StringVar(value="491.67")

        # Mencegah pemanggilan trace berulang
        self.updating = False

        self.buat_interface()
        self.setup_traces()
        self.update_info()

    def buat_interface(self):
        # Judul aplikasi
        tk.Label(
            self.window,
            text="KONVERTER SUHU UNIVERSAL",
            font=("Arial", 16, "bold"),
            bg="lightblue"
        ).pack(pady=15)

        # Frame utama
        main_frame = tk.Frame(self.window, bg="lightblue")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20)

        # Data skala suhu
        suhu = [
            ("Celsius (°C):", self.celsius_var),
            ("Fahrenheit (°F):", self.fahrenheit_var),
            ("Kelvin (K):", self.kelvin_var),
            ("Rankine (°R):", self.rankine_var)
        ]

        # Membuat input setiap skala suhu
        self.entries = []

        for label_text, variable in suhu:
            frame = tk.Frame(
                main_frame,
                bg="white",
                relief=tk.RAISED,
                bd=2
            )
            frame.pack(fill=tk.X, pady=5)

            tk.Label(
                frame,
                text=label_text,
                font=("Arial", 12, "bold"),
                bg="white",
                width=15,
                anchor="w"
            ).pack(side=tk.LEFT, padx=10, pady=10)

            entry = tk.Entry(
                frame,
                textvariable=variable,
                font=("Arial", 12),
                width=20,
                justify="center"
            )
            entry.pack(side=tk.RIGHT, padx=10, pady=10)
            self.entries.append(entry)

        # Tombol reset
        tk.Button(
            main_frame,
            text="Reset Semua",
            font=("Arial", 12, "bold"),
            bg="red",
            fg="white",
            command=self.reset_all
        ).pack(pady=12)

        # Informasi tambahan
        info_frame = tk.Frame(
            main_frame,
            bg="lightyellow",
            relief=tk.GROOVE,
            bd=2
        )
        info_frame.pack(fill=tk.X, pady=5)

        tk.Label(
            info_frame,
            text="INFORMASI SUHU",
            font=("Arial", 12, "bold"),
            bg="lightyellow"
        ).pack(pady=5)

        self.info_label = tk.Label(
            info_frame,
            text="Masukkan nilai suhu",
            font=("Arial", 10),
            bg="lightyellow",
            justify=tk.LEFT,
            wraplength=400
        )
        self.info_label.pack(pady=5)

    def setup_traces(self):
        """Memantau perubahan setiap variabel."""
        self.celsius_var.trace_add(
            "write", self.from_celsius
        )
        self.fahrenheit_var.trace_add(
            "write", self.from_fahrenheit
        )
        self.kelvin_var.trace_add(
            "write", self.from_kelvin
        )
        self.rankine_var.trace_add(
            "write", self.from_rankine
        )

    def konversi(self, sumber, nilai):
        """Mengonversi suhu dari skala yang dipilih."""
        if self.updating:
            return

        try:
            nilai = float(nilai)
        except (ValueError, TypeError):
            self.info_label.config(
                text="Masukkan angka yang valid."
            )
            return

        # Konversi ke Celsius sebagai nilai dasar
        if sumber == "Celsius":
            celsius = nilai
        elif sumber == "Fahrenheit":
            celsius = (nilai - 32) * 5 / 9
        elif sumber == "Kelvin":
            celsius = nilai - 273.15
        else:  # Rankine
            celsius = nilai * 5 / 9 - 273.15

        # Suhu di bawah nol absolut tidak valid
        if celsius < -273.15:
            self.info_label.config(
                text="Suhu tidak boleh di bawah nol absolut."
            )
            return

        # Menghitung semua skala dari Celsius
        hasil = {
            "Celsius": celsius,
            "Fahrenheit": celsius * 9 / 5 + 32,
            "Kelvin": celsius + 273.15,
            "Rankine": (celsius + 273.15) * 9 / 5
        }

        self.updating = True

        try:
            variabel = {
                "Celsius": self.celsius_var,
                "Fahrenheit": self.fahrenheit_var,
                "Kelvin": self.kelvin_var,
                "Rankine": self.rankine_var
            }

            for skala, angka in hasil.items():
                if skala != sumber:
                    variabel[skala].set(f"{angka:.2f}")

        finally:
            self.updating = False

        self.update_info(celsius)

    def from_celsius(self, *args):
        self.konversi("Celsius", self.celsius_var.get())

    def from_fahrenheit(self, *args):
        self.konversi("Fahrenheit", self.fahrenheit_var.get())

    def from_kelvin(self, *args):
        self.konversi("Kelvin", self.kelvin_var.get())

    def from_rankine(self, *args):
        self.konversi("Rankine", self.rankine_var.get())

    def reset_all(self):
        """Mengembalikan semua skala ke suhu 0°C."""
        self.updating = True

        try:
            self.celsius_var.set("0")
            self.fahrenheit_var.set("32")
            self.kelvin_var.set("273.15")
            self.rankine_var.set("491.67")
        finally:
            self.updating = False

        self.update_info(0)

    def update_info(self, celsius=None):
        """Menampilkan keterangan berdasarkan suhu."""
        if celsius is None:
            try:
                celsius = float(self.celsius_var.get())
            except (ValueError, TypeError):
                self.info_label.config(
                    text="Masukkan nilai suhu yang valid."
                )
                return

        if celsius < -273.15:
            keterangan = "Suhu di bawah nol absolut."
        elif abs(celsius + 273.15) < 0.005:
            keterangan = "Suhu nol absolut."
        elif abs(celsius) < 0.005:
            keterangan = "Titik beku air pada tekanan normal."
        elif abs(celsius - 100) < 0.005:
            keterangan = "Titik didih air pada tekanan normal."
        elif celsius < 0:
            keterangan = "Di bawah titik beku air."
        elif celsius > 100:
            keterangan = "Di atas titik didih air."
        else:
            keterangan = "Di antara titik beku dan titik didih air."

        self.info_label.config(
            text=f"Suhu saat ini: {celsius:.2f}°C\n{keterangan}"
        )

    def jalankan(self):
        """Menjalankan aplikasi."""
        self.window.mainloop()


if __name__ == "__main__":
    app = konvertersuhu()
    app.jalankan()

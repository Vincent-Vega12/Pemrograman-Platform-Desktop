# Mengimport library tkinter
import tkinter as tk

from tkinter import messagebox


def submit_data():
    if var_setuju.get() == 0:
        messagebox.showwarning(
            "Peringatan",
            "Anda harus menyetujui pengumpulan data!"
        )
        return

    nama = entry_nama.get()
    nim = entry_nim.get()
    jurusan = entry_jurusan.get()
    alamat = text_alamat.get("1.0", tk.END).strip()
    jenis_kelamin = var_jk.get()

    if not nama or not nim or not jurusan or not alamat:
        messagebox.showwarning(
            "Input Kosong",
            "Semua field harus diisi!"
        )
        return

    hasil = (
        f"Nama: {nama}\n"
        f"NIM: {nim}\n"
        f"Jurusan: {jurusan}\n"
        f"Alamat: {alamat}\n"
        f"Jenis Kelamin: {jenis_kelamin}"
    )

    # Tampilkan hasil di label
    label_hasil.config(text=f"BIODATA TERSIMPAN:\n\n{hasil}")

    messagebox.showinfo("Data Tersimpan", hasil)


def validate_form(*args):
    nama_valid = var_nama.get().strip() != ""
    nim_valid = var_nim.get().strip() != ""
    jurusan_valid = var_jurusan.get().strip() != ""
    setuju_valid = var_setuju.get() == 1

    if nama_valid and nim_valid and jurusan_valid and setuju_valid:
        btn_submit.config(state=tk.NORMAL)
    else:
        btn_submit.config(state=tk.DISABLED)

# Fungsi untuk efek hover saat mouse masuk
def on_enter(event):
    if btn_submit['state'] == tk.NORMAL:
        btn_submit.config(bg="lightblue")

# Fungsi untuk efek hover saat mouse keluar
def on_leave(event):
    btn_submit.config(bg="SystemButtonFace") # Warna default tombol

# Fungsi untuk shortcut tombol Enter
def submit_shortcut(event=None):
    # Memanggil fungsi submit_data jika tombol aktif
    if btn_submit['state'] == tk.NORMAL:
        submit_data()

# Fungsi untuk menu "Simpan Hasil"
def simpan_hasil():
    # Mengambil teks dari label_hasil (jika ada)
    hasil_tersimpan = label_hasil.cget("text")

    # Cek apakah ada hasil untuk disimpan
    if not hasil_tersimpan or "BIODATA TERSIMPAN" not in hasil_tersimpan:
        messagebox.showwarning("Peringatan", "Tidak ada data untuk disimpan. Mohon submit terlebih dahulu.")
        return

    # Menyimpan ke file teks (simulasi)
    with open("biodata_tersimpan.txt", "w") as file:
        file.write(hasil_tersimpan)
    messagebox.showinfo("Info", "Data berhasil disimpan ke file 'biodata_tersimpan.txt'.")

# Fungsi untuk menu "Keluar"
def keluar_aplikasi():
    if messagebox.askokcancel("Keluar", "Apakah Anda yakin ingin keluar dari aplikasi?"):
        window.destroy()

# Membuat jendela utama
window = tk.Tk()

# Memberikan judul pada jendela utama
window.title("Form Biodata Mahasiswa")

# Mengatur ukuran jendela utama
window.geometry("500x600")

# Mengaktifkan resize jendela
window.resizable(True, True)
window.minsize(500, 600)

# Mengatur warna latar belakang jendela utama
window.configure(bg="lavender")


# Membuat frame utama
main_frame = tk.Frame(
    master=window,
    padx=20,
    pady=20,
    bg="lavender"
)

main_frame.pack(fill=tk.BOTH, expand=True)

# Konfigurasi responsive layout
main_frame.grid_columnconfigure(1, weight=1)


# Variabel untuk radiobutton jenis kelamin
var_jk = tk.StringVar(value="Pria")

# Variabel untuk checkbox
var_setuju = tk.IntVar()

# Variabel untuk real-time validation
var_nama = tk.StringVar()
var_nim = tk.StringVar()
var_jurusan = tk.StringVar()


main_frame.columnconfigure(1, weight=1)


# Judul menggunakan grid
label_judul = tk.Label(
    master=main_frame,
    text="FORM BIODATA MAHASISWA",
    font=("Arial", 16, "bold"),
    foreground="Black",
    bg="lavender"
)

label_judul.grid(
    row=0,
    column=0,
    columnspan=2,
    pady=20
)


# Frame khusus untuk input dengan border
frame_input = tk.Frame(
    master=main_frame,
    relief=tk.GROOVE,
    borderwidth=2,
    padx=10,
    pady=10
)

frame_input.grid(
    row=1,
    column=0,
    columnspan=2,
    sticky="EW"
)

frame_input.grid_columnconfigure(1, weight=1)


# Input nama di dalam frame_input
label_nama = tk.Label(
    master=frame_input,
    text="Nama Lengkap:",
    font=("Arial", 12)
)

label_nama.grid(
    row=0,
    column=0,
    sticky="W",
    pady=2
)


entry_nama = tk.Entry(
    master=frame_input,
    width=30,
    font=("Arial", 12),
    textvariable=var_nama
)

entry_nama.grid(
    row=0,
    column=1,
    pady=2,
    sticky="EW"
)


# Input NIM di dalam frame_input
label_nim = tk.Label(
    master=frame_input,
    text="NIM:",
    font=("Arial", 12)
)

label_nim.grid(
    row=1,
    column=0,
    sticky="W",
    pady=2
)


entry_nim = tk.Entry(
    master=frame_input,
    width=30,
    font=("Arial", 12),
    textvariable=var_nim
)

entry_nim.grid(
    row=1,
    column=1,
    pady=2,
    sticky="EW"
)


# Input Jurusan di dalam frame_input
label_jurusan = tk.Label(
    master=frame_input,
    text="Jurusan:",
    font=("Arial", 12)
)

label_jurusan.grid(
    row=2,
    column=0,
    sticky="W",
    pady=2
)


entry_jurusan = tk.Entry(
    master=frame_input,
    width=30,
    font=("Arial", 12),
    textvariable=var_jurusan
)

entry_jurusan.grid(
    row=2,
    column=1,
    pady=2,
    sticky="EW"
)


# Input alamat dengan Text widget
label_alamat = tk.Label(
    master=frame_input,
    text="Alamat:",
    font=("Arial", 12)
)

label_alamat.grid(
    row=3,
    column=0,
    sticky="NW",
    pady=2
)


# Frame untuk Text dan Scrollbar
frame_alamat = tk.Frame(
    master=frame_input,
    relief=tk.SUNKEN,
    borderwidth=1
)

frame_alamat.grid(
    row=3,
    column=1,
    pady=2,
    sticky="EW"
)


# Scrollbar untuk alamat
scrollbar_alamat = tk.Scrollbar(
    master=frame_alamat
)

scrollbar_alamat.pack(
    side=tk.RIGHT,
    fill=tk.Y
)


# Text widget untuk alamat
text_alamat = tk.Text(
    master=frame_alamat,
    height=5,
    width=28,
    font=("Arial", 12)
)

text_alamat.pack(
    side=tk.LEFT,
    fill=tk.BOTH,
    expand=True
)


# Hubungkan scrollbar dengan text
scrollbar_alamat.config(
    command=text_alamat.yview
)

text_alamat.config(
    yscrollcommand=scrollbar_alamat.set
)


# Jenis kelamin di dalam frame_input
label_jk = tk.Label(
    master=frame_input,
    text="Jenis Kelamin:",
    font=("Arial", 12)
)

label_jk.grid(
    row=4,
    column=0,
    sticky="W",
    pady=2
)


frame_jk = tk.Frame(
    master=frame_input
)

frame_jk.grid(
    row=4,
    column=1,
    sticky="W"
)


radio_pria = tk.Radiobutton(
    master=frame_jk,
    text="Pria",
    variable=var_jk,
    value="Pria"
)

radio_pria.pack(
    side=tk.LEFT
)


radio_wanita = tk.Radiobutton(
    master=frame_jk,
    text="Wanita",
    variable=var_jk,
    value="Wanita"
)

radio_wanita.pack(
    side=tk.LEFT
)


# Checkbox di dalam frame_input
check_setuju = tk.Checkbutton(
    master=frame_input,
    text="Saya menyetujui pengumpulan data ini.",
    variable=var_setuju,
    font=("Arial", 10),
    command=validate_form
)

check_setuju.grid(
    row=5,
    column=0,
    columnspan=2,
    pady=10,
    sticky="W"
)


# Tombol submit
btn_submit = tk.Button(
    master=main_frame,
    text="Submit Biodata",
    font=("Arial", 12, "bold"),
    command=submit_data,
    state=tk.DISABLED
)

btn_submit.grid(
    row=2,
    column=0,
    columnspan=2,
    pady=20,
    sticky="EW"
)

# Menghubungkan event Enter (mouse masuk) dan Leave (mouse keluar) ke button
btn_submit.bind("<Enter>", on_enter)
btn_submit.bind("<Leave>", on_leave)

label_hasil = tk.Label(master=main_frame, text="", font=("Arial", 12, "italic"), justify=tk.LEFT)
label_hasil.grid(row=7, column=0, columnspan=2, sticky="W", padx=10)


# Aktifkan trace untuk validasi real-time
var_nama.trace_add("write", validate_form)
var_nim.trace_add("write", validate_form)
var_jurusan.trace_add("write", validate_form)

# Menghubungkan event <Return> (tombol Enter) ke fungsi shortcut
entry_nama.bind("<Return>", submit_shortcut)
entry_nim.bind("<Return>", submit_shortcut)
entry_jurusan.bind("<Return>", submit_shortcut)
text_alamat.bind("<Return>", submit_shortcut)

# Membuat menu bar utama
menu_bar = tk.Menu(master=window)
window.config(menu=menu_bar)

# Membuat menu "File"
file_menu = tk.Menu(master=menu_bar, tearoff=0)

# Menambahkan menu "File" ke menu bar utama
menu_bar.add_cascade(label="File", menu=file_menu)

# Menambahkan item-item ke dalam menu "File"
file_menu.add_command(label="Simpan Hasil", command=simpan_hasil)
file_menu.add_separator() # Menambahkan garis pemisah
file_menu.add_command(label="Keluar", command=keluar_aplikasi)

# Menjalankan main loop
window.mainloop()
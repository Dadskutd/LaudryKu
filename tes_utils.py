from utils.keamanan import Keamanan
from utils.formatter import Formatter
from utils.validasi import Validasi, ValidasiError

print("== KEAMANAN ==")
h = Keamanan.hash_password("password123")
print("Hash password123 :", h)
print("Sama dgn admin DB:", h == "ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f")
print("Cocok (benar)    :", Keamanan.cocok("password123", h))
print("Cocok (salah)    :", Keamanan.cocok("salah", h))

print("\n== FORMATTER ==")
print("Rupiah           :", Formatter.rupiah(7000), "|", Formatter.rupiah(1250000))
print("Tambah hari      :", Formatter.tambah_hari("2026-11-30", 2))
print("Tanggal          :", Formatter.tanggal("2026-11-26"))
print("Hari ini (format):", len(Formatter.hari_ini()) == 10)

print("\n== VALIDASI ==")
print("Wajib isi        :", Validasi.wajib_isi("  Budi  ", "Nama"))
print("Nomor HP         :", Validasi.nomor_hp("0812 3456 7890"))
print("Bilangan positif :", Validasi.bilangan_positif("2,5", "Berat"))
print("Pilihan          :", Validasi.pilihan("Kiloan", ["Kiloan", "Satuan", "Express"], "Jenis"))

print("\n== TES ERROR (harus semua tertangkap) ==")
kasus = [
    ("Nama kosong",    lambda: Validasi.wajib_isi("   ", "Nama")),
    ("HP salah",       lambda: Validasi.nomor_hp("12345")),
    ("Berat huruf",    lambda: Validasi.bilangan_positif("abc", "Berat")),
    ("Berat nol",      lambda: Validasi.bilangan_positif("0", "Berat")),
    ("Jenis salah",    lambda: Validasi.pilihan("VIP", ["Kiloan", "Satuan", "Express"], "Jenis")),
]
for nama, fungsi in kasus:
    try:
        fungsi()
        print("GAGAL (tidak error):", nama)
    except ValidasiError as e:
        print("OK  ", nama, "->", e)
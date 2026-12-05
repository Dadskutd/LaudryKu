from config.database import db
from entities.entitas import Entitas
from entities.pelanggan import Pelanggan
from entities.petugas import Petugas
from entities.layanan import Layanan
from entities.transaksi import Transaksi
from utils.validasi import ValidasiError

print("== 1. BUAT OBJEK ==")
budi = Pelanggan("Budi", "081234567890", "Cirebon")
admin = Petugas("admin", "Administrator")
admin.atur_password("password123")
cuci = Layanan("Cuci + Setrika", "Kiloan", 7000, 2)
bedcover = Layanan("Bedcover", "Satuan", 30000, 3)
print(budi)
print(admin)
print(cuci)

print("\n== 2. ENKAPSULASI ==")
print("Baca lewat properti :", budi.nama)
try:
    print(budi.__nama)
except AttributeError:
    print("Akses langsung budi.__nama ditolak (private)")
try:
    admin.password_hash = "x"
except AttributeError:
    print("password_hash tidak bisa diubah dari luar (read-only)")
print("Cek password benar  :", admin.cek_password("password123"))
print("Cek password salah  :", admin.cek_password("salah"))

print("\n== 3. ABSTRAKSI ==")
try:
    Entitas()
except TypeError:
    print("Entitas() ditolak karena kelas abstrak")

print("\n== 4. TRANSAKSI (KOMPOSISI) ==")
t = Transaksi(budi, admin, tanggal_masuk="2026-11-26")
t.tambah_detail(cuci, 3)
t.tambah_detail(bedcover, 1)
print("Jumlah detail  :", len(t.detail))
print("Subtotal       :", [d.subtotal for d in t.detail])
print("Total biaya    :", t.total_biaya)
print("Tgl selesai    :", t.hitung_tanggal_selesai())
print("Nomor nota     :", t.buat_nota_id(1))

print("\n== 5. STATUS & PEMBAYARAN ==")
t.ubah_status("Proses")
print("Status         :", t.status_laundry)
for status in ["Diambil", "Selesai"]:
    try:
        t.ubah_status(status)
        print("Status         :", t.status_laundry)
    except ValidasiError as e:
        print("Ditolak        :", e)
t.tandai_lunas()
print("Pembayaran     :", t.status_pembayaran)
try:
    t.tandai_lunas()
except ValidasiError as e:
    print("Ditolak        :", e)

print("\n== 6. TERLAMBAT ==")
t2 = Transaksi(budi, admin, tanggal_masuk="2026-11-26")
t2.tambah_detail(cuci, 2)
t2.hitung_tanggal_selesai()
print("Selesai target :", t2.tanggal_selesai)
print("Cek 27 Nov     :", t2.terlambat("2026-11-27"))
print("Cek 30 Nov     :", t2.terlambat("2026-11-30"))

print("\n== 7. POLIMORFISME ==")
for obj in [budi, admin, cuci, t.detail[0]]:
    print(obj.__class__.__name__.ljust(16), list(obj.ke_dict().keys())[:3])

print("\n== 8. VALIDASI DI ENTITY ==")
kasus = [
    ("Pelanggan HP salah", lambda: Pelanggan("Ani", "123")),
    ("Layanan jenis salah", lambda: Layanan("X", "VIP", 5000)),
    ("Berat 0",            lambda: t.tambah_detail(cuci, 0)),
    ("Password pendek",    lambda: admin.atur_password("abc")),
]
for nama, fungsi in kasus:
    try:
        fungsi()
        print("GAGAL (tidak error):", nama)
    except ValidasiError as e:
        print("OK  ", nama, "->", e)

print("\n== 9. DARI DATABASE (dari_row) ==")
db.buat_tabel()
print(Petugas.dari_row(db.ambil_satu("SELECT * FROM petugas")))
print("Login admin/password123 :", Petugas.dari_row(db.ambil_satu("SELECT * FROM petugas")).cek_password("password123"))
daftar = [Layanan.dari_row(r) for r in db.ambil("SELECT * FROM layanan")]
print("Jumlah layanan dari DB  :", len(daftar), "| contoh:", daftar[0].nama_layanan, daftar[0].harga)
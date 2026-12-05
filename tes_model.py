import os

from config.database import Database
from config.settings import Settings
from entities.layanan import Layanan
from entities.pelanggan import Pelanggan
from entities.petugas import Petugas
from entities.transaksi import Transaksi
from models.detail_transaksi_model import DetailTransaksiModel
from models.layanan_model import LayananModel
from models.pelanggan_model import PelangganModel
from models.petugas_model import PetugasModel
from models.transaksi_model import TransaksiModel

# Database KHUSUS tes, supaya laundry.db asli tidak tercampur data tes
PATH_TES = os.path.join(Settings.BASE_DIR, "database", "tes_models.db")
if os.path.exists(PATH_TES):
    os.remove(PATH_TES)
dbt = Database(db_path=PATH_TES)
dbt.buat_tabel()

petugas_m = PetugasModel(dbt)
pelanggan_m = PelangganModel(dbt)
layanan_m = LayananModel(dbt)
transaksi_m = TransaksiModel(dbt)
detail_m = DetailTransaksiModel(dbt)

print("== 1. PETUGAS ==")
print("Jumlah awal            :", len(petugas_m.semua()))
admin = petugas_m.cari_username("admin")
print("Cari admin             :", admin)
print("Login admin/password123:", admin.cek_password("password123"))
print("Cari username salah    :", petugas_m.cari_username("hantu"))
kasir = Petugas("kasir1", "Kasir Satu")
kasir.atur_password("kasir123")
petugas_m.tambah(kasir)
print("Tambah kasir1, id      :", kasir.id)
try:
    petugas_m.tambah(kasir)
except Exception as e:
    print("Username kembar ditolak:", e)
kasir.nama = "Kasir Utama"
petugas_m.ubah(kasir)
print("Setelah ubah           :", petugas_m.cari_id(kasir.id).nama)
petugas_m.hapus(kasir.id)
print("Setelah hapus, jumlah  :", len(petugas_m.semua()))

print("\n== 2. PELANGGAN ==")
budi = pelanggan_m.tambah(Pelanggan("Budi", "081234567890", "Cirebon"))
siti = pelanggan_m.tambah(Pelanggan("Siti", "085611112222"))
print("ID Budi, Siti          :", budi.id, siti.id)
print("Semua                  :", [p.nama for p in pelanggan_m.semua()])
print("Cari 'bud'             :", [p.nama for p in pelanggan_m.semua("bud")])
print("Cari '0856'            :", [p.nama for p in pelanggan_m.semua("0856")])
siti.alamat = "Kuningan"
pelanggan_m.ubah(siti)
print("Alamat Siti sekarang   :", pelanggan_m.cari_id(siti.id).alamat)

print("\n== 3. LAYANAN ==")
semua_layanan = layanan_m.semua()
print("Jumlah layanan awal    :", len(semua_layanan))
cuci, bedcover = semua_layanan[0], semua_layanan[3]
print("Layanan 1 dan 4        :", cuci.nama_layanan, "|", bedcover.nama_layanan)
baru = layanan_m.tambah(Layanan("Sepatu", "Satuan", 20000, 2))
print("Tambah Sepatu, id      :", baru.id)
layanan_m.hapus(baru.id)
print("Hapus Sepatu, cari_id  :", layanan_m.cari_id(baru.id))

print("\n== 4. TRANSAKSI (SIMPAN + DETAIL) ==")
t = Transaksi(budi, admin, tanggal_masuk="2026-11-26")
t.tambah_detail(cuci, 3)
t.tambah_detail(bedcover, 1)
t.hitung_tanggal_selesai()
print("Nomor urut berikutnya  :", transaksi_m.nomor_urut_berikutnya("2026-11-26"))
t.buat_nota_id(transaksi_m.nomor_urut_berikutnya("2026-11-26"))
transaksi_m.simpan(t)
print("Tersimpan: id, nota    :", t.id, t.nota_id)
print("ID detail              :", [d.id for d in t.detail])

print("\n== 5. BACA ULANG DARI DATABASE ==")
b = transaksi_m.cari_id(t.id)
print("Pelanggan, petugas     :", b.pelanggan.nama, "|", b.petugas.nama)
print("Total, selesai         :", b.total_biaya, "|", b.tanggal_selesai)
print("Detail                 :", [(d.layanan.nama_layanan, d.berat_atau_jumlah, d.subtotal) for d in b.detail])
print("Nomor urut berikutnya  :", transaksi_m.nomor_urut_berikutnya("2026-11-26"))

print("\n== 6. UBAH STATUS & LUNAS ==")
b.ubah_status("Proses")
b.tandai_lunas()
transaksi_m.ubah(b)
c = transaksi_m.cari_id(t.id)
print("Status tersimpan       :", c.status_laundry, "|", c.status_pembayaran)

print("\n== 7. HARGA BERUBAH, TRANSAKSI LAMA TETAP ==")
cuci.harga = 9000
layanan_m.ubah(cuci)
d = transaksi_m.cari_id(t.id)
print("Harga layanan sekarang :", layanan_m.cari_id(cuci.id).harga)
print("Total transaksi lama   :", d.total_biaya, "(harus tetap 51000)")

print("\n== 8. CARI, LAPORAN ==")
t2 = Transaksi(siti, admin, tanggal_masuk="2026-11-27")
t2.tambah_detail(layanan_m.cari_id(cuci.id), 2)
t2.hitung_tanggal_selesai()
t2.buat_nota_id(transaksi_m.nomor_urut_berikutnya("2026-11-27"))
transaksi_m.simpan(t2)
print("Semua (terbaru di atas):", [x.nota_id for x in transaksi_m.semua()])
print("Cari 'Siti'            :", [x.nota_id for x in transaksi_m.semua("Siti")])
print("Cari '20261126'        :", [x.nota_id for x in transaksi_m.semua("20261126")])
print("Ringkasan              :", transaksi_m.ringkasan())
print("Hitung status          :", transaksi_m.hitung_status())
print("Periode 26-26 Nov      :", [x.nota_id for x in transaksi_m.daftar_periode("2026-11-26", "2026-11-26")])

print("\n== 9. PROTEKSI DATA ==")
try:
    pelanggan_m.hapus(budi.id)
except Exception as e:
    print("Hapus pelanggan ber-transaksi ditolak:", e)
try:
    layanan_m.hapus(bedcover.id)
except Exception as e:
    print("Hapus layanan terpakai ditolak       :", e)
sebelum = transaksi_m.ringkasan()["jumlah_transaksi"]
rusak = Transaksi(Pelanggan("Tamu", "081200000000"), admin, tanggal_masuk="2026-11-28")  # pelanggan belum tersimpan
rusak.tambah_detail(cuci, 1)
rusak.buat_nota_id(1)
try:
    transaksi_m.simpan(rusak)
except Exception as e:
    print("Simpan gagal ditolak                 :", e)
print("Jumlah transaksi tidak berubah       :", transaksi_m.ringkasan()["jumlah_transaksi"] == sebelum)

print("\n== 10. HAPUS TRANSAKSI (DETAIL IKUT TERHAPUS) ==")
id_hapus = t2.id
print("Detail sebelum hapus   :", len(detail_m.per_transaksi(id_hapus)))
transaksi_m.hapus(id_hapus)
print("Transaksi setelah hapus:", transaksi_m.cari_id(id_hapus))
print("Detail setelah hapus   :", len(detail_m.per_transaksi(id_hapus)))

os.remove(PATH_TES)
print("\nSELESAI - database tes dihapus.")
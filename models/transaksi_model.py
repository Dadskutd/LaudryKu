"""MODELS - TransaksiModel (transaksi + detailnya, dan query laporan)."""
import sqlite3

from entities.transaksi import Transaksi
from models.base_model import BaseModel
from models.detail_transaksi_model import DetailTransaksiModel
from models.pelanggan_model import PelangganModel
from models.petugas_model import PetugasModel
from utils.validasi import ValidasiError


class TransaksiModel(BaseModel):
    TABEL = "transaksi"
    KOLOM_ID = "id_transaksi"

    def __init__(self, database=None):
        super().__init__(database)
        self._pelanggan_model = PelangganModel(self._db)
        self._petugas_model = PetugasModel(self._db)
        self._detail_model = DetailTransaksiModel(self._db)

    def _ke_entitas(self, row):
        pelanggan = self._pelanggan_model.cari_id(row["id_pelanggan"])
        petugas = self._petugas_model.cari_id(row["id_petugas"])
        t = Transaksi(pelanggan, petugas, row["tanggal_masuk"], row["tanggal_selesai"],
                      row["nota_id"], row["status_laundry"], row["status_pembayaran"],
                      row["id_transaksi"])
        t.muat_detail(self._detail_model.per_transaksi(row["id_transaksi"]))
        return t

    # ---------- baca ----------
    def semua(self, cari=""):
        """Transaksi terbaru di atas; 'cari' mencocokkan nomor nota atau nama pelanggan."""
        if cari.strip():
            pola = f"%{cari.strip()}%"
            rows = self._db.ambil(
                "SELECT t.* FROM transaksi t JOIN pelanggan p ON p.id_pelanggan = t.id_pelanggan "
                "WHERE t.nota_id LIKE ? OR p.nama LIKE ? ORDER BY t.id_transaksi DESC", (pola, pola))
        else:
            rows = self._db.ambil("SELECT * FROM transaksi ORDER BY id_transaksi DESC")
        return [self._ke_entitas(r) for r in rows]

    def nomor_urut_berikutnya(self, tanggal_masuk):
        """Nomor urut nota untuk tanggal tersebut (dipakai Transaksi.buat_nota_id)."""
        rows = self._db.ambil("SELECT nota_id FROM transaksi WHERE tanggal_masuk = ?", (tanggal_masuk,))
        terbesar = 0
        for r in rows:
            try:
                terbesar = max(terbesar, int(r["nota_id"].split("-")[-1]))
            except ValueError:
                pass
        return terbesar + 1

    # ---------- tulis ----------
    def tambah(self, transaksi):
        """Menyimpan transaksi + semua detailnya dalam SATU transaksi database (semua berhasil atau batal)."""
        if not transaksi.detail:
            raise ValidasiError("Transaksi harus punya minimal satu layanan.")
        if not transaksi.nota_id:
            raise ValidasiError("Nomor nota belum dibuat.")
        conn = self._db.koneksi()
        try:
            cur = conn.execute(
                "INSERT INTO transaksi (nota_id, id_pelanggan, id_petugas, tanggal_masuk, tanggal_selesai, "
                "status_laundry, status_pembayaran, total_biaya) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (transaksi.nota_id, transaksi.pelanggan.id, transaksi.petugas.id, transaksi.tanggal_masuk,
                 transaksi.tanggal_selesai, transaksi.status_laundry, transaksi.status_pembayaran,
                 transaksi.total_biaya))
            id_transaksi = cur.lastrowid
            id_detail = []
            for d in transaksi.detail:
                c = conn.execute(
                    "INSERT INTO detail_transaksi (id_transaksi, id_layanan, berat_atau_jumlah, subtotal) "
                    "VALUES (?, ?, ?, ?)",
                    (id_transaksi, d.layanan.id, d.berat_atau_jumlah, d.subtotal))
                id_detail.append(c.lastrowid)
            conn.commit()
        except sqlite3.IntegrityError:
            conn.rollback()
            raise Exception("Transaksi gagal disimpan: pelanggan/petugas/layanan belum tersimpan, "
                            "atau nomor nota sudah ada.")
        except sqlite3.Error as e:
            conn.rollback()
            raise Exception(f"Gagal menyimpan transaksi: {e}")
        finally:
            conn.close()
        # id baru dipasang ke objek hanya setelah semuanya berhasil tersimpan
        transaksi.id = id_transaksi
        for d, id_d in zip(transaksi.detail, id_detail):
            d.id = id_d
        return transaksi

    def simpan(self, transaksi):
        """Nama lain untuk tambah(), sesuai method simpan() di class diagram."""
        return self.tambah(transaksi)

    def ubah(self, transaksi):
        """Memperbarui status laundry, status pembayaran, dan tanggal selesai."""
        self._pastikan_id(transaksi)
        self._db.jalankan(
            "UPDATE transaksi SET status_laundry = ?, status_pembayaran = ?, tanggal_selesai = ? "
            "WHERE id_transaksi = ?",
            (transaksi.status_laundry, transaksi.status_pembayaran, transaksi.tanggal_selesai, transaksi.id))

    # hapus() diwarisi dari BaseModel; detail ikut terhapus otomatis (ON DELETE CASCADE di schema.sql)

    # ---------- laporan ----------
    def ringkasan(self):
        r = self._db.ambil_satu(
            "SELECT COUNT(*) AS jumlah, "
            "COALESCE(SUM(CASE WHEN status_pembayaran = 'Lunas' THEN total_biaya END), 0) AS pendapatan, "
            "COALESCE(SUM(CASE WHEN status_pembayaran = 'Belum Lunas' THEN total_biaya END), 0) AS belum_dibayar "
            "FROM transaksi")
        return {"jumlah_transaksi": r["jumlah"], "pendapatan": r["pendapatan"],
                "belum_dibayar": r["belum_dibayar"]}

    def hitung_status(self):
        hasil = {status: 0 for status in Transaksi.URUTAN_STATUS}
        for r in self._db.ambil("SELECT status_laundry, COUNT(*) AS n FROM transaksi GROUP BY status_laundry"):
            hasil[r["status_laundry"]] = r["n"]
        return hasil

    def daftar_periode(self, tanggal_awal, tanggal_akhir):
        rows = self._db.ambil(
            "SELECT * FROM transaksi WHERE tanggal_masuk BETWEEN ? AND ? ORDER BY tanggal_masuk, id_transaksi",
            (tanggal_awal, tanggal_akhir))
        return [self._ke_entitas(r) for r in rows]
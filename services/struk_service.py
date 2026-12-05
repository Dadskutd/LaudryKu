"""service untuk membuat nota transaksi dalam bentuk file HTML."""

# digunakan untuk mengamankan teks sebelum dimasukkan ke HTML
import html

# digunakan untuk mengatur lokasi dan membuat folder penyimpanan
from pathlib import Path

# mengambil pengaturan nama dan alamat toko
from config.settings import Settings

# mengambil fungsi untuk memformat angka dan tanggal
from utils.formatter import Formatter


class StrukService:

    # menyiapkan folder penyimpanan nota dan pengaturan browser
    def __init__(self, folder_output=None, buka_browser=True):

        # menyimpan nota di folder output dalam proyek
        self.folder_output = Path(folder_output or (Path(Settings.BASE_DIR) / "output" / "nota"))
        self.buka_browser = buka_browser

    # mengamankan teks agar tidak merusak struktur HTML
    @staticmethod
    def _aman(nilai):
        return html.escape(str(nilai if nilai is not None else ""))

    # membuat isi nota dalam bentuk HTML
    def buat_html(self, transaksi):
        baris = []

        # mengambil setiap layanan yang ada di transaksi
        for detail in transaksi.detail:

            # menentukan satuan berdasarkan jenis layanan
            satuan = "kg" if detail.layanan.jenis_layanan == "Kiloan" else "pcs"

            # memasukkan nama layanan, jumlah, dan subtotal ke tabel nota
            baris.append(
                "<tr>"
                f"<td>{self._aman(detail.layanan.nama_layanan)}</td>"
                f"<td>{self._aman(detail.berat_atau_jumlah)} {satuan}</td>"
                f"<td>{Formatter.rupiah(detail.subtotal)}</td>"
                "</tr>"
            )

        # menampilkan pesan jika transaksi belum memiliki detail layanan
        daftar_detail = "".join(baris) or '<tr><td colspan="3">Belum ada detail layanan</td></tr>'

        # mengambil data pelanggan yang terhubung dengan transaksi
        pelanggan = transaksi.pelanggan

        # menyusun tampilan nota menggunakan HTML dan CSS
        return f"""<!doctype html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nota {self._aman(transaksi.nota_id)}</title>
<style>body{{font-family:Arial,sans-serif;color:#222;max-width:720px;margin:30px auto;padding:20px}}h1,p{{margin:6px 0}}.center{{text-align:center}}table{{width:100%;border-collapse:collapse;margin-top:18px}}th,td{{padding:10px;border-bottom:1px solid #ddd;text-align:left}}.total{{text-align:right;font-size:20px;font-weight:bold;margin-top:18px}}.muted{{color:#666;font-size:13px}}@media print{{button{{display:none}}body{{margin:0}}}}</style></head>
<body><div class="center"><h1>{self._aman(Settings.NAMA_TOKO)}</h1><p>{self._aman(Settings.ALAMAT_TOKO)}</p><p class="muted">BUKTI TRANSAKSI LAUNDRY</p></div>
<hr><p><b>No. Nota:</b> {self._aman(transaksi.nota_id)}</p><p><b>Pelanggan:</b> {self._aman(pelanggan.nama)}</p>
<p><b>No. HP:</b> {self._aman(pelanggan.no_hp)}</p><p><b>Tanggal masuk:</b> {self._aman(Formatter.tanggal(transaksi.tanggal_masuk))}</p>
<p><b>Estimasi selesai:</b> {self._aman(Formatter.tanggal(transaksi.tanggal_selesai))}</p>
<table><thead><tr><th>Layanan</th><th>Berat/Jumlah</th><th>Subtotal</th></tr></thead><tbody>{daftar_detail}</tbody></table>
<p class="total">Total: {Formatter.rupiah(transaksi.total_biaya)}</p>
<p><b>Status laundry:</b> {self._aman(transaksi.status_laundry)}</p><p><b>Status pembayaran:</b> {self._aman(transaksi.status_pembayaran)}</p>
<p class="muted">Petugas: {self._aman(transaksi.petugas.nama)}</p><div class="center"><button onclick="window.print()">Cetak nota</button></div></body></html>"""

    # menyimpan nota ke file HTML dan membukanya melalui browser
    def cetak(self, transaksi):

        # memastikan data transaksi tersedia
        if transaksi is None:
            raise ValueError("Transaksi tidak ditemukan.")

        # membuat folder penyimpanan jika belum tersedia
        self.folder_output.mkdir(parents=True, exist_ok=True)

        # menentukan nama dan lokasi file nota
        nama_file = f"nota_{transaksi.id or transaksi.nota_id}.html"
        lokasi = self.folder_output / nama_file

        # menyimpan hasil HTML ke dalam file
        lokasi.write_text(self.buat_html(transaksi), encoding="utf-8")

        # membuka nota di browser jika pengaturannya aktif
        if self.buka_browser:
            import webbrowser

            if not webbrowser.open(lokasi.resolve().as_uri()):
                # mengembalikan lokasi file jika browser gagal dibuka
                return lokasi

        return lokasi
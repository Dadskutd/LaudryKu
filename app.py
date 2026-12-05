import re
from datetime import date, timedelta
from urllib.parse import quote

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

try:
    from utils.validasi import Validasi, ValidasiError
except ImportError:
    class ValidasiError(Exception):
        pass

    class Validasi:
        @staticmethod
        def wajib_isi(nilai, nama_kolom):
            teks = str(nilai or "").strip()
            if not teks:
                raise ValidasiError(f"{nama_kolom} wajib diisi.")
            return teks

        @staticmethod
        def nomor_hp(nilai):
            bersih = re.sub(r"[\s-]", "", str(nilai or ""))
            if not re.fullmatch(r"(?:\+62|62|0)8\d{8,11}", bersih):
                raise ValidasiError("Nomor HP tidak valid. Contoh: 081234567890")
            return bersih

try:
    from models.petugas_model import PetugasModel
except ImportError:
    PetugasModel = None


STATUS_URUTAN = ["diterima", "dicuci", "disetrika", "selesai", "diambil"]
STATUS_LABEL = {
    "diterima": "Diterima",
    "dicuci": "Dicuci",
    "disetrika": "Disetrika",
    "selesai": "Siap diambil",
    "diambil": "Sudah diambil",
}
BAYAR_LABEL = {"belum_lunas": "Belum lunas", "lunas": "Lunas"}
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def angka_bulat(nilai, nama, minimal=1):
    try:
        n = int(str(nilai).strip())
    except ValueError:
        raise ValidasiError(f"{nama} harus berupa angka bulat.")
    if n < minimal:
        raise ValidasiError(f"{nama} minimal {minimal}.")
    return n


def tautan_wa(nomor_hp, pesan):
    """Buat tautan WhatsApp (wa.me). Padanan kirimWA() di services/."""
    nomor = re.sub(r"\D", "", nomor_hp)
    if nomor.startswith("0"):
        nomor = "62" + nomor[1:]
    return f"https://wa.me/{nomor}?text={quote(pesan)}"


def _verifikasi_password_petugas(petugas, password_input):
    """Cocokkan password input dengan atribut/method pada entitas Petugas."""
    if petugas is None:
        return False

    for nama_method in ("cek_password", "verifikasi_password", "cocokkan_password"):
        fn = getattr(petugas, nama_method, None)
        if callable(fn):
            return bool(fn(password_input))

    password_tersimpan = getattr(petugas, "password_hash", None)
    if password_tersimpan is None:
        password_tersimpan = getattr(petugas, "password", None)

    return password_tersimpan == password_input


class TokoDemo:
    """Penyimpanan sementara di memori untuk data non-petugas."""

    def __init__(self):
        self.pelanggan = [
            {"id_pelanggan": 1, "nama": "Siti Rahayu", "no_hp": "081234567890", "alamat": "Jl. Veteran No. 12"},
            {"id_pelanggan": 2, "nama": "Budi Santoso", "no_hp": "085712345678", "alamat": "Perum Griya Asri B4"},
            {"id_pelanggan": 3, "nama": "Dewi Lestari", "no_hp": "082198765432", "alamat": "Jl. Cimanuk No. 7"},
        ]
        self.layanan = []
        for nama, jenis, harga, hari in [
            ("Cuci kiloan", "Kiloan", 7000, 2),
            ("Cuci dan setrika", "Kiloan", 9000, 2),
            ("Setrika saja", "Kiloan", 5000, 1),
            ("Cuci ekspres", "Kiloan", 14000, 1),
            ("Bed cover", "Satuan", 35000, 3),
        ]:
            self.tambah_layanan(nama, jenis, harga, hari)
        self.transaksi = []
        self._seed()

    def _seed(self):
        hari_ini = date.today()
        contoh = [  # (pelanggan, [(layanan, jumlah)], status, bayar, masuk berapa hari lalu)
            (1, [(2, 3)], "diterima", "belum_lunas", 0),
            (2, [(1, 5), (5, 1)], "dicuci", "lunas", 1),
            (3, [(5, 1)], "selesai", "belum_lunas", 3),
            (1, [(4, 2)], "disetrika", "lunas", 1),
            (2, [(1, 4)], "dicuci", "belum_lunas", 5),  # sengaja terlambat
        ]
        for pel, item, status, bayar, lalu in contoh:
            t = self.buat_transaksi(pel, 1, item, masuk=hari_ini - timedelta(days=lalu))
            t["status_laundry"], t["status_pembayaran"] = status, bayar

    # ---------- Pelanggan ----------
    def daftar_pelanggan(self, kata=""):
        kata = kata.lower()
        return [p for p in self.pelanggan if kata in p["nama"].lower() or kata in p["no_hp"]]

    def cari_pelanggan(self, id_pelanggan):
        return next((p for p in self.pelanggan if p["id_pelanggan"] == id_pelanggan), None)

    def tambah_pelanggan(self, nama, no_hp, alamat):
        data = {
            "id_pelanggan": max([p["id_pelanggan"] for p in self.pelanggan], default=0) + 1,
            "nama": nama,
            "no_hp": no_hp,
            "alamat": alamat,
        }
        self.pelanggan.append(data)

    def ubah_pelanggan(self, id_pelanggan, nama, no_hp, alamat):
        p = self.cari_pelanggan(id_pelanggan) or abort(404)
        p.update(nama=nama, no_hp=no_hp, alamat=alamat)

    def hapus_pelanggan(self, id_pelanggan):
        if any(t["id_pelanggan"] == id_pelanggan for t in self.transaksi):
            raise ValidasiError("Pelanggan ini sudah punya transaksi, jadi tidak bisa dihapus.")
        self.pelanggan = [p for p in self.pelanggan if p["id_pelanggan"] != id_pelanggan]

    # ---------- Layanan ----------
    def cari_layanan(self, id_layanan):
        return next((l for l in self.layanan if l["id_layanan"] == id_layanan), None)

    def tambah_layanan(self, nama, jenis, harga, hari):
        self.layanan.append({
            "id_layanan": max([l["id_layanan"] for l in self.layanan], default=0) + 1,
            "nama_layanan": nama,
            "jenis_layanan": jenis,
            "harga_per_kg_atau_pcs": harga,
            "estimasi_hari": hari,
            "satuan": "kg" if jenis == "Kiloan" else "pcs",
        })

    def ubah_layanan(self, id_layanan, nama, jenis, harga, hari):
        l = self.cari_layanan(id_layanan) or abort(404)
        l.update(
            nama_layanan=nama,
            jenis_layanan=jenis,
            harga_per_kg_atau_pcs=harga,
            estimasi_hari=hari,
            satuan="kg" if jenis == "Kiloan" else "pcs",
        )

    def hapus_layanan(self, id_layanan):
        if any(d["id_layanan"] == id_layanan for t in self.transaksi for d in t["detail"]):
            raise ValidasiError("Layanan ini sudah dipakai di transaksi, jadi tidak bisa dihapus.")
        self.layanan = [l for l in self.layanan if l["id_layanan"] != id_layanan]

    # ---------- Transaksi ----------
    def buat_transaksi(self, id_pelanggan, id_petugas, item, masuk=None):
        if not self.cari_pelanggan(id_pelanggan):
            raise ValidasiError("Pilih pelanggan dulu.")
        if not item:
            raise ValidasiError("Tambahkan minimal satu layanan.")
        masuk = masuk or date.today()
        detail, estimasi = [], 0
        for id_layanan, jumlah in item:
            lay = self.cari_layanan(id_layanan)
            if not lay:
                raise ValidasiError("Layanan tidak ditemukan.")
            detail.append({
                "id_detail": len(detail) + 1,
                "id_layanan": id_layanan,
                "nama_layanan": lay["nama_layanan"],
                "satuan": lay["satuan"],
                "berat_atau_jumlah": jumlah,
                "harga": lay["harga_per_kg_atau_pcs"],
                "subtotal": int(round(lay["harga_per_kg_atau_pcs"] * jumlah)),
            })
            estimasi = max(estimasi, lay["estimasi_hari"])
        nomor = len(self.transaksi) + 1
        t = {
            "id_transaksi": nomor,
            "nota_id": f"NT-{masuk:%y%m%d}-{nomor:03d}",
            "id_pelanggan": id_pelanggan,
            "id_petugas": id_petugas,
            "tanggal_masuk": masuk,
            "tanggal_selesai": masuk + timedelta(days=estimasi),
            "status_laundry": "diterima",
            "status_pembayaran": "belum_lunas",
            "total_biaya": sum(d["subtotal"] for d in detail),
            "detail": detail,
        }
        self.transaksi.append(t)
        return t

    def _nama_petugas_db(self, id_petugas):
        if PetugasModel is None or id_petugas is None:
            return "-"
        try:
            model = PetugasModel()
            petugas = model.cari_id(id_petugas)
            return getattr(petugas, "nama", "-") if petugas else "-"
        except Exception:
            return "-"

    def _perkaya(self, t):
        t = dict(t)
        pel = self.cari_pelanggan(t["id_pelanggan"])
        nama_petugas = self._nama_petugas_db(t["id_petugas"])
        i = STATUS_URUTAN.index(t["status_laundry"])
        d = t["detail"]
        pertama = f"{d[0]['nama_layanan']}, {d[0]['berat_atau_jumlah']:g} {d[0]['satuan']}"
        t.update(
            pelanggan=pel["nama"],
            no_hp=pel["no_hp"],
            alamat=pel["alamat"],
            petugas=nama_petugas,
            langkah=i,
            berikutnya=STATUS_URUTAN[i + 1] if i < len(STATUS_URUTAN) - 1 else None,
            terlambat=t["status_laundry"] != "diambil" and t["tanggal_selesai"] < date.today(),
            ringkasan=pertama + (f" dan {len(d) - 1} layanan lain" if len(d) > 1 else ""),
        )
        return t

    def cari_transaksi(self, id_transaksi):
        t = next((x for x in self.transaksi if x["id_transaksi"] == id_transaksi), None)
        return self._perkaya(t) if t else None

    def daftar_transaksi(self, saring="", kata=""):
        hasil = [self._perkaya(t) for t in reversed(self.transaksi)]
        kata = kata.lower()
        if kata:
            hasil = [t for t in hasil if kata in t["nota_id"].lower() or kata in t["pelanggan"].lower()]
        if saring in STATUS_URUTAN:
            hasil = [t for t in hasil if t["status_laundry"] == saring]
        elif saring == "belum_lunas":
            hasil = [t for t in hasil if t["status_pembayaran"] == "belum_lunas"]
        elif saring == "terlambat":
            hasil = [t for t in hasil if t["terlambat"]]
        return hasil

    def ubah_status(self, id_transaksi):
        t = next((x for x in self.transaksi if x["id_transaksi"] == id_transaksi), None) or abort(404)
        i = STATUS_URUTAN.index(t["status_laundry"])
        if i < len(STATUS_URUTAN) - 1:
            t["status_laundry"] = STATUS_URUTAN[i + 1]
        return t

    def tandai_lunas(self, id_transaksi):
        t = next((x for x in self.transaksi if x["id_transaksi"] == id_transaksi), None) or abort(404)
        t["status_pembayaran"] = "lunas"
        return t

    def ringkasan(self):
        semua = [self._perkaya(t) for t in self.transaksi]
        per_status = {s: 0 for s in STATUS_URUTAN}
        for t in semua:
            per_status[t["status_laundry"]] += 1
        return {
            "per_status": per_status,
            "total": len(semua),
            "dibayar": sum(t["total_biaya"] for t in semua if t["status_pembayaran"] == "lunas"),
            "belum_dibayar": sum(t["total_biaya"] for t in semua if t["status_pembayaran"] == "belum_lunas"),
            "terlambat": sum(1 for t in semua if t["terlambat"]),
            "pelanggan": len(self.pelanggan),
        }


app = Flask(__name__)
app.secret_key = "ganti-dengan-kunci-rahasia"  # wajib untuk session dan flash
app.jinja_env.globals.update(STATUS_URUTAN=STATUS_URUTAN, STATUS_LABEL=STATUS_LABEL, BAYAR_LABEL=BAYAR_LABEL)
toko = TokoDemo()


@app.template_filter("rupiah")
def rupiah(nilai):
    return "Rp" + f"{int(nilai):,}".replace(",", ".")


@app.template_filter("tgl")
def tgl(d):
    return f"{d.day} {BULAN[d.month - 1]} {d.year}"


@app.before_request
def wajib_login():
    if request.endpoint in (None, "static", "login"):
        return None
    if "petugas" not in session:
        return redirect(url_for("login", next=request.path))
    return None


# ---------- akun ----------
@app.route("/masuk", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        petugas = None
        if PetugasModel is not None:
            petugas = PetugasModel().cari_username(username)

        if petugas is not None and _verifikasi_password_petugas(petugas, password):
            id_petugas = getattr(petugas, "id", None)
            if id_petugas is None:
                id_petugas = getattr(petugas, "id_petugas", None)
            nama_petugas = getattr(petugas, "nama", username)

            session["petugas"] = {"id": id_petugas, "nama": nama_petugas}
            tujuan = request.args.get("next", "")
            return redirect(
                tujuan if tujuan.startswith("/") and not tujuan.startswith("//") else url_for("dashboard")
            )

        flash("Username atau password salah. Periksa lagi lalu coba masuk.", "error")
    return render_template("login.html")


@app.post("/keluar")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------- beranda ----------
@app.route("/")
def dashboard():
    return render_template("dashboard.html", ringkasan=toko.ringkasan(), terbaru=toko.daftar_transaksi()[:4])


# ---------- transaksi ----------
@app.route("/transaksi")
def transaksi():
    saring, kata = request.args.get("saring", ""), request.args.get("q", "").strip()
    return render_template("transaksi.html", daftar=toko.daftar_transaksi(saring, kata), saring=saring, kata=kata)


@app.route("/transaksi/baru", methods=["GET", "POST"])
def transaksi_baru():
    if request.method == "POST":
        try:
            id_pelanggan = request.form.get("id_pelanggan", type=int)
            item = []
            for lid, jml in zip(request.form.getlist("id_layanan"), request.form.getlist("jumlah")):
                if not lid and not jml.strip():
                    continue
                try:
                    jumlah = float(jml.replace(",", "."))
                    id_layanan = int(lid)
                except ValueError:
                    raise ValidasiError("Pilih layanan dan isi jumlahnya di setiap baris.")
                if jumlah <= 0:
                    raise ValidasiError("Jumlah harus lebih dari 0.")
                item.append((id_layanan, jumlah))
            t = toko.buat_transaksi(id_pelanggan, session["petugas"]["id"], item)
            flash(f"Transaksi {t['nota_id']} tersimpan.", "ok")
            return redirect(url_for("transaksi_detail", id_transaksi=t["id_transaksi"]))
        except ValidasiError as e:
            flash(str(e), "error")
    return render_template("transaksi_baru.html", pelanggan=toko.pelanggan, layanan=toko.layanan)


@app.route("/transaksi/<int:id_transaksi>")
def transaksi_detail(id_transaksi):
    t = toko.cari_transaksi(id_transaksi) or abort(404)
    return render_template("transaksi_detail.html", t=t)


@app.post("/transaksi/<int:id_transaksi>/status")
def transaksi_status(id_transaksi):
    t = toko.ubah_status(id_transaksi)
    flash(f"Status {t['nota_id']} diubah menjadi {STATUS_LABEL[t['status_laundry']]}.", "ok")
    return redirect(url_for("transaksi_detail", id_transaksi=id_transaksi))


@app.post("/transaksi/<int:id_transaksi>/lunas")
def transaksi_lunas(id_transaksi):
    t = toko.tandai_lunas(id_transaksi)
    flash(f"{t['nota_id']} ditandai lunas.", "ok")
    return redirect(url_for("transaksi_detail", id_transaksi=id_transaksi))


@app.route("/transaksi/<int:id_transaksi>/struk")
def transaksi_struk(id_transaksi):
    t = toko.cari_transaksi(id_transaksi) or abort(404)
    return render_template("struk.html", t=t)


@app.route("/transaksi/<int:id_transaksi>/wa")
def transaksi_wa(id_transaksi):
    t = toko.cari_transaksi(id_transaksi) or abort(404)
    pesan = (
        f"Halo {t['pelanggan']}, cucian Anda (nota {t['nota_id']}) berstatus "
        f"{STATUS_LABEL[t['status_laundry']]}. Total {rupiah(t['total_biaya'])} "
        f"({BAYAR_LABEL[t['status_pembayaran']].lower()}). "
        f"Estimasi selesai {tgl(t['tanggal_selesai'])}. Terima kasih, The Laundry."
    )
    return redirect(tautan_wa(t["no_hp"], pesan))


# ---------- pelanggan ----------
@app.route("/pelanggan", methods=["GET", "POST"])
def pelanggan():
    isian, kata = {}, request.args.get("q", "").strip()
    ubah_id = request.args.get("ubah", type=int)
    if request.method == "POST":
        isian = request.form
        ubah_id = request.form.get("id_pelanggan", type=int)
        try:
            nama = Validasi.wajib_isi(request.form.get("nama"), "Nama")
            no_hp = Validasi.nomor_hp(request.form.get("no_hp"))
            alamat = Validasi.wajib_isi(request.form.get("alamat"), "Alamat")
            if ubah_id:
                toko.ubah_pelanggan(ubah_id, nama, no_hp, alamat)
                flash(f"Data {nama} diperbarui.", "ok")
            else:
                toko.tambah_pelanggan(nama, no_hp, alamat)
                flash(f"Pelanggan {nama} disimpan.", "ok")
            return redirect(url_for("pelanggan"))
        except ValidasiError as e:
            flash(str(e), "error")
    edit = toko.cari_pelanggan(ubah_id) if ubah_id else None
    return render_template("pelanggan.html", daftar=toko.daftar_pelanggan(kata), kata=kata, edit=edit, isian=isian)


@app.post("/pelanggan/<int:id_pelanggan>/hapus")
def pelanggan_hapus(id_pelanggan):
    try:
        toko.hapus_pelanggan(id_pelanggan)
        flash("Pelanggan dihapus.", "ok")
    except ValidasiError as e:
        flash(str(e), "error")
    return redirect(url_for("pelanggan"))


# ---------- layanan ----------
@app.route("/layanan", methods=["GET", "POST"])
def layanan():
    isian = {}
    ubah_id = request.args.get("ubah", type=int)
    if request.method == "POST":
        isian = request.form
        ubah_id = request.form.get("id_layanan", type=int)
        try:
            nama = Validasi.wajib_isi(request.form.get("nama_layanan"), "Nama layanan")
            jenis = request.form.get("jenis_layanan")
            if jenis not in ("Kiloan", "Satuan"):
                raise ValidasiError("Pilih jenis layanan: Kiloan atau Satuan.")
            harga = angka_bulat(request.form.get("harga_per_kg_atau_pcs"), "Harga")
            hari = angka_bulat(request.form.get("estimasi_hari"), "Estimasi hari")
            if ubah_id:
                toko.ubah_layanan(ubah_id, nama, jenis, harga, hari)
                flash(f"Layanan {nama} diperbarui.", "ok")
            else:
                toko.tambah_layanan(nama, jenis, harga, hari)
                flash(f"Layanan {nama} disimpan.", "ok")
            return redirect(url_for("layanan"))
        except ValidasiError as e:
            flash(str(e), "error")
    edit = toko.cari_layanan(ubah_id) if ubah_id else None
    return render_template("layanan.html", daftar=toko.layanan, edit=edit, isian=isian)


@app.post("/layanan/<int:id_layanan>/hapus")
def layanan_hapus(id_layanan):
    try:
        toko.hapus_layanan(id_layanan)
        flash("Layanan dihapus.", "ok")
    except ValidasiError as e:
        flash(str(e), "error")
    return redirect(url_for("layanan"))


@app.errorhandler(404)
def tidak_ditemukan(_):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
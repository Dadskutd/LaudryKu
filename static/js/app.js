// ---------- Transaksi baru: baris layanan dinamis + total otomatis ----------
(function () {
  const wadah = document.getElementById("baris-wadah");
  const templat = document.getElementById("tpl-baris");
  if (!wadah || !templat) return;

  const BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"];
  const rupiah = (n) => "Rp" + Math.round(n).toLocaleString("id-ID");
  const totalEl = document.getElementById("total");
  const selesaiEl = document.getElementById("selesai");

  function hitung() {
    let total = 0, estimasi = 0;
    wadah.querySelectorAll(".baris-item").forEach(function (baris) {
      const pilih = baris.querySelector("select");
      const jumlah = baris.querySelector("input");
      const opt = pilih.options[pilih.selectedIndex];
      const harga = Number(opt.dataset.harga) || 0;
      const qty = parseFloat(String(jumlah.value).replace(",", ".")) || 0;
      const subtotal = Math.round(harga * qty);

      baris.querySelector(".sub").textContent = rupiah(subtotal);
      baris.querySelector(".satuan").textContent = opt.dataset.satuan || "";
      jumlah.step = opt.dataset.jenis === "Satuan" ? "1" : "0.1";
      jumlah.min = opt.dataset.jenis === "Satuan" ? "1" : "0.1";

      total += subtotal;
      if (qty > 0) estimasi = Math.max(estimasi, Number(opt.dataset.estimasi) || 0);
    });

    totalEl.textContent = rupiah(total);
    if (estimasi > 0) {
      const d = new Date();
      d.setDate(d.getDate() + estimasi);
      selesaiEl.textContent = "Estimasi selesai " + d.getDate() + " " + BULAN[d.getMonth()] + " " + d.getFullYear();
    } else {
      selesaiEl.textContent = "";
    }
  }

  function tambahBaris() {
    wadah.appendChild(templat.content.cloneNode(true));
    hitung();
  }

  wadah.addEventListener("input", hitung);
  wadah.addEventListener("change", hitung);
  wadah.addEventListener("click", function (e) {
    if (!e.target.classList.contains("hapus-baris")) return;
    if (wadah.querySelectorAll(".baris-item").length > 1) {
      e.target.closest(".baris-item").remove();
      hitung();
    }
  });
  document.getElementById("tambah-baris").addEventListener("click", tambahBaris);
  tambahBaris();
})();

// ---------- Konfirmasi sebelum menghapus ----------
document.querySelectorAll("form[data-konfirmasi]").forEach(function (form) {
  form.addEventListener("submit", function (e) {
    if (!window.confirm(form.dataset.konfirmasi)) e.preventDefault();
  });
});

// ---------- Cetak struk ----------
const tombolCetak = document.getElementById("tombol-cetak");
if (tombolCetak) tombolCetak.addEventListener("click", function () { window.print(); });

// ---------- Notifikasi sukses hilang sendiri ----------
document.querySelectorAll(".notif.ok").forEach(function (el) {
  setTimeout(function () { el.remove(); }, 5000);
});
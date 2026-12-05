PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS petugas (
    id_petugas INTEGER PRIMARY KEY AUTOINCREMENT,
    username   TEXT NOT NULL UNIQUE,
    password   TEXT NOT NULL,
    nama       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pelanggan (
    id_pelanggan INTEGER PRIMARY KEY AUTOINCREMENT,
    nama         TEXT NOT NULL,
    no_hp        TEXT NOT NULL,
    alamat       TEXT
);

CREATE TABLE IF NOT EXISTS layanan (
    id_layanan            INTEGER PRIMARY KEY AUTOINCREMENT,
    nama_layanan          TEXT NOT NULL,
    jenis_layanan         TEXT NOT NULL CHECK (jenis_layanan IN ('Kiloan','Satuan','Express')),
    harga_per_kg_atau_pcs INTEGER NOT NULL CHECK (harga_per_kg_atau_pcs > 0),
    estimasi_hari         INTEGER NOT NULL DEFAULT 2
);

CREATE TABLE IF NOT EXISTS transaksi (
    id_transaksi      INTEGER PRIMARY KEY AUTOINCREMENT,
    nota_id           TEXT NOT NULL UNIQUE,
    id_pelanggan      INTEGER NOT NULL REFERENCES pelanggan(id_pelanggan),
    id_petugas        INTEGER NOT NULL REFERENCES petugas(id_petugas),
    tanggal_masuk     TEXT NOT NULL,
    tanggal_selesai   TEXT NOT NULL,
    status_laundry    TEXT NOT NULL DEFAULT 'Baru' CHECK (status_laundry IN ('Baru','Proses','Selesai','Diambil')),
    status_pembayaran TEXT NOT NULL DEFAULT 'Belum Lunas' CHECK (status_pembayaran IN ('Lunas','Belum Lunas')),
    total_biaya       INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS detail_transaksi (
    id_detail         INTEGER PRIMARY KEY AUTOINCREMENT,
    id_transaksi      INTEGER NOT NULL REFERENCES transaksi(id_transaksi) ON DELETE CASCADE,
    id_layanan        INTEGER NOT NULL REFERENCES layanan(id_layanan),
    berat_atau_jumlah REAL NOT NULL CHECK (berat_atau_jumlah > 0),
    subtotal          INTEGER NOT NULL
);

-- Data awal: login admin / password123 dan 5 layanan contoh
INSERT INTO petugas (username, password, nama)
VALUES ('admin', 'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f', 'Administrator');

INSERT INTO layanan (nama_layanan, jenis_layanan, harga_per_kg_atau_pcs, estimasi_hari) VALUES
 ('Cuci + Setrika', 'Kiloan', 7000, 2),
 ('Cuci Kering Lipat', 'Kiloan', 5000, 2),
 ('Cuci Setrika Kilat', 'Express', 12000, 1),
 ('Bedcover', 'Satuan', 30000, 3),
 ('Jas', 'Satuan', 25000, 3);
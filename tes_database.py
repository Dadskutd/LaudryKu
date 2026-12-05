from config.database import db

db.buat_tabel()
print("Tabel berhasil dibuat.\n")

print("Petugas:")
for p in db.ambil("SELECT id_petugas, username, nama FROM petugas"):
    print(" ", p["id_petugas"], p["username"], p["nama"])

print("\nLayanan:")
for l in db.ambil("SELECT nama_layanan, jenis_layanan, harga_per_kg_atau_pcs FROM layanan"):
    print(" ", l["nama_layanan"], "-", l["jenis_layanan"], "-", l["harga_per_kg_atau_pcs"])

nama = [r["name"] for r in db.ambil("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
print("\nSemua tabel:", nama)
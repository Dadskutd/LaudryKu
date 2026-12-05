"""CONFIG - pengaturan umum aplikasi The Laundry."""
import os


class Settings:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    DB_PATH = os.path.join(BASE_DIR, "database", "laundry.db")
    SCHEMA_PATH = os.path.join(BASE_DIR, "database", "schema.sql")

    NAMA_TOKO = "The Laundry"
    ALAMAT_TOKO = "Cirebon"
    KODE_NEGARA = "62"          # untuk nomor WhatsApp
    SECRET_KEY = "ganti-dengan-kunci-rahasia-kamu"
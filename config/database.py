"""CONFIG - kelas Database: koneksi SQLite dan pembuatan tabel."""
import sqlite3

from config.settings import Settings


class Database:
    def __init__(self, db_path=Settings.DB_PATH, schema_path=Settings.SCHEMA_PATH):
        self.__db_path = db_path          # private
        self.__schema_path = schema_path  # private

    def koneksi(self):
        try:
            conn = sqlite3.connect(self.__db_path)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            return conn
        except sqlite3.Error as e:
            raise Exception(f"Database tidak bisa dibuka: {e}")

    def ambil(self, sql, params=()):
        conn = self.koneksi()
        try:
            return conn.execute(sql, params).fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Gagal membaca data: {e}")
        finally:
            conn.close()

    def ambil_satu(self, sql, params=()):
        conn = self.koneksi()
        try:
            return conn.execute(sql, params).fetchone()
        except sqlite3.Error as e:
            raise Exception(f"Gagal membaca data: {e}")
        finally:
            conn.close()

    def jalankan(self, sql, params=()):
        conn = self.koneksi()
        try:
            cur = conn.execute(sql, params)
            conn.commit()
            return cur.lastrowid
        except sqlite3.IntegrityError as e:
            conn.rollback()
            if "FOREIGN KEY" in str(e):
                raise Exception("Data masih dipakai data lain, jadi tidak bisa dihapus.")
            raise Exception("Data sudah ada / tidak valid (contoh: username kembar).")
        except sqlite3.Error as e:
            conn.rollback()
            raise Exception(f"Gagal menyimpan data: {e}")
        finally:
            conn.close()

    def buat_tabel(self):
        conn = self.koneksi()
        try:
            ada = conn.execute("SELECT name FROM sqlite_master WHERE name='petugas'").fetchone()
            if not ada:
                with open(self.__schema_path, encoding="utf-8") as f:
                    conn.executescript(f.read())
        finally:
            conn.close()


# Satu objek bersama untuk semua model: from config.database import db
db = Database()
"""utils untuk mengamankan password."""

import hashlib
import hmac


class Keamanan:

    @staticmethod
    def hash_password(password):
        # Jika ingin menyimpan teks biasa di DB, kembalikan str(password)
        return str(password)

    @staticmethod
    def cocok(password, tersimpan):
        if not tersimpan:
            return False

        teks_input = str(password)
        teks_db = str(tersimpan)

        # 1. Cocokkan langsung sebagai teks biasa (misal: "12345678" atau "kambing bau 45")
        if hmac.compare_digest(teks_input, teks_db):
            return True

        # 2. Jika di DB tersimpan hash SHA-256 (64 karakter hex), cek juga ke hash-nya
        hash_sha256 = hashlib.sha256(teks_input.encode("utf-8")).hexdigest()
        return hmac.compare_digest(hash_sha256, teks_db)
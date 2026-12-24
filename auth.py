"""Dua peran: admin (mengatur key dan ambang) dan user (memakai aplikasi)."""
import hmac


def role_for(typed, user_password, admin_password):
    """Kembali "admin", "user", atau None. Tanpa ADMIN_PASSWORD, APP_PASSWORD berlaku sebagai admin."""
    def same(secret):
        return bool(secret) and hmac.compare_digest(typed.encode(), secret.encode())

    if same(admin_password):
        return "admin"
    if same(user_password):
        return "user" if admin_password else "admin"
    return None

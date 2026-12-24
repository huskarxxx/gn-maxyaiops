#!/usr/bin/env bash
# Jalankan di server. Password diketik sendiri, tidak tampil di layar.
set -euo pipefail
cd "$(dirname "$0")"
ask_password() {  # $1 = nama peran, hasil di $pw
  read -rsp "Password $1 (minimal 10 karakter): " pw; echo
  read -rsp "Ulangi: " pw2; echo
  [ "$pw" = "$pw2" ] || { echo "Tidak sama."; exit 1; }
  [ ${#pw} -ge 10 ] || { echo "Terlalu pendek."; exit 1; }
  case "$pw" in *\'*) echo "Jangan pakai tanda petik tunggal."; exit 1;; esac
}
ask_password admin; admin=$pw
ask_password user; user=$pw
[ "$admin" != "$user" ] || { echo "Password admin dan user harus beda."; exit 1; }
read -rp "Buka ke internet di port 80? (y/N): " open
bind=127.0.0.1:8501; [ "$open" = "y" ] && bind=80
touch .env; chmod 600 .env
{ grep -vE '^(APP_PASSWORD|ADMIN_PASSWORD|BIND)=' .env || true; printf "APP_PASSWORD='%s'\nADMIN_PASSWORD='%s'\nBIND=%s\n" "$user" "$admin" "$bind"; } > .env.new
chmod 600 .env.new; mv .env.new .env
docker compose up -d
echo "Selesai. Aplikasi di: $bind"

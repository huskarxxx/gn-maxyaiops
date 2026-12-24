#!/usr/bin/env bash
# Jalankan di server. Password diketik sendiri, tidak tampil di layar.
set -euo pipefail
cd "$(dirname "$0")"
read -rsp "Password baru (minimal 10 karakter): " pw; echo
read -rsp "Ulangi: " pw2; echo
[ "$pw" = "$pw2" ] || { echo "Tidak sama."; exit 1; }
[ ${#pw} -ge 10 ] || { echo "Terlalu pendek."; exit 1; }
case "$pw" in *\'*) echo "Jangan pakai tanda petik tunggal."; exit 1;; esac
read -rp "Buka ke internet di port 80? (y/N): " open
bind=127.0.0.1:8501; [ "$open" = "y" ] && bind=80
touch .env; chmod 600 .env
{ grep -vE '^(APP_PASSWORD|BIND)=' .env || true; printf "APP_PASSWORD='%s'\nBIND=%s\n" "$pw" "$bind"; } > .env.new
chmod 600 .env.new; mv .env.new .env
docker compose up -d
echo "Selesai. Aplikasi di: $bind"

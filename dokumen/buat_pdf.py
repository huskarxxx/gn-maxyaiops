"""Ubah .md di folder ini menjadi PDF lewat Chrome, plus laporan eksekutif.
Butuh: pip install markdown, dan Google Chrome. Jalankan dari akar project."""
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from clean import load_all  # noqa: E402
from report import build_pdf  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CSS = """@page{size:A4;margin:14mm}body{font:10.5pt/1.45 Helvetica,Arial,sans-serif;color:#141A33;margin:0}
h1{font-size:17pt;margin:0 0 8px;padding-bottom:6px;border-bottom:3px solid #FFB800}
h2{font-size:12.5pt;color:#0044AA;margin:13px 0 5px;break-after:avoid}h3{font-size:11pt;margin:10px 0 4px;break-after:avoid}
table{border-collapse:collapse;width:100%;margin:5px 0;font-size:9pt}th,td{border:1px solid #CBD3E1;padding:3px 6px;text-align:left}
th{background:#F1F4F8}tr{break-inside:avoid}blockquote{margin:4px 0;padding:6px 10px;background:#F1F4F8;border-radius:6px}
p,ul,ol{margin:5px 0}ul{padding-left:20px}"""

for name, file in [("modul", "Modul-Sesi-60-Menit"), ("cheatsheet", "Cheat-Sheet"), ("catatan-proses", "Catatan-Proses")]:
    body = markdown.markdown((HERE / f"{name}.md").read_text(), extensions=["tables"])
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        page = Path(tmp) / "p.html"
        page.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{body}")
        out = HERE / (file + ".pdf")
        out.unlink(missing_ok=True)
        # Profil sementara: tidak bentrok dengan Chrome yang sedang dipakai.
        try:
            subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                            f"--user-data-dir={tmp}/profil", f"--print-to-pdf={out}", page.as_uri()],
                           capture_output=True, timeout=60)
        except subprocess.TimeoutExpired:
            pass  # Chrome kadang tidak menutup diri setelah PDF selesai
        if not out.exists():
            raise SystemExit(f"Gagal membuat {out.name}")

data = HERE.parent / "data"
(HERE / "Laporan-Eksekutif.pdf").write_bytes(
    build_pdf(*load_all(data / "participants_feedback.csv", data / "expenses.csv")))

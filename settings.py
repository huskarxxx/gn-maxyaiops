"""Ambang yang boleh diubah admin. Disimpan di state/settings.json, berlaku untuk semua pengguna."""
import json
import os
from pathlib import Path

import analyze

# nama: (label, bawaan, paling kecil, paling besar)
FIELDS = {
    "ANOMALY_FACTOR": ("Anomali: nominal di atas ... x median", 2, 2, 10),
    "DUPLICATE_DAYS": ("Dugaan duplikat: jarak paling lama (hari)", 7, 1, 60),
}


def _file():
    return Path(os.getenv("STATE_DIR", Path(__file__).parent / "state")) / "settings.json"


def load():
    try:
        saved = json.loads(_file().read_text())
    except (OSError, ValueError):
        saved = {}
    return {name: min(max(int(saved.get(name, default)), low), high)
            for name, (_, default, low, high) in FIELDS.items()}


def save(values):
    path = _file()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({name: int(values[name]) for name in FIELDS}))


def apply():
    for name, value in load().items():
        setattr(analyze, name, value)

"""Tampilan: warna dan font terinspirasi situs MAXY Academy, logo buatan sendiri."""
import base64
from pathlib import Path

import streamlit as st

MARK = Path(__file__).parent / "assets" / "mark.svg"

CSS = """
<style>
.block-container {padding-top:4rem; max-width:1120px}
.brand {display:flex; align-items:center; gap:14px; flex-wrap:wrap; background:#0A1230; border-radius:14px; padding:16px 20px}
.brand img {width:44px; height:44px; flex:none}
.brand h1 {margin:0; padding:0; font-size:1.5rem; line-height:1.2; letter-spacing:-.02em; font-weight:700; color:#FFFFFF}
.brand p {margin:2px 0 0; color:#C3CFEC; font-size:.85rem}
.brand .tag {margin-left:auto; color:#FFB800; font-size:.8rem; font-weight:600}
[data-testid="stMetric"] {background:#F1F4F8; border-radius:12px; padding:14px 18px}
[data-testid="stMetricValue"] {font-variant-numeric:tabular-nums; letter-spacing:-.02em}
.stTabs [data-baseweb="tab"] {padding:8px 4px; font-weight:600}
[data-testid="InputInstructions"] {display:none}
::selection {background:#FFE29A; color:#0A1230}
input, textarea {caret-color:#0057DB}
:focus-visible {outline:2px solid #0057DB; outline-offset:2px}
</style>
"""


def apply():
    st.html(CSS)
    svg = MARK.read_text().replace('fill="#0A1230"', 'fill="#17224A"')
    mark = f'<img alt="" src="data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}">'
    st.html(
        f'<div class="brand">{mark}<div><h1>AI Ops Assistant</h1>'
        "<p>Data training dan pengeluaran: dibersihkan, dihitung, lalu dijelaskan.</p></div>"
        '<span class="tag">Prototipe kandidat, data dummy</span></div>'
    )

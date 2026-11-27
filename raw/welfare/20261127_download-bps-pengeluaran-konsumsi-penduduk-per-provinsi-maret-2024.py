from pathlib import Path

# Locate this script's folder and the repository root two levels up
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

import json
import re
import urllib.request

# Parameters

# BPS WebAPI publication view; the key is read from the git-ignored .env file and never written to disk elsewhere
VIEW = "https://webapi.bps.go.id/v1/api/view/model/publication/lang/ind/domain/0000/id/{pub_id}/key/{key}/"
KEY = re.search(r"^BPS_WEBAPI_KEY=(\w+)$", (ROOT / ".env").read_text(), re.M).group(1)

# Pengeluaran untuk Konsumsi Penduduk Indonesia per Provinsi, Maret 2024 (Susenas March 2024), released 2024-10-18:
# the latest provincial edition, with per capita spending by commodity for the household energy burden
PUB_ID = "dda144ad01aec46898795ccf"
TITLE = "Pengeluaran untuk Konsumsi Penduduk Indonesia per Provinsi, Maret 2024"

OUT = HERE / "20261127_bps-pengeluaran-konsumsi-penduduk-per-provinsi-maret-2024.pdf"

# Functions

def fetch(url, timeout=300):
    """Return the body of a GET request."""
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return response.read()

# Steps

# Look up the publication to get its PDF address, and stop if BPS returns a different title
view = json.loads(fetch(VIEW.format(pub_id=PUB_ID, key=KEY), timeout=90))["data"]
if view["title"].strip() != TITLE:
    raise SystemExit(f"Unexpected publication title: {view['title']!r}")

# Download the PDF as received and check that it is a PDF before saving it
pdf = fetch(view["pdf"])
if not pdf.startswith(b"%PDF"):
    raise SystemExit("The download is not a PDF")
OUT.write_bytes(pdf)
print(f"{OUT.name}: {len(pdf):,} bytes, released {view['rl_date']}")

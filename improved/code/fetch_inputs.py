"""Download every input by script and record address, date and sha256 in inputs/SOURCES.tsv.

The authors' two files are fetched from their repository at a fixed commit. They carry no licence there, so they
are not copied into this repository. Run: python3 code/fetch_inputs.py
"""
import datetime
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
INP = ROOT / "inputs"
COMMIT = "29f74d1d0b7b6bd85a9262507d055902e24c567f"
REPO = f"https://raw.githubusercontent.com/jonathanjadams/rise-of-ai-pricing-theory/{COMMIT}/"
FILES = [
    # name, address, sha256 expected ("" when the source is updated in place)
    ("Moments_for_Model.xlsx", REPO + "Moments_for_Model.xlsx",
     "fa928a4b84587810584ccd2574af6cb5a65a5b4a43509e6f8baaf2da90c4b721"),
    ("ai_pricing_model.m", REPO + "ai_pricing_model.m",
     "7a6c5f2089fa537d1967f1888f728b58f5493619599c7ce885bda8620bf3f4c8"),
    ("epoch_ml_hardware_2024-11-24.csv",
     "https://web.archive.org/web/20241124180654id_/https://epoch.ai/data/epochdb/ml_hardware.csv",
     "6717d7d12bb934c0cfa860d6c3b6b6d4429d2d4e259a50174d4ae605b1387623"),
    ("epoch_ml_hardware_present.csv", "https://epoch.ai/data/ml_hardware.csv", ""),
]
BLS = "https://api.bls.gov/publicAPI/v1/timeseries/data/"


def curl(*args):
    return subprocess.run(["curl", "-sSfL", "--compressed", "--retry", "4", "--retry-delay", "10", "--retry-all-errors",
                           "-m", "120", "-A", "research-script", *args], check=True, capture_output=True).stdout


def main():
    INP.mkdir(exist_ok=True)
    today = datetime.date.today().isoformat()
    rows = []
    for name, url, want in FILES:
        path = INP / name
        if not path.exists():
            path.write_bytes(curl(url))
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if want and got != want:
            sys.exit(f"{name}: sha256 {got}, expected {want}. Delete the file and try again.")
        rows.append((name, url, today, got))
    # Consumer price index, all urban consumers, all items, not seasonally adjusted (at most 10 years a request)
    path = INP / "cpi_u_monthly.csv"
    if not path.exists():
        out = []
        for a, b in ((2008, 2017), (2018, 2023)):
            body = json.dumps({"seriesid": ["CUUR0000SA0"], "startyear": str(a), "endyear": str(b)})
            ans = json.loads(curl("-X", "POST", "-H", "Content-Type: application/json", "-d", body, BLS))
            for d in ans["Results"]["series"][0]["data"]:
                if d["period"] <= "M12":
                    out.append((int(d["year"]), int(d["period"][1:]), d["value"]))
        path.write_text("year,month,cpi_u\n" + "".join(f"{y},{m},{v}\n" for y, m, v in sorted(out)))
    rows.append((path.name, BLS + "CUUR0000SA0 (2008 to 2023)", today, hashlib.sha256(path.read_bytes()).hexdigest()))
    with open(INP / "SOURCES.tsv", "w") as f:
        f.write("file\taddress\tdate\tsha256\n")
        f.writelines("\t".join(r) + "\n" for r in rows)
    print("inputs ready:", ", ".join(r[0] for r in rows))


if __name__ == "__main__":
    main()

"""Build one pack into dist/ and put its entry into index.json.

    python tools/pack.py <pack id> [<pack id> ...]

The zip is reproducible: files in sorted order, a fixed timestamp, no __pycache__ or .pyc, so the same source always
gives the same sha256 on every machine. The manifest sits at the root of the zip.
"""
import datetime
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXED_TIME = (2026, 1, 1, 0, 0, 0)
SKIP_PARTS = {"__pycache__", ".git", ".DS_Store"}


def _yaml(path):
    import yaml  # PyYAML, only needed on the machine that builds the store
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def build(pid):
    src = ROOT / "packs" / pid
    man = _yaml(src / "javis-pack.yaml")
    if man.get("id") != pid:
        raise SystemExit(f"{pid}: manifest id is {man.get('id')!r}")
    version = str(man["version"])
    out = ROOT / "dist" / f"{pid}-{version}.zip"
    files = sorted(p for p in src.rglob("*")
                   if p.is_file() and not (SKIP_PARTS & set(p.parts)) and p.suffix != ".pyc")
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            info = zipfile.ZipInfo(p.relative_to(src).as_posix(), FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, p.read_bytes().replace(b"\r\n", b"\n"))
    data = out.read_bytes()
    tier = "code" if any(p.suffix == ".py" for p in files) else "data"
    for c in (man.get("provides") or {}).get("connectors") or []:
        con = _yaml(src / c)
        if str(con.get("transport") or "").lower() == "stdio" or con.get("command"):
            tier = "code"
    entry = {
        "id": pid,
        "name": man.get("name"),
        "description": man.get("description"),
        "version": version,
        "author": man.get("author"),
        "kind": "connector" if (man.get("provides") or {}).get("connectors") else "tool",
        "category": man.get("category"),
        "category_label": man.get("category_label"),
        "tier": tier,
        "verified": True,
        "updated": datetime.date.today().isoformat(),
        "download": {"url": f"dist/{out.name}", "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)},
        "listing": {"price": {"amount": 0, "currency": "VND", "model": "free"}, "purchase_url": ""},
    }
    return entry


def main(ids):
    idx_path = ROOT / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    packs = {p["id"]: p for p in idx.get("packs", [])}
    for pid in ids:
        e = build(pid)
        packs[pid] = e
        print(f"{pid} {e['version']} {e['tier']} sha256={e['download']['sha256']} size={e['download']['size']}")
    idx["packs"] = sorted(packs.values(), key=lambda p: p["id"])
    idx["updated"] = datetime.date.today().isoformat()
    idx_path.write_bytes((json.dumps(idx, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    main(sys.argv[1:])

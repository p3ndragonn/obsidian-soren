"""Smoke checks for the generated public site."""
import json, re
from pathlib import Path
from urllib.parse import unquote
root=Path(__file__).resolve().parent/"dist"
data=json.loads((root/"index.json").read_text(encoding="utf-8"))
assert data["docs"] and data["gallery"] and data["status"]
assert len({d["id"] for d in data["docs"]})==len(data["docs"])
for d in data["docs"]:
    assert d["section"][:2] not in {"07","17","18","98","99"}
    assert (root/"articles"/(d["id"]+".html")).is_file()
    if d.get("image"): assert (root/unquote(d["image"])).is_file(),d["path"]
for i in data["gallery"]: assert (root/unquote(i["url"])).is_file()
assert data["home"] in {d["id"] for d in data["docs"]}
assert data["portrait"] and (root/unquote(data["portrait"])).is_file()
assert data["enterprise"]["divisions"] and data["accounts"]
for name in ("index.html","style.css","app.js"): assert (root/name).is_file()
print("V1.1 smoke checks passed")

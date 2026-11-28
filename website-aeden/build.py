"""Generate the Aeden site from the canonical Obsidian vault."""
import html, json, re, shutil, hashlib, posixpath
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
VAULT = ROOT.parent / "Mes aventures RPG" / "Aeden"
OUT = ROOT / "dist"
PREFIX = "Mes aventures RPG/Aeden/"
EXCLUDED = {"07", "17", "18", "98", "99"}
IMAGES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif"}
md = MarkdownIt("commonmark", {"html": False, "linkify": False}).enable("table")
def permitted(p):
    return p.parts[0][:2] not in EXCLUDED and not any(x.startswith(".") or x.lower().startswith("modèle") for x in p.parts)
def split_front(s):
    m = re.match(r"\A---\s*\n(.*?)\n---\s*\n", s, re.S)
    return (m.group(1), s[m.end():]) if m else ("", s)
def ident(p):
    return hashlib.sha256(p.encode()).hexdigest()[:20]
def url(p):
    return quote(p, safe="/")
def clean(s):
    return re.sub(r"\s+", " ", s).strip()
assert VAULT.is_dir(), "Aeden vault missing"
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
(OUT/"articles").mkdir()
shutil.copyfile(ROOT/"index.html", OUT/"index.html")
(OUT/".nojekyll").touch()
docs, assets, bodies = {}, {}, {}
for f in sorted(VAULT.rglob("*")):
    if not f.is_file(): continue
    p = f.relative_to(VAULT)
    if not permitted(p): continue
    key = p.as_posix()
    if f.suffix.lower() in IMAGES and p.parts[0].startswith("08"):
        assets[key] = "assets/" + key
        dest = OUT/assets[key]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f,dest)
    elif f.suffix.lower()==".md":
        front, body = split_front(f.read_text(encoding="utf-8-sig"))
        # Do not promote reserved / secret documents into the public interface.
        visibility = re.search(r"(?mi)^visibilite:\s*(.*?)\s*$",front)
        if visibility and re.search(r"fondateur|secret|priv[eé]|mj|r[eé]serv", visibility.group(1), re.I): continue
        title = re.search(r"(?m)^#\s+(.+)$",body)
        section = p.parts[0] if len(p.parts)>1 else "Accueil"
        docs[key] = {"id":ident(key),"title":title.group(1).strip() if title else f.stem,
                     "path":key,"section":section,"group":"/".join(p.parts[1:-1])}
        bodies[key] = body
allpaths = list(docs)+list(assets)
def resolve(raw, current):
    raw=unquote(raw.strip().strip("<>")).replace("\\","/")
    raw=raw.split("#",1)[0]
    if raw.startswith(PREFIX): raw=raw[len(PREFIX):]
    raw=raw.lstrip("/")
    candidates=[raw,posixpath.normpath(posixpath.join(posixpath.dirname(current),raw))]
    for c in candidates:
        for x in (c,c+".md"):
            if x in docs or x in assets: return x
    name=posixpath.basename(raw).casefold()
    matches=[p for p in allpaths if posixpath.basename(p).casefold()==name or posixpath.splitext(posixpath.basename(p))[0].casefold()==name]
    return matches[0] if len(matches)==1 else None
def target(p):
    return "#doc="+docs[p]["id"] if p in docs else url(assets[p])
def prepare(s,current):
    def wiki(m):
        embed, inner = m.groups()
        parts=inner.split("|",1)
        p=resolve(parts[0],current)
        label=parts[-1] if len(parts)>1 else posixpath.basename(parts[0]).removesuffix(".md")
        label=label.replace("[",r"\[").replace("]",r"\]")
        if not p: return label
        image=p in assets and (embed or re.search(r"portrait|illustration",label,re.I))
        return ("!" if image else "")+"["+label+"](<"+target(p)+">)"
    s=re.sub(r"(!?)\[\[([^\]\n]+)\]\]",wiki,s)
    # Convert standard relative Markdown references using the same index.
    def standard(m):
        prefix, raw = m.groups()
        if raw.startswith("#doc=") or raw.startswith("assets/"): return m.group(0)
        if urlsplit(raw).scheme or raw.startswith(("#","//")): return m.group(0)
        p=resolve(raw,current)
        return prefix+"<"+target(p)+">)" if p else m.group(0)
    return re.sub(r"(!?\[[^\]\n]*\]\()<?([^)\n>]+)>?\)",standard,s)
for p,d in docs.items():
    body=prepare(bodies[p],p)
    # Strip Obsidian callout marker while retaining content.
    body=re.sub(r"(?m)^>\s*\[![^\]]+\]\s*","> ",body)
    rendered=md.render(body)
    (OUT/"articles"/(d["id"]+".html")).write_text(rendered,encoding="utf-8")
    d["search"]=clean(re.sub(r"<[^>]+>"," ",rendered))
    d["excerpt"]=d["search"][:200]
statusfile=VAULT/"01 — Personnage principal"/"Données"/"statut.json"
status=json.loads(statusfile.read_text(encoding="utf-8")) if statusfile.exists() else {}
status={k:status.get(k) for k in ("rang_personnel","classe","profession","permanentes","ressources","etat_date")}
gallery=[{"title":Path(k).stem,"path":k,"url":url(v)} for k,v in assets.items()]
payload={"docs":list(docs.values()),"gallery":gallery,"status":status,
         "portrait":next((i["url"] for i in gallery if "Aedan Blackwell" in i["title"] and "Portrait officiel" in i["title"]),""),
         "home":next((d["id"] for p,d in docs.items() if p.endswith("État de reprise actuel.md")),"")}
(OUT/"index.json").write_text(json.dumps(payload,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
print(f"Generated {len(docs)} documents, {len(assets)} images.")

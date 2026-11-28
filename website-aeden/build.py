"""Generate the Aeden site from the canonical Obsidian vault."""
import html, json, re, shutil, hashlib, posixpath, unicodedata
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
for name in ("index.html", "style.css", "app.js"):
    shutil.copyfile(ROOT/name, OUT/name)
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
        section = p.parts[0] if len(p.parts)>1 else "00 — Accueil et reprise"
        docs[key] = {"id":ident(key),"title":title.group(1).strip() if title else f.stem,
                     "path":key,"section":section,"group":"/".join(p.parts[1:-1])}
        bodies[key] = body
        docs[key]["type"] = (re.search(r"(?mi)^type:\s*(\S+)",front) or ["",""])[1]
        for field,outkey in (("date_univers","date_univers"),("statut_documentaire","doc_status"),("version","doc_version"),("id","canonical_id")):
            val=re.search(r"(?mi)^"+field+r":\s*([^\n]+)",front)
            if val:
                value=val.group(1).strip().strip('"').strip("'")
                if value and value.lower()!="null": docs[key][outkey]=value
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
    d["search"]=html.unescape(clean(re.sub(r"<[^>]+>"," ",rendered)))
    d["excerpt"]=d["search"][:180]
    plain = bodies[p].replace("**","").replace("__","")
    rank = re.search(r"(?i)\brang personnel(?: indicatif)?\s*:?\s*(SSS|SS|S|A|B|C|D|E|F)\b",plain)
    rarity = re.search(r"(?i)\brareté\s*:\s*(SSS|SS|S|A|B|C|D|E|F)\b",plain)
    d["rank"] = rank.group(1).upper() if rank else None
    d["rarity"] = rarity.group(1).upper() if rarity else None
    identity = re.search(r"(?ims)^##\s+(?:\d+\s*[—–-]\s*)?Identité générale\s*\n(.*?)(?=^##\s|\Z)",plain)
    if identity:
        d["summary"] = clean(re.sub(r"\[\[([^\]]+)\]\]",lambda m:m.group(1).split("|")[-1],identity.group(1)))[:220]
    else: d["summary"] = d["excerpt"]
    # Prefer explicit images from the document; only use the official matching portrait as fallback.
    refs = re.findall(r'<img[^>]+src="([^"]+)"',rendered)
    d["image"] = next((html.unescape(x) for x in refs if x.startswith("assets/")),None)
    if not d["image"]:
        stem=Path(p).stem
        exact=next((v for k,v in assets.items() if Path(k).stem==stem or Path(k).stem==stem+" — Portrait officiel" or Path(k).stem==stem+" — Illustration officielle"),None)
        if exact: d["image"]=url(exact)
    # UI metadata uses explicit document labels; never infer unknown ranks or portraits.
    d["name"] = Path(p).stem if d["type"] in ("personnage","familier") or d["group"] in ("Personnages","Familiers") else d["title"]
    if d["group"] == "Familiers" and d["name"] == "ORION": d["name"]="ORION"
    d["race"] = None
    d["role"] = None
    d["family"] = d["group"]=="Personnages" and d["name"] in ("Victor Blackwell","Elena Blackwell","Alyssa Blackwell")
    d["card_summary"] = None
    if d["group"] in ("Personnages","Familiers"):
        source=identity.group(1) if identity else plain
        race=re.search(r"(?im)\bRace(?: et sous-race)?\s*:\s*([^;\n.]+)",source)
        role=re.search(r"(?im)\b(?:Titre social|Fonction|Rôle)\s*:\s*([^;\n.]+)",source)
        if race: d["race"]=clean(race.group(1))[:70]
        if role: d["role"]=clean(role.group(1))[:90]
        if not d["rank"]:
            rr=re.search(r"(?i)\brang\s*:?\s*(SSS|SS|S|A|B|C|D|E|F)\b",plain)
            if rr and d["group"]=="Personnages": d["rank"]=rr.group(1).upper()
        if d["group"]=="Familiers": d["card_summary"]="Compagnon — consulter la fiche pour les détails."
        elif not (d["race"] or d["role"]):
            lines=[clean(x.strip("- ")) for x in source.splitlines() if x.strip() and not x.startswith("#") and not x.startswith(">") and not x.startswith("!")]
            d["card_summary"]=next((x[:105] for x in lines if not x.startswith(("Nom :", "Portrait","|"))),None)
    elif d["group"] in ("Objets","Artefacts","Possessions"):
        prop=re.search(r"(?im)^(?:Propriétés et limites validées|Propriétés|Description|Effets)\s*:\s*([^\n]+)",plain)
        if prop: d["card_summary"]=clean(prop.group(1))[:140]
    d["day"] = int(re.match(r"Jour (\d+)",Path(p).stem).group(1)) if re.match(r"Jour (\d+)",Path(p).stem) else None
statusfile=VAULT/"01 — Personnage principal"/"Données"/"statut.json"
status=json.loads(statusfile.read_text(encoding="utf-8")) if statusfile.exists() else {}
status={k:status.get(k) for k in ("rang_personnel","classe","profession","permanentes","ressources","etat_date")}
gallery=[{"title":Path(k).stem,"path":k,"url":url(v)} for k,v in assets.items()]
def read_data(path):
    p=VAULT/path
    return json.loads(p.read_text(encoding="utf-8-sig")) if p.is_file() else {}
def doc_id(raw):
    p=resolve(raw,"README.md")
    return docs[p]["id"] if p in docs else None
def asset_url(raw):
    p=resolve(raw,"README.md")
    return url(assets[p]) if p in assets else None
finance=read_data("05 — Inventaire et finances/Données/finances.json")
accounts=[{k:a.get(k) for k in ("id","titulaire","nature","devise","solde_actuel","date_univers")} for a in finance.get("comptes",[])]
transactions=[{k:t.get(k) for k in ("id","heure","montant","libelle","date_univers","compte_id","statut","ordre")} for t in finance.get("transactions",[]) if t.get("branche")=="principale" and t.get("statut")=="effectue"]
company=read_data("06 — Quêtes et projets/Entreprise/Arche Industries/Données/entreprise.json")
enterprise={k:company.get(k) for k in ("id","nom","statut","forme","president","date_creation","heure_immatriculation","capital_P","capital_libere_P","tresorerie_P","dette_P","chiffre_affaires_P","associes_confirmes","salaries_confirmes","participation_fondateur_pct","actions","compte_id","domicile","siege_futur","proprietaire_kharvoss","loyer_P","banque","activites","installations","actifs_achetes")}
enterprise["logo"]=asset_url(company.get("logo_original") or company.get("logo") or "")
enterprise["links"]={k:doc_id(v) for k,v in company.get("liens",{}).items() if doc_id(v)}
enterprise["divisions"]=[{"nom":d.get("nom"),"activite":d.get("activite"),"budget":d.get("budget_affecte_P"),"personnel":d.get("personnel_affecte"),"logo":asset_url(d.get("logo") or ""),"doc":doc_id(d.get("fiche") or "")} for d in company.get("divisions",[])]
enterprise["partenariats"]=[{k:p.get(k) for k in ("partenaire","statut","duree_j","expertises_dues","expertises_realisees","remuneration_P")} for p in company.get("partenariats",[])]
# Separate author-reference dataset: only species profiles, never other reserved sections.
# The source repository is public; this mode is explicitly marked as containing spoilers.
species=[]
for f in sorted((VAULT/"09 — Bestiaire").rglob("*.md")):
    front,body=split_front(f.read_text(encoding="utf-8-sig"))
    typ=re.search(r"(?mi)^type:\s*(animal|monstre)\s*$",front)
    if not typ: continue
    p=f.relative_to(VAULT).as_posix()
    vis=re.search(r"(?mi)^visibilite:\s*(.*?)\s*$",front)
    visibility=vis.group(1).strip() if vis else ""
    title=re.search(r"(?m)^#\s+(.+)$",body)
    name=title.group(1).strip() if title else f.stem
    def plain_text(s):
        s=re.sub(r"\[\[([^\]]+)\]\]",lambda m:m.group(1).split("|")[-1].rsplit("/",1)[-1].removesuffix(".md"),s)
        return clean(s.replace("**","").replace("__",""))
    fields={}
    for line in body.splitlines():
        for label,value in re.findall(r"\*\*([^*\n]+?)\s*:\*\*\s*(.*?)(?=;\s*\*\*|$)",line):
            fields[clean(label)]=plain_text(value).rstrip("; ")
    stats={}
    rows=[x for x in body.splitlines() if x.strip().startswith("|")]
    for i,line in enumerate(rows[:-2]):
        headers=[x.strip() for x in line.strip().strip("|").split("|")]
        if headers[:6]==["FOR","VIT","END","AGI","SAG","PER"]:
            vals=[x.strip() for x in rows[i+2].strip().strip("|").split("|")]
            if len(vals)==len(headers):
                stats=dict(zip(headers,[int(x) if x.isdigit() else x for x in vals]))
            break
    rankmatch=re.search(r"(?i)\brang(?: personnel)?(?: indicatif)?\s*:?\s*(SSS|SS|S|A|B|C|D|E|F)\b",plain_text(body))
    rankval=rankmatch.group(1).upper() if rankmatch else None
    im=next((url(v) for k,v in assets.items() if "/Créatures/" in k and "/Variantes approuvées/" not in k and Path(k).stem==f.stem),None)
    note=re.search(r"(?m)^>\s*(.+)$",body)
    article_id="species-"+ident(p)
    # Same already-exposed species scope; no additional reserved document classes.
    if visibility.casefold() not in ("fondateur","joueur",""): continue
    full=md.render(prepare(body,p))
    (OUT/"articles"/(article_id+".html")).write_text(full,encoding="utf-8")
    document_status=re.search(r"(?mi)^statut_documentaire:\s*([^\n]+)",front)
    species.append({"article_id":article_id,"doc_status":document_status.group(1).strip() if document_status else None,"key":"species-"+ident(p),"name":name,"category":"Animal" if typ.group(1)=="animal" else "Monstre","rank":rankval,"image":im,"visibility":visibility,"fields":fields,"stats":stats,"note":plain_text(note.group(1)) if note else None,"source":"https://github.com/p3ndragonn/obsidian-soren/blob/main/"+url(PREFIX+p)})
(OUT/"founder-bestiary.json").write_text(json.dumps(species,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
# Progression rule explicitly documented in Classe et Profession.md; do not estimate missing XP.
for voie in ("classe","profession"):
    v=status.get(voie)
    if isinstance(v,dict) and isinstance(v.get("niveau"),int) and 1<=v["niveau"]<100:
        n=v["niveau"]
        v["exp_requise"]=100+20*(n-1)+2*(n-1)**2
# Inventory presentation: preserve historical rows, and extract only explicit latest confirmations.
inv_prefix="05 — Inventaire et finances/"
def body_for(name):
    return bodies.get(inv_prefix+name,"")
def latest_section(body):
    headings=list(re.finditer(r"(?m)^##\s+(.+)$",body))
    if not headings: return "", ""
    h=headings[-1]
    content=body[h.end():].strip()
    content=re.sub(r"\[\[([^\]]+)\]\]",lambda m:m.group(1).split("|")[-1].rsplit("/",1)[-1].removesuffix(".md"),content)
    return h.group(1), clean(content.replace("**",""))
def parse_table(body):
    out=[]
    for line in body.splitlines():
        if not line.startswith("|"): continue
        # Protect pipes in Obsidian aliases.
        raw=re.sub(r"\[\[([^\]]+)\]\]",lambda m:m.group(0).replace("|","\x1f"),line)
        cells=[x.strip().replace("\x1f","|") for x in raw.strip().strip("|").split("|")]
        out.append(cells)
    return out
def linked_name(cell):
    m=re.search(r"\[\[([^\]]+)\]\]",cell)
    if not m: return cell,None
    target=m.group(1).split("|",1)
    return target[-1].rsplit("/",1)[-1].removesuffix(".md"),doc_id(target[0])
def inv_category(name):
    t=name.casefold()
    if re.search(r"potion|ration|premiers soins",t): return "Consommables"
    if re.search(r"cristaux|métaux|composants",t): return "Ressources"
    if re.search(r"installations|mobilier|moto",t): return "Biens et installations"
    if re.search(r"terminal|trousse|gourde|lampe",t): return "Outils"
    return "Équipement"
inv_body=body_for("Inventaire actuel.md")
eq_body=body_for("Équipement porté.md")
initial=[]
for row in parse_table(inv_body):
    if len(row)!=7 or not row[0].startswith("OBJ-"): continue
    name,id_=linked_name(row[1])
    initial.append({"id":row[0],"name":name,"doc":id_,"quantity":row[2],"owner":row[3],"location":row[4],"note":"État initial : "+row[5],"category":inv_category(name)})
equipment=[]
for row in parse_table(eq_body):
    if len(row)!=5 or "[[" not in row[1]: continue
    name,id_=linked_name(row[1])
    slot=next((label for pattern,label in [("vesperyx","Arme"),("tenue","Torse"),("ceinture","Ceinture"),("brassards","Bras"),("bottes","Pieds"),("bracelet","Poignet")] if pattern in name.casefold()),row[0])
    equipment.append({"slot":slot,"name":name,"doc":id_,"bonus":row[2],"reference_state":row[3]})
latest_heading,latest_text=latest_section(inv_body)
eq_heading,eq_text=latest_section(eq_body)
confirmed=[]
match=re.search(r"(\d+)\s*HP\s*/\s*(\d+)\s*MP\s*/\s*(\d+)\s*EP\s*,\s*(\d+)\s*soins\s*,\s*(\d+)\s*rations\s+inchang",latest_text,re.I)
if match:
    for objid,qty in zip(["OBJ-AED-010","OBJ-AED-011","OBJ-AED-012","OBJ-AED-013","OBJ-AED-014"],match.groups()):
        item=next((x for x in initial if x["id"]==objid),None)
        if item: confirmed.append({**item,"quantity":qty,"location":None,"note":"Confirmé par le dernier bilan : "+latest_heading})
logistics=read_data(inv_prefix+"Données/etat-logistique-kharvoss.json")
snapkeys=sorted((k for k in logistics if re.fullmatch(r"etat_j\d+",k)),key=lambda k:int(k[6:]))
snapshot=logistics.get(snapkeys[-1],{}) if snapkeys else {}
bracelet=body_for("Objets/Bracelet dimensionnel.md")
cap=re.search(r"Capacité\s+(\d+(?:[,.]\d+)?)\s*m³",bracelet,re.I)
inventory={"register":doc_id(inv_prefix+"Inventaire actuel.md"),"equipment_doc":doc_id(inv_prefix+"Équipement porté.md"),"heritage_doc":doc_id(inv_prefix+"Possessions/Patrimoine personnel d’Aedan.md"),"recovery_doc":doc_id(inv_prefix+"Registre des récupérations de Kharvoss.md"),"bracelet_doc":doc_id(inv_prefix+"Objets/Bracelet dimensionnel.md"),"bracelet_capacity":float(cap.group(1).replace(",",".")) if cap else None,"initial":initial,"equipment":equipment,"latest_heading":latest_heading,"latest_text":latest_text,"equipment_latest":eq_text,"confirmed_consumables":confirmed,"logistics":{"snapshot":snapshot,"module":logistics.get("module",{}),"previous":logistics.get("etat_j7",{})}}

# Atlas coordinates use the explicitly validated 360 x 420 schematic frame.
atlas_path="04 — Monde et lieux/Cartes/Carte schématique des 24 cités.md"
atlas_points=[]
for row in parse_table(bodies.get(atlas_path,"")):
    if len(row)!=5 or not row[3].isdigit() or not row[4].isdigit(): continue
    name, id_=linked_name(row[1])
    if not id_: continue
    x,y=int(row[3]),int(row[4])
    if not (0<=x<=360 and 0<=y<=420): continue
    atlas_points.append({"name":name,"kingdom":row[0],"location":row[2],"x":x,"y":y,"doc":id_,"capital":name in ("Auréval","Néopolis","Astréval")})
atlas={"points":atlas_points,"width":360,"height":420,"source":doc_id(atlas_path)}

payload={"atlas":atlas,"inventory":inventory,"docs":list(docs.values()),"gallery":gallery,"status":status,"accounts":accounts,"transactions":transactions,"enterprise":enterprise,
         "portrait":next((i["url"] for i in gallery if "Aedan Blackwell" in i["title"] and "Portrait officiel" in i["title"]),""),
         "home":next((d["id"] for p,d in docs.items() if p.endswith("État de reprise actuel.md")),"")}
(OUT/"index.json").write_text(json.dumps(payload,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
# Atomic application shell: inline its data, and give changed resources immutable names.
serialized=json.dumps(payload,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
version=hashlib.sha256(serialized.encode()+(OUT/"founder-bestiary.json").read_bytes()+b"".join(hashlib.sha256(p.read_bytes()).digest() for p in sorted((OUT/"articles").glob("*.html")))).hexdigest()[:12]
page=(ROOT/"index.html").read_text(encoding="utf-8")
for name in ("style.css","app.js"):
    content=(ROOT/name).read_bytes()
    tag=hashlib.sha256(content).hexdigest()[:12]
    stem,ext=name.rsplit(".",1)
    hashed=f"{stem}.{tag}.{ext}"
    (OUT/hashed).write_bytes(content)
    page=page.replace(f'"{name}"',f'"{hashed}"')
page=page.replace("<!-- AEDEN_DATA -->", '<script type="application/json" id="site-data">'+serialized+'</script>')
page=page.replace("<!-- AEDEN_BUILD -->", '<meta name="aeden-build" content="'+version+'">')
(OUT/"index.html").write_text(page,encoding="utf-8")
print(f"Generated {len(docs)} documents, {len(assets)} images.")

import csv, json, os, sys
ROOT = sys.argv[1]
def local(u):
    if not u or "/media/" not in u: return None
    p = "media/" + u.split("/media/", 1)[1].split("?")[0]
    return p if os.path.exists(os.path.join(ROOT, p)) else None
designs = []
for r in csv.DictReader(open(os.path.join(ROOT, "output/designs.csv"))):
    cat = [c.strip() for c in (r["category"] or "").split(">") if c.strip()]
    m, t = local(r["media_url"]), local(r["thumbnail"])
    if not (m or t): continue
    designs.append(dict(t=r["title"], d=r["description"], s=cat[0] if cat else "Other", c=cat[-1] if len(cat) > 1 else "",
        cr=r["creator"], cu=r["creator_url"], src=r["source"], u=r["url"], k=r["keywords"],
        m=m, th=t, v=bool(m and m.endswith((".mp4", ".webm"))), dt=(r["published"] or "")[:10]))
apps = {}
for r in csv.DictReader(open(os.path.join(ROOT, "output/apps.csv"))):
    apps[r["url"]] = dict(n=r["name"], d=r["description"], u=r["url"], sc=[])
for r in csv.DictReader(open(os.path.join(ROOT, "output/app_screens.csv"))):
    p = local(r["image_url"])
    if p and r["app_url"] in apps: apps[r["app_url"]]["sc"].append(dict(c=r["caption"], m=p))
apps = [a for a in apps.values() if a["sc"]]
designs.sort(key=lambda x: x["dt"], reverse=True)
os.makedirs(os.path.join(ROOT, "gallery"), exist_ok=True)
json.dump(dict(designs=designs, apps=apps), open(os.path.join(ROOT, "gallery/data.json"), "w"), ensure_ascii=False, separators=(",", ":"))
from collections import Counter
print(len(designs), "designs;", len(apps), "apps;", sum(len(a["sc"]) for a in apps), "screens")
print(Counter(d["s"] for d in designs).most_common())

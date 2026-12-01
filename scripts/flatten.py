import json, csv, sys, os
OUT = sys.argv[1]
def graph(r):
    for d in r.get("jsonld") or []:
        for g in d.get("@graph", [d]): yield g
def crumbs(r):
    for g in graph(r):
        if g.get("@type") == "BreadcrumbList":
            return " > ".join(i["name"] for i in g["itemListElement"][1:-1])
    return ""
designs, apps, screens, hubs = [], [], [], []
for l in open(os.path.join(OUT, "pages.jsonl")):
    r = json.loads(l); u = r["url"]
    if "/d/" in u:
        main = next((g for g in graph(r) if g.get("@type") in ("VideoObject","ImageObject","CreativeWork","WebPage")), {})
        cr = main.get("creator") or {}
        designs.append(dict(url=u, status=r["status"], title=main.get("name") or r.get("h1"), page_title=r.get("title"),
            description=main.get("description") or r.get("description"), category=crumbs(r), type=main.get("@type"),
            creator=cr.get("name") if isinstance(cr, dict) else str(cr), creator_url=cr.get("url") if isinstance(cr, dict) else "",
            source=main.get("isBasedOn"), keywords=main.get("keywords"), media_url=main.get("contentUrl"),
            thumbnail=main.get("thumbnailUrl") or r.get("og_image"), width=main.get("width"), height=main.get("height"),
            duration=main.get("duration"), published=main.get("datePublished") or main.get("uploadDate")))
    elif "/apps/" in u and "?" not in u:
        cp = next((g for g in graph(r) if g.get("@type") == "CollectionPage"), {})
        items = (cp.get("mainEntity") or {}).get("itemListElement", [])
        apps.append(dict(url=u, status=r["status"], name=cp.get("name") or r.get("h1"), page_title=r.get("title"),
            description=r.get("description"), og_image=r.get("og_image"), sample_screens=len(items)))
        for i in items:
            it = i.get("item", {})
            screens.append(dict(app=cp.get("name"), app_url=u, position=i.get("position"), caption=it.get("caption") or it.get("name"), image_url=it.get("contentUrl")))
    else:
        cp = next((g for g in graph(r) if g.get("@type") == "CollectionPage"), {})
        hubs.append(dict(url=u, status=r["status"], name=cp.get("name") or r.get("h1"), page_title=r.get("title"),
            description=r.get("description"), breadcrumb=crumbs(r),
            listed_items=" | ".join(i.get("url") or "" for i in (cp.get("mainEntity") or {}).get("itemListElement", []))))
for name, rows in [("designs", designs), ("apps", apps), ("app_screens", screens), ("hubs", hubs)]:
    if not rows: continue
    with open(os.path.join(OUT, f"{name}.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(name, len(rows))

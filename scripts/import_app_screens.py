"""Rewrites output/app_screens.csv from the per-app screen lists.

The public app pages only list the first 20 screens. scripts/crawl_app_screens.py
fetches the full lists while signed in and saves one file per app in
output/app_screens/<slug>.json. This turns them into the CSV the other build
scripts read, using the full-size image when there is one (fetched, or already on disk
from the public pages) and the 480px one otherwise. Apps with no file keep their public first-20 rows.

Usage: python3 scripts/import_app_screens.py
Then:  python3 scripts/download_media.py output/app_screens.csv media
"""
import csv, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
SITE = "https://pixlpin.com/"

apps = {r["url"].rstrip("/").split("/")[-1]: r for r in csv.DictReader(open(P("output/apps.csv")))}
old = list(csv.DictReader(open(P("output/app_screens.csv"))))

def have_large(small):
    """A full-size copy already on disk (the public first 20), if any."""
    folder, name = os.path.split(small)
    key = name.split("-sm-")[0] + "-lg-"
    if os.path.isdir(P(folder)):
        for f in os.listdir(P(folder)):
            if f.startswith(key):
                return folder + "/" + f
    return None

rows, missing = [], []
for slug, app in apps.items():
    f = P("output/app_screens", slug + ".json")
    if not os.path.exists(f):
        missing.append(slug)
        rows += [r for r in old if r["app_url"].rstrip("/").split("/")[-1] == slug]
        continue
    for s in json.load(open(f))["screens"]:
        rows.append({"app": app["name"], "app_url": app["url"], "position": s["position"],
                     "caption": s["caption"], "image_url": SITE + (s["large"] or have_large(s["small"]) or s["small"])})

with open(P("output/app_screens.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["app", "app_url", "position", "caption", "image_url"])
    w.writeheader()
    w.writerows(rows)
print(f"{len(rows)} screens; {len(apps) - len(missing)} apps from full lists, {len(missing)} kept at 20: {missing}")

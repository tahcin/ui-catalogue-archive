import re, json, sys, time, html, os, threading, urllib.request
from concurrent.futures import ThreadPoolExecutor
RAW, OUT = sys.argv[1], sys.argv[2]
UA = "Mozilla/5.0 (Macintosh) pixlpin-metadata-crawler"
urls = []
for f in sorted(os.listdir(RAW)):
    if f.startswith("sm_"):
        urls += re.findall(r"<loc>([^<]+)</loc>", open(os.path.join(RAW, f)).read())
urls = list(dict.fromkeys(html.unescape(u) for u in urls))
out_path = os.path.join(OUT, "pages.jsonl")
done = set()
if os.path.exists(out_path):
    for l in open(out_path):
        try: done.add(json.loads(l)["url"])
        except: pass
todo = [u for u in urls if u not in done]
print(f"total {len(urls)}, done {len(done)}, todo {len(todo)}", flush=True)
lock = threading.Lock(); fout = open(out_path, "a"); n = [0]

def meta(s, prop):
    m = re.search(r'<meta (?:name|property)="%s" content="([^"]*)"' % re.escape(prop), s)
    return html.unescape(m.group(1)) if m else None

def fetch(u):
    for attempt in range(4):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504): time.sleep(5 * (attempt + 1)); continue
            return e.code, ""
        except Exception:
            time.sleep(3 * (attempt + 1))
    return 0, ""

def work(u):
    time.sleep(0.3)
    code, s = fetch(u)
    rec = {"url": u, "status": code}
    if s:
        t = re.search(r"<title>(.*?)</title>", s, re.S)
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
        can = re.search(r'<link rel="canonical" href="([^"]*)"', s)
        ld = []
        for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
            try: ld.append(json.loads(j))
            except: pass
        rec.update(title=html.unescape(t.group(1)) if t else None,
                   h1=html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else None,
                   description=meta(s, "description"), og_image=meta(s, "og:image"),
                   canonical=can.group(1) if can else None, jsonld=ld)
    with lock:
        fout.write(json.dumps(rec, ensure_ascii=False) + "\n"); fout.flush()
        n[0] += 1
        if n[0] % 200 == 0: print(f"{n[0]}/{len(todo)}", flush=True)

with ThreadPoolExecutor(4) as ex: list(ex.map(work, todo))
print("finished", flush=True)

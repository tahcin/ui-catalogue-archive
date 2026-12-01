import json, re, os, sys, time, threading, urllib.request
from concurrent.futures import ThreadPoolExecutor
PAGES, DEST = sys.argv[1], sys.argv[2]
UA = "Mozilla/5.0 (Macintosh) pixlpin-metadata-crawler"
urls = set()
for l in open(PAGES):
    urls.update(re.findall(r'https://pixlpin\.com/media/[^"\s\\]+', l))
urls = sorted(urls)
print(f"{len(urls)} media files", flush=True)
lock = threading.Lock(); n = [0, 0, 0]  # done, bytes, failed
fail = open(os.path.join(DEST, "failed.txt"), "a")
def work(u):
    path = os.path.join(DEST, u.split("/media/", 1)[1].split("?")[0])
    if os.path.exists(path) and os.path.getsize(path) > 0:
        with lock: n[0] += 1
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for attempt in range(4):
        try:
            time.sleep(0.2)
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=120) as r:
                data = r.read()
            with open(path + ".part", "wb") as f: f.write(data)
            os.replace(path + ".part", path)
            with lock:
                n[0] += 1; n[1] += len(data)
                if n[0] % 500 == 0: print(f"{n[0]}/{len(urls)} files, {n[1]/1e9:.2f} GB new", flush=True)
            return
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504): break
            time.sleep(5 * (attempt + 1))
        except Exception:
            time.sleep(3 * (attempt + 1))
    with lock: n[2] += 1; fail.write(u + "\n"); fail.flush()
with ThreadPoolExecutor(4) as ex: list(ex.map(work, urls))
print(f"finished: {n[0]} ok, {n[2]} failed, {n[1]/1e9:.2f} GB new", flush=True)

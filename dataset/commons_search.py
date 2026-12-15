"""Download review candidates only. No automatic assignment of labels or splits."""
import concurrent.futures
import html
import io
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urlencode
from PIL import Image, ImageOps, ImageDraw

CACHE = Path(".npm-cache/commons-review")
CACHE.mkdir(parents=True, exist_ok=True)
QUERIES = ["Coaxial power connectors", "USB Mini-B plugs", "USB 2 Micro-B plugs",
           "USB Type-A plugs", "USB Type-C plugs", "Lightning connectors", "MagSafe",
           "?Apple Watch magnetic charger", "?Garmin charging cable", "?Xiaomi Mi Band charger",
           "?Philips shaver charger", "?MagSafe 3 connector", "?Mini USB plug",
           "?USB-C plug", "?Lightning cable connector", "?charger Apple watch cable",
           "HDMI plugs", "Phone connectors", "Computer mice", "Bananas",
           "USB Type-C connectors", "Lightning (connector)", "Apple Inc. chargers",
           "USB 2 Type-A plugs", "MagSafe connectors", "Apple Watch chargers"]

def download(url):
    if not url.startswith(("https://upload.wikimedia.org/", "https://commons.wikimedia.org/", "https://thumb.wikimedia.org/")):
        raise ValueError(url)
    return subprocess.check_output(["curl.exe","-fsL","--max-time","18","--max-filesize","15000000",
                                    "--proto","=https","-A","ConnectorLens/1.0 (educational dataset review)",url],
                                   stderr=subprocess.DEVNULL)

def search(index):
    term = QUERIES[index]
    query = dict(action="query", prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=800, format="json")
    if term.startswith("?"):
        query.update(generator="search", gsrsearch=term[1:], gsrnamespace=6, gsrlimit=24 if index<16 else 5)
    else:
        query.update(generator="categorymembers", gcmtitle="Category:"+term, gcmtype="file", gcmlimit=50)
    dest = CACHE / f"query-{index}.json"
    if not dest.exists() or "error" in json.loads(dest.read_bytes()):
        dest.write_bytes(download("https://commons.wikimedia.org/w/api.php?"+urlencode(query)))
    return json.loads(dest.read_bytes()).get("query",{}).get("pages",{}).values()

def fetch(item):
    key, meta = item
    path = CACHE / f"{key}.jpg"
    if path.exists():
        return
    try:
        try:
            im = Image.open(io.BytesIO(download(meta["thumb"])))
        except (OSError,subprocess.SubprocessError):
            im = Image.open(io.BytesIO(download(meta["url"])))
        if im.width*im.height > 24000000 or min(im.size)<150:
            return
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((1000,1000))
        im.save(path,quality=93)
    except (OSError, ValueError, subprocess.SubprocessError):
        return

def main():
    seen=set()
    for i,term in enumerate(QUERIES):
        try:
            pages=search(i)
        except (ValueError,subprocess.SubprocessError):
            print("Unavailable",term)
            continue
        items={}
        for page in pages:
            info=page.get("imageinfo",[{}])[0]
            src=info.get("url","").split("?")[0]
            if src in seen or not src.lower().endswith((".jpg",".jpeg",".png",".webp")):
                continue
            seen.add(src)
            def field(k):
                return html.unescape(re.sub("<[^>]+>","",info.get("extmetadata",{}).get(k,{}).get("value",""))).strip()
            license_name=field("LicenseShortName")
            if not re.fullmatch(r"CC (?:BY|BY-SA) [1-4]\.0|CC0|Public domain",license_name):
                continue
            items[str(page["pageid"])]=dict(source=info["descriptionurl"],url=src,thumb=info.get("thumburl",src).split("?")[0],
                author=field("Artist"),license=license_name,terms=field("LicenseUrl"))
        (CACHE/f"items-{i}.json").write_text(json.dumps(items),encoding="utf8")
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            list(pool.map(fetch,items.items()))
        print(i,len(items),flush=True)
    ids=[p.stem for p in CACHE.glob("[0-9]*.jpg")]
    for start in range(0,len(ids),100):
        sheet=Image.new("RGB",(1000,900),"white")
        for n,key in enumerate(ids[start:start+100]):
            im=Image.open(CACHE/f"{key}.jpg")
            im.thumbnail((98,74))
            x,y=n%10*100,n//10*90
            sheet.paste(im,(x,y))
            ImageDraw.Draw(sheet).text((x,y+74),key,fill="black")
        sheet.save(CACHE/f"sheet-{start}.jpg")

if __name__=="__main__":
    main()

#!/usr/bin/env python3
"""يبني data/catalog.json من مصادر مسموح إعادة توزيعها فقط.
archive.org: ملكية عامة أو ترخيص مفتوح صريح (PD Mark, CC0, CC BY, CC BY-SA, GFDL).
iptv-org: قنوات FTA من قائمة سماح صريحة فقط (منع افتراضي).
"""
import json, re, sys, time, urllib.parse, urllib.request

UA = "ecod-media-sync/1.0 (+static site)"
OPEN = ("publicdomain/mark", "publicdomain/zero", "licenses/by/", "licenses/by-sa/", "gnu.org/licenses/fdl")

FTA_ALLOW = ["BBCNews.uk","DW.de","France24.fr","EuronewsEnglish.fr","AlJazeera.qa","AlJazeeraMubasher.qa",
  "TRTWorld.tr","TRTArabi.tr","NHKWorldJapan.jp","SkyNews.uk","SkyNewsArabia.ae","ABCNews.au","CGTN.cn",
  "AlArabiyaEnglish.sa","AlHadath.sa","AlEkhbariya.sa","PBS.us","SVT1.se","SVT2.se","NRK1.no","ZDF.de",
  "arte.de","Rai1.it","TVEInternacionalEurope.es","Kan11.il","SBC.sa","AlSaudiya.sa","JordanTV.jo",
  "BahrainInternational.bh","AlAoula.ma","2MMonde.ma","ERTU1.eg","ERTU2.eg","NileNews.eg","NileTVInternational.eg"]

def get_json(url, tries=3):
    for i in range(tries):
        try:
            r = urllib.request.Request(url, headers={"user-agent": UA, "accept": "application/json"})
            with urllib.request.urlopen(r, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8", "replace"))
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(2)

def open_license(lic):
    u = str(lic or "").lower()
    return any(k in u for k in OPEN)

def one(v):
    return v[0] if isinstance(v, list) and v else (v or "")

BLOCK = ("nudist","nude","naked","erotic","adult film","xxx","sexploitation","porno","playboy","striptease","lingerie")

def blocked(title):
    t = str(title or "").lower()
    return any(b in t for b in BLOCK)

def clean(t, n=600):
    t = re.sub(r"<[^>]*>", " ", str(t or ""))
    return re.sub(r"\s+", " ", t).strip()[:n]

def archive_items(collection, rows, pages=3):
    out = []
    seen = set()
    for page in range(1, pages + 1):
        q = "collection:%s AND mediatype:movies AND licenseurl:*" % collection
        url = ("https://archive.org/advancedsearch.php?q=" + urllib.parse.quote(q) +
               "&fl%5B%5D=identifier&fl%5B%5D=title&fl%5B%5D=year&fl%5B%5D=description&fl%5B%5D=licenseurl"
               "&sort%5B%5D=downloads+desc&rows=" + str(rows) + "&page=" + str(page) + "&output=json")
        try:
            docs = (get_json(url).get("response") or {}).get("docs") or []
        except Exception:
            break
        if not docs:
            break
        for d in docs:
            ident = d.get("identifier")
            if not ident or not d.get("title") or ident in seen:
                continue
            seen.add(ident)
            if not open_license(one(d.get("licenseurl"))):
                continue
            if blocked(one(d.get("title"))) or blocked(one(d.get("description"))):
                continue
            out.append(d)
    return out

def playable(identifier):
    d = get_json("https://archive.org/metadata/" + urllib.parse.quote(identifier))
    files = d.get("files") or []
    cands = [f for f in files if re.search(r"\.(mp4|m4v|webm)$", f.get("name", ""), re.I)
             and int(f.get("size") or 0) > 2000000]
    if not cands:
        return ""
    cands.sort(key=lambda f: int(f.get("size") or 0), reverse=True)
    return ("https://archive.org/download/" + urllib.parse.quote(identifier) + "/" +
            urllib.parse.quote(cands[0]["name"]))

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")[:60]

def archive_block(collection, kind, rows, limit):
    items = []
    for d in archive_items(collection, rows):
        if len(items) >= limit:
            break
        try:
            stream = playable(d["identifier"])
        except Exception:
            stream = ""
        if not stream:
            continue
        lic = one(d.get("licenseurl"))
        items.append({
            "id": kind + "-" + slug(d["identifier"]),
            "type": kind,
            "name": clean(one(d.get("title")), 180),
            "year": (str(one(d.get("year")))[:4] or ""),
            "desc": clean(one(d.get("description")), 500),
            "poster": "https://archive.org/services/img/" + urllib.parse.quote(d["identifier"]),
            "license": lic,
            "source": "archive.org",
            "source_url": "https://archive.org/details/" + urllib.parse.quote(d["identifier"]),
            "stream": stream,
        })
    return items

def channels():
    chs = get_json("https://iptv-org.github.io/api/channels.json")
    sts = get_json("https://iptv-org.github.io/api/streams.json")
    allow = set(FTA_ALLOW)
    by_id = {}
    for c in chs:
        if not c or not c.get("id") or c.get("is_nsfw") or c.get("closed"):
            continue
        if c["id"] not in allow:
            continue
        by_id[c["id"]] = c
    picked = {}
    for s in sts:
        if not s or not s.get("channel") or not s.get("url"):
            continue
        cid = s["channel"]
        if cid not in by_id or cid in picked:
            continue
        url = s["url"]
        if not re.search(r"\.m3u8(\?|$)", url, re.I) or not url.startswith("https://"):
            continue
        if s.get("referrer") or s.get("user_agent"):
            continue
        picked[cid] = s
    out = []
    for cid, s in picked.items():
        c = by_id[cid]
        out.append({
            "id": "ch-" + slug(cid),
            "type": "channel",
            "name": clean(c.get("name") or cid, 80),
            "country": c.get("country") or "",
            "category": ", ".join(c.get("categories") or []),
            "poster": c.get("logo") or "",
            "license": "FTA (بث عام مجاني)",
            "source": "iptv-org",
            "source_url": "https://iptv-org.github.io/",
            "stream": s["url"],
        })
    out.sort(key=lambda x: x["name"].lower())
    return out

def main():
    movies = archive_block("feature_films", "movie", 100, 30)
    series = archive_block("classic_tv", "series", 100, 20)
    chans = channels()
    cat = {
        "generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "policy": {
            "archive.org": "public domain or explicit open license only (PD Mark, CC0, CC BY, CC BY-SA, GFDL)",
            "iptv-org": "explicit FTA allowlist only; closed/NSFW/pay or unclear channels excluded",
        },
        "movies": movies, "series": series, "channels": chans,
    }
    with open("data/catalog.json", "w", encoding="utf-8") as f:
        json.dump(cat, f, ensure_ascii=False, indent=1)
    print("movies", len(movies), "series", len(series), "channels", len(chans))

if __name__ == "__main__":
    main()

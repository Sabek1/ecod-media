#!/usr/bin/env python3
"""يبني data/catalog.json من قوائم سماح صريحة (allowlist) متحقق منها يدويًا.

قاعدة المحتوى:
- الأفلام: أفلام صدرت قبل 1929 (ملكية عامة في أمريكا بحكم تاريخ النشر)، أو أعمال أعلن
  ناشرها نفسه إنها مفتوحة. سنة الإصدار اتأكدت من مصدر مستقل (Wikipedia) مش من وسم
  رافع الملف على archive.org.
- المسلسلات: مفيش حاليًا (حقوق مسلسلات الخمسينات مش موثقة، فمش بنخمّن).
- القنوات: قنوات FTA بس، ولازم يكون الستريم على دومين الهيئة نفسها أو الـCDN الرسمي بتاعها.
- السكربت مش بيضيف أي حاجة تلقائيًا من metadata: أي إضافة لازم تتكتب هنا بالـid بعد المراجعة.
"""
import json, re, sys, time, urllib.parse, urllib.request

UA = "ecod-media-sync/1.0 (+static site)"

# (archive.org identifier, الاسم المعروض, سنة الإصدار المتحقق منها)
MOVIES = [
    ("the-cabinet-of-dr.-caligari-1920-by-robert-wiene", "The Cabinet of Dr. Caligari", "1920"),
    ("NosferatuSilent", "Nosferatu", "1922"),
    ("silent-nanook-of-the-north", "Nanook of the North", "1922"),
    ("silent-sherlock-jr-", "Sherlock Jr.", "1924"),
    ("the-navigator-1924-by-donald-crisp-and-buster-keaton", "The Navigator", "1924"),
    ("silent-battleship-potemkin", "Battleship Potemkin", "1925"),
    ("the-lost-world-1925", "The Lost World", "1925"),
    ("TheGeneral720p1926", "The General", "1926"),
    ("the-jazz-singer-1927", "The Jazz Singer", "1927"),
    ("steamboat-bill-jr.-1928-by-buster-keaton", "Steamboat Bill, Jr.", "1928"),
]

# مسلسلات: مفيش عناصر متحقق منها حاليًا.
SERIES = []

# (iptv-org channel id, الاسم المعروض, جزء من دومين الهيئة الرسمي)
# (iptv-org channel id, الاسم, جزء من دومين الهيئة, صفحة الهيئة الرسمية المتحقق منها)
# embed: "link" معناها إن مفيش توثيق رسمي يسمح بالـembed، فالقناة بتظهر بزرار للموقع الرسمي
# ومش بتتشغّل جوه البلاير. مفيش قناة عندها توثيق embed لحد الآن.
CHANNELS = [
    ("AlJazeeraMubasher.qa", "Al Jazeera Mubasher", "getaj.net", "https://www.aljazeera.net/video/live"),
    ("DW.de", "DW", "dwamdstream", "https://www.dw.com/"),
    ("EuronewsEnglish.fr", "Euronews English", "cdn-euronews", "https://www.euronews.com/"),
    ("TRTArabi.tr", "TRT Arabi", "trt.com.tr", "https://www.trtarabi.com/"),
    ("NHKWorldJapan.jp", "NHK World-Japan", "nhkworld.jp", "https://www3.nhk.or.jp/nhkworld/en/live/"),
    ("SVT1.se", "SVT1", "svt-live-channel", "https://www.svtplay.se/kanaler"),
    ("SVT2.se", "SVT2", "svt-live-channel", "https://www.svtplay.se/kanaler"),
    ("NRK1.no", "NRK1", "nrk-live-no", "https://tv.nrk.no/"),
    ("ZDF.de", "ZDF", "zdf-hls", "https://www.zdf.de/live-tv"),
    ("arte.de", "arte", "artesimulcast", "https://www.arte.tv/en/"),
    ("TVEInternacionalEurope.es", "TVE Internacional Europe", "rtve.es", "https://www.rtve.es/play/videos/directo/"),
    ("ABCNews.au", "ABC News (Australia)", "abc-news-dmd-streams", "https://www.abc.net.au/news/newschannel/"),
]

def get_json(url, tries=3):
    for i in range(tries):
        try:
            r = urllib.request.Request(url, headers={"user-agent": UA, "accept": "application/json"})
            with urllib.request.urlopen(r, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8", "replace"))
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2)

def clean(t, n=500):
    t = re.sub(r"<[^>]*>", " ", str(t or ""))
    return re.sub(r"\s+", " ", t).strip()[:n]

def one(v):
    return v[0] if isinstance(v, list) and v else (v or "")

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")[:60]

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

def build_movies():
    out = []
    for ident, name, year in MOVIES:
        try:
            meta = get_json("https://archive.org/metadata/" + urllib.parse.quote(ident))
        except Exception as e:
            print("skip", ident, "meta error", e); continue
        m = meta.get("metadata") or {}
        stream = playable(ident)
        if not stream:
            print("skip", ident, "no playable file"); continue
        out.append({
            "id": "movie-" + slug(ident),
            "type": "movie",
            "name": name,
            "year": year,
            "desc": clean(one(m.get("description")), 420),
            "poster": "https://archive.org/services/img/" + urllib.parse.quote(ident),
            "license": "ملكية عامة — صدر قبل 1929",
            "source": "archive.org",
            "source_url": "https://archive.org/details/" + urllib.parse.quote(ident),
            "stream": stream,
        })
    return out

def build_channels():
    sts = get_json("https://iptv-org.github.io/api/streams.json")
    by = {}
    for s in sts:
        cid = s.get("channel")
        if not cid:
            continue
        url = s.get("url") or ""
        if not re.search(r"\.m3u8(\?|$)", url, re.I) or not url.startswith("https://"):
            continue
        if s.get("referrer") or s.get("user_agent"):
            continue
        by.setdefault(cid, []).append(url)
    out = []
    for cid, name, hostpart, official in CHANNELS:
        pick = ""
        for url in by.get(cid, []):
            if hostpart in urllib.parse.urlparse(url).hostname:
                pick = url
                break
        if not pick:
            print("skip channel", cid, "no official-host stream"); continue
        out.append({
            "id": "ch-" + slug(cid),
            "type": "channel",
            "name": name,
            "country": "",
            "category": "بث عام مجاني",
            "poster": "",
            "license": "بث عام مجاني (FTA) — ستريم الهيئة الرسمي",
            "source": "iptv-org",
            "source_url": official,
            "official_url": official,
            "embed": "link",
            "stream": pick,
        })
    out.sort(key=lambda x: x["name"].lower())
    return out

def main():
    movies = build_movies()
    chans = build_channels()
    cat = {
        "generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "policy": {
            "movies": "allowlist فقط: أفلام صدرت قبل 1929 (ملكية عامة) بسنة إصدار متحقق منها من مصدر مستقل",
            "series": "allowlist فاضي: مفيش مسلسلات متحقق من حقوقها",
            "channels": "allowlist فقط، وكل ستريم على دومين الهيئة الرسمية أو CDN الخاص بها",
            "embed": "مفيش توثيق embed لأي قناة، فكل القنوات link-only (بلاير الموقع للأفلام بس)",
        },
        "movies": movies, "series": SERIES, "channels": chans,
    }
    with open("data/catalog.json", "w", encoding="utf-8") as f:
        json.dump(cat, f, ensure_ascii=False, indent=1)
    print("movies", len(movies), "series", len(SERIES), "channels", len(chans))

if __name__ == "__main__":
    main()

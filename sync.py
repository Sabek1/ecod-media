#!/usr/bin/env python3
"""يبني data/catalog.json من قوائم سماح صريحة (allowlist) متحقق منها.

- كل فيلم في MOVIES له: أساس حقوق مكتوب (basis) ورابط إثبات مستقل عن رافع archive (evidence).
- القناة في CHANNELS بتظهر link-only لأن مفيش توثيق embed من الهيئة.
- السكربت مش بيضيف أي حاجة تلقائيًا: أي عنوان جديد لازم يتكتب هنا بعد مراجعة حقوقه.
"""
import json, re, time, urllib.parse, urllib.request

UA = "ecod-media-sync/1.0 (+static site)"

MOVIES = [
    {"id": "a-bucket-of-blood-1959", "name": "A Bucket of Blood", "year": "1959", "genres": ["رعب", "كوميدي", "جريمة"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "attack-of-the-giant-leeches-1959-by-bernard-l.-kowalski", "name": "Attack of the Giant Leeches", "year": "1959", "genres": ["دراما"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "silent-battleship-potemkin", "name": "Battleship Potemkin", "year": "1925", "genres": ["دراما"], "license": "ملكية عامة — صدر قبل 1929", "basis": "تاريخ النشر قبل 1929 (ملكية عامة في أمريكا بحكم مدة الحماية)", "evidence": "https://en.wikipedia.org/wiki/Public_domain_in_the_United_States"},
    {"id": "beat-the-devil-1953_202401", "name": "Beat the Devil", "year": "1953", "genres": ["دراما"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "blender-radio-big-buck-bunny-2008-1782000157", "name": "Big Buck Bunny", "year": "2008", "genres": ["رسوم متحركة"], "license": "CC BY (مؤسسة Blender)", "basis": "عمل أصدرته مؤسسة Blender بترخيص Creative Commons Attribution", "evidence": "https://www.blender.org/about/license/"},
    {"id": "carnival-of-souls-1962_202312", "name": "Carnival of Souls", "year": "1962", "genres": ["دراما"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "charade-stanley-donen-1963-cary-grant-audrey-hepburn-comedie-policiere", "name": "Charade", "year": "1963", "genres": ["دراما"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "CosmosLaundromatFirstCycle", "name": "Cosmos Laundromat", "year": "2015", "genres": ["رسوم متحركة"], "license": "CC BY (مؤسسة Blender)", "basis": "عمل أصدرته مؤسسة Blender بترخيص Creative Commons Attribution", "evidence": "https://www.blender.org/about/license/"},
    {"id": "doa-1950_202506", "name": "D.O.A.", "year": "1949", "genres": ["غموض"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "dementia-13-1963_202312", "name": "Dementia 13", "year": "1963", "genres": ["غموض"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "detour_ipod", "name": "Detour", "year": "1945", "genres": ["دراما", "جريمة", "غموض"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "ElephantsDream_277", "name": "Elephants Dream", "year": "2006", "genres": ["رسوم متحركة"], "license": "CC BY (مؤسسة Blender)", "basis": "عمل أصدرته مؤسسة Blender بترخيص Creative Commons Attribution", "evidence": "https://www.blender.org/about/license/"},
    {"id": "gullivers-travels_202610", "name": "Gulliver's Travels", "year": "1939", "genres": ["دراما"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "his-girl-friday-1940_202109", "name": "His Girl Friday", "year": "1940", "genres": ["كوميدي", "رومانسي"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "kansas-city-confidential-1952_202307", "name": "Kansas City Confidential", "year": "1952", "genres": ["دراما"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "Mclintock.avi", "name": "McLintock!", "year": "1963", "genres": ["كوميدي", "غربي"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "meet_john_doe", "name": "Meet John Doe", "year": "1941", "genres": ["كوميدي"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "silent-nanook-of-the-north", "name": "Nanook of the North", "year": "1922", "genres": ["دراما"], "license": "ملكية عامة — صدر قبل 1929", "basis": "تاريخ النشر قبل 1929 (ملكية عامة في أمريكا بحكم مدة الحماية)", "evidence": "https://en.wikipedia.org/wiki/Public_domain_in_the_United_States"},
    {"id": "night_of_the_living_dead_ipod", "name": "Night of the Living Dead", "year": "1968", "genres": ["رعب"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "NosferatuSilent", "name": "Nosferatu", "year": "1922", "genres": ["رعب", "صامت"], "license": "ملكية عامة — صدر قبل 1929", "basis": "تاريخ النشر قبل 1929 (ملكية عامة في أمريكا بحكم مدة الحماية)", "evidence": "https://en.wikipedia.org/wiki/Public_domain_in_the_United_States"},
    {"id": "nothing-sacred-1937-by-william-a.-wellman", "name": "Nothing Sacred", "year": "1937", "genres": ["دراما"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "ohb4354351", "name": "Of Human Bondage", "year": "1934", "genres": ["دراما", "رومانسي"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "penny-serenade-1941-com-rom-tcc-a-1-coloring", "name": "Penny Serenade", "year": "1941", "genres": ["دراما", "رومانسي"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "plan-9-from-outer-space", "name": "Plan 9 from Outer Space", "year": "1959", "genres": ["رعب", "خيال علمي"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "quicksand.-1950.-dvdrip.x-264-handjob", "name": "Quicksand", "year": "1950", "genres": ["دراما"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "scarlet-street-1945", "name": "Scarlet Street", "year": "1945", "genres": ["دراما"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "silent-sherlock-jr-", "name": "Sherlock Jr.", "year": "1924", "genres": ["دراما"], "license": "ملكية عامة — صدر قبل 1929", "basis": "تاريخ النشر قبل 1929 (ملكية عامة في أمريكا بحكم مدة الحماية)", "evidence": "https://en.wikipedia.org/wiki/Public_domain_in_the_United_States"},
    {"id": "sintel-2010", "name": "Sintel", "year": "2010", "genres": ["خيال علمي"], "license": "CC BY (مؤسسة Blender)", "basis": "عمل أصدرته مؤسسة Blender بترخيص Creative Commons Attribution", "evidence": "https://www.blender.org/about/license/"},
    {"id": "steamboat-bill-jr.-1928-by-buster-keaton", "name": "Steamboat Bill, Jr.", "year": "1928", "genres": ["دراما"], "license": "ملكية عامة — صدر قبل 1929", "basis": "تاريخ النشر قبل 1929 (ملكية عامة في أمريكا بحكم مدة الحماية)", "evidence": "https://en.wikipedia.org/wiki/Public_domain_in_the_United_States"},
    {"id": "tears-of-steel_202504", "name": "Tears of Steel", "year": "2012", "genres": ["خيال علمي"], "license": "CC BY (مؤسسة Blender)", "basis": "عمل أصدرته مؤسسة Blender بترخيص Creative Commons Attribution", "evidence": "https://www.blender.org/about/license/"},
    {"id": "the-amazing-mr.-x-1948", "name": "The Amazing Mr. X", "year": "1948", "genres": ["دراما"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "thebrainthatwouldntdie1962_202009", "name": "The Brain That Wouldn't Die", "year": "1962", "genres": ["رعب", "خيال علمي"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "the-cabinet-of-dr.-caligari-1920-by-robert-wiene", "name": "The Cabinet of Dr. Caligari", "year": "1920", "genres": ["دراما"], "license": "ملكية عامة — صدر قبل 1929", "basis": "تاريخ النشر قبل 1929 (ملكية عامة في أمريكا بحكم مدة الحماية)", "evidence": "https://en.wikipedia.org/wiki/Public_domain_in_the_United_States"},
    {"id": "the-front-page-1931_20250709", "name": "The Front Page", "year": "1931", "genres": ["كوميدي"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "TheGeneral720p1926", "name": "The General", "year": "1926", "genres": ["كوميدي", "دراما", "غربي"], "license": "ملكية عامة — صدر قبل 1929", "basis": "تاريخ النشر قبل 1929 (ملكية عامة في أمريكا بحكم مدة الحماية)", "evidence": "https://en.wikipedia.org/wiki/Public_domain_in_the_United_States"},
    {"id": "the-hitch-hiker-1953-by-ida-lupino", "name": "The Hitch-Hiker", "year": "1953", "genres": ["دراما"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "the-jazz-singer-1927", "name": "The Jazz Singer", "year": "1927", "genres": ["صامت"], "license": "ملكية عامة — صدر قبل 1929", "basis": "تاريخ النشر قبل 1929 (ملكية عامة في أمريكا بحكم مدة الحماية)", "evidence": "https://en.wikipedia.org/wiki/Public_domain_in_the_United_States"},
    {"id": "the-little-princess-1939", "name": "The Little Princess", "year": "1939", "genres": ["دراما"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "the-little-shop-of-horrors-1960_202310", "name": "The Little Shop of Horrors", "year": "1960", "genres": ["رعب"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "the-lost-world-1925", "name": "The Lost World", "year": "1925", "genres": ["دراما"], "license": "ملكية عامة — صدر قبل 1929", "basis": "تاريخ النشر قبل 1929 (ملكية عامة في أمريكا بحكم مدة الحماية)", "evidence": "https://en.wikipedia.org/wiki/Public_domain_in_the_United_States"},
    {"id": "the-navigator-1924-by-donald-crisp-and-buster-keaton", "name": "The Navigator", "year": "1924", "genres": ["دراما"], "license": "ملكية عامة — صدر قبل 1929", "basis": "تاريخ النشر قبل 1929 (ملكية عامة في أمريكا بحكم مدة الحماية)", "evidence": "https://en.wikipedia.org/wiki/Public_domain_in_the_United_States"},
    {"id": "the-red-house-1947", "name": "The Red House", "year": "1947", "genres": ["دراما"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "dvd_the-stranger", "name": "The Stranger", "year": "1946", "genres": ["دراما", "جريمة"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
    {"id": "the-wasp-woman-1959_202406", "name": "The Wasp Woman", "year": "1959", "genres": ["رعب"], "license": "ملكية عامة (أمريكا)", "basis": "مدرج في قائمة أفلام الملكية العامة في أمريكا على ويكيبيديا (فقدان حقوق/عدم تجديد)", "evidence": "https://en.wikipedia.org/wiki/List_of_films_in_the_public_domain_in_the_United_States"},
]

CHANNELS = [
    ("abcnews-au", "ABC News (Australia)", "https://www.abc.net.au/news/newschannel/"),
    ("aljazeeramubasher-qa", "Al Jazeera Mubasher", "https://www.aljazeera.net/video/live"),
    ("arte-de", "arte", "https://www.arte.tv/en/"),
    ("dw-de", "DW", "https://www.dw.com/"),
    ("euronewsenglish-fr", "Euronews English", "https://www.euronews.com/"),
    ("nhkworldjapan-jp", "NHK World-Japan", "https://www3.nhk.or.jp/nhkworld/en/live/"),
    ("nrk1-no", "NRK1", "https://tv.nrk.no/"),
    ("svt1-se", "SVT1", "https://www.svtplay.se/kanaler"),
    ("svt2-se", "SVT2", "https://www.svtplay.se/kanaler"),
    ("trtarabi-tr", "TRT Arabi", "https://www.trtarabi.com/"),
    ("tveinternacionaleurope-es", "TVE Internacional Europe", "https://www.rtve.es/play/videos/directo/"),
    ("zdf-de", "ZDF", "https://www.zdf.de/live-tv"),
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

def clean(t, n=420):
    t = re.sub(r"<[^>]*>", " ", str(t or ""))
    return re.sub(r"\s+", " ", t).strip()[:n]

def one(v):
    return v[0] if isinstance(v, list) and v else (v or "")

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")[:60]

def playable(identifier):
    d = get_json("https://archive.org/metadata/" + urllib.parse.quote(identifier))
    files = [f for f in (d.get("files") or [])
             if re.search(r"\.(mp4|m4v|webm)$", f.get("name", ""), re.I) and int(f.get("size") or 0) > 2000000]
    if not files:
        return ""
    files.sort(key=lambda f: int(f.get("size") or 0), reverse=True)
    return ("https://archive.org/download/" + urllib.parse.quote(identifier) + "/" +
            urllib.parse.quote(files[0]["name"]))

def build_movies():
    out = []
    for m in MOVIES:
        i = m["id"]
        try:
            meta = get_json("https://archive.org/metadata/" + urllib.parse.quote(i))
        except Exception as e:
            print("skip", i, e); continue
        stream = playable(i)
        if not stream:
            print("skip", i, "no playable file"); continue
        md = meta.get("metadata") or {}
        out.append({
            "id": "movie-" + slug(i), "type": "movie", "name": m["name"], "year": m.get("year", ""),
            "decade": (m.get("year", "")[:3] + "0") if m.get("year") else "",
            "genres": m.get("genres") or ["دراما"],
            "desc": clean(one(md.get("description"))),
            "poster": "https://archive.org/services/img/" + urllib.parse.quote(i),
            "license": m.get("license", ""), "rights_basis": m.get("basis", ""), "rights_url": m.get("evidence", ""),
            "source": "archive.org", "source_url": "https://archive.org/details/" + urllib.parse.quote(i),
            "stream": stream,
        })
    out.sort(key=lambda x: x["name"].lower())
    return out

def build_channels():
    sts = get_json("https://iptv-org.github.io/api/streams.json")
    by = {}
    for s in sts:
        cid = s.get("channel"); url = s.get("url") or ""
        if not cid or not re.search(r"\.m3u8(\?|$)", url, re.I) or not url.startswith("https://"):
            continue
        if s.get("referrer") or s.get("user_agent"):
            continue
        by.setdefault(cid, []).append(url)
    out = []
    for cid, name, official in CHANNELS:
        host = urllib.parse.urlparse(official).hostname or ""
        pick = ""
        for url in by.get(cid, []):
            h = urllib.parse.urlparse(url).hostname or ""
            if h and (host.split(".")[-2] in h or h.split(".")[-2] in host):
                pick = url; break
        if not pick:
            print("skip channel", cid, "no official stream"); continue
        out.append({
            "id": "ch-" + slug(cid), "type": "channel", "name": name, "country": "", "category": "بث عام مجاني",
            "poster": "", "license": "بث عام مجاني (FTA)", "source": "iptv-org",
            "source_url": official, "official_url": official, "embed": "link", "stream": pick,
        })
    out.sort(key=lambda x: x["name"].lower())
    return out

def main():
    cat = {
        "generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "policy": {
            "movies": "allowlist فقط، وكل عنوان له أساس حقوق ورابط إثبات مستقل عن رافع archive",
            "series": "مفيش مسلسلات متحقق من حقوقها (القسم مخفي)",
            "channels": "قنوات FTA رسمية، كلها link-only",
        },
        "movies": build_movies(), "series": [], "channels": build_channels(),
    }
    with open("data/catalog.json", "w", encoding="utf-8") as f:
        json.dump(cat, f, ensure_ascii=False, indent=1)
    print("movies", len(cat["movies"]), "channels", len(cat["channels"]))

if __name__ == "__main__":
    main()

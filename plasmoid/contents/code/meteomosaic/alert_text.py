"""Alerts: event types, place names and safe XML parsing shared by all feeds."""
import re
import unicodedata


def norm_name(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(mun|municipality|city|district|region|county|raion|rayon)\b\.?", " ", s)
    return re.sub(r"[^a-z0-9]+", "", s)


# Event type for the title in the widget's language: MeteoAlarm awareness_type codes and words of the CAP/NWS event
# field.
MA_TYPES = {1: "wind", 2: "snow", 3: "thunder", 4: "fog", 5: "heat", 6: "cold", 7: "coastal",
            8: "fire", 9: "avalanche", 10: "rain", 12: "flood", 13: "rainflood"}
EVENT_WORDS = [  # order matters: the first match wins
    ("rainflood", r"rain.{0,12}flood"), ("avalanche", r"avalanch|лавин"), ("fire", r"fire|пожар"),
    ("thunder", r"thunder|tornado|гроз|смерч"), ("flood", r"flood|паводок|наводн|половод"),
    ("snow", r"snow|ice|icy|blizzard|winter|freezing rain|снег|метел|гололед|гололёд|налипан"),
    ("fog", r"fog|туман"), ("heat", r"heat|high temp|жар|зной"),
    ("cold", r"cold|frost|freez|low temp|wind chill|мороз|холод|замороз"),
    ("coastal", r"coastal|surf|tide|marine|storm surge|high seas|побереж|волнен"),
    ("rain", r"rain|shower|ливн|дожд|осадк"), ("wind", r"wind|gale|storm|hurricane|ветер|ветр|шторм|ураган"),
]


def alert_type(event, params=None):
    for p in params or []:
        if p.get("valueName") == "awareness_type":
            m = re.match(r"\s*(\d+)", str(p.get("value", "")))
            if m and int(m.group(1)) in MA_TYPES:
                return MA_TYPES[int(m.group(1))]
    ev = str(event or "").lower()
    for key, rx in EVENT_WORDS:
        if re.search(rx, ev):
            return key
    return ""


def fix_caps(s):
    """Lowercases runs of two or more ALL-CAPS words, keeping a capital at the start of a sentence. Single acronyms
    (NWS) stay."""
    parts = re.split(r"([^\W\d_]+)", s)  # odd items are the words
    i = 1
    while i < len(parts):
        j = i
        while j + 2 < len(parts) and parts[j].isupper() and len(parts[j]) > 1 \
                and re.fullmatch(r"[\s,;:\-]+", parts[j + 1]) and parts[j + 2].isupper() and len(parts[j + 2]) > 1:
            j += 2
        if j > i:
            before = "".join(parts[:i]).rstrip()
            for k in range(i, j + 1, 2):
                parts[k] = parts[k].lower()
            if not before or before[-1] in ".!?":
                parts[i] = parts[i][:1].upper() + parts[i][1:]
        i = j + 2
    return "".join(parts)
CAP_MAX_FETCH = 6  # max CAP files to read per run


SAFE_XML = re.compile(rb"<!(DOCTYPE|ENTITY)", re.I)


def xtag(e):
    return e.tag.rsplit("}", 1)[-1]


def xfind(e, name):
    for c in e.iter():
        if xtag(c) == name:
            return c
    return None


def xtext(e, name):
    c = xfind(e, name)
    return (c.text or "").strip() if c is not None and c.text else ""


def safe_xml(data):
    """Rejects external entities and entity bombs, and XML in UTF-16/32, where the byte check would not work."""
    if SAFE_XML.search(data) or b"\x00" in data[:8] or data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        raise ValueError("unsafe xml")
    return data

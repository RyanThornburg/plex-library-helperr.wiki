import copy, inspect
from trash_guides import ArrState
R = r"\b({})\b"
def cf(tid, name, value, scores, impl="ReleaseTitleSpecification", negate=False):
    return {"trash_id": tid, "name": name, "trash_scores": scores, "includeCustomFormatWhenRenaming": False,
            "specifications": [{"name": name, "implementation": impl, "negate": negate, "required": True, "fields": {"value": value}}]}

FORMATS = [
    cf("t-brdisk", "BR-DISK", R.format("avc|vc-?1|hevc|br-?disk|bd(25|50)"), {"default": -10000}),
    cf("t-lq", "LQ", R.format("yify|yts|rarbg|aoc|ivy|nahom|telly|sicario|beyondhd"), {"default": -10000, "sqp-1-1080p": -20000}),
    cf("t-lqrt", "LQ (Release Title)", R.format("bootleg|cam|dvdscr"), {"default": -10000}),
    cf("t-x265", "x265 (HD)", R.format("x265|hevc"), {"default": -10000}),
    cf("t-3d", "3D", R.format("3d|sbs|half-ou|half-sbs"), {"default": -10000}),
    cf("t-upscaled", "Upscaled", R.format("upscaled?|regrade"), {"default": -10000}),
    cf("t-amzn", "AMZN", R.format("amzn|amazon"), {"default": 0}),
    cf("t-atvp", "ATVP", R.format("atvp|aptv"), {"default": 100}),
    cf("t-nf", "NF", R.format("nf|netflix"), {"default": 0}),
    cf("t-hbo", "HMAX", R.format("hmax|hbomax|max"), {"default": 0}),
    cf("t-web1", "WEB Tier 01", R.format("abbie|ajp69|apex|playweb|pmp|smurf|tepes|ntb|flux"), {"default": 1700}),
    cf("t-web2", "WEB Tier 02", R.format("dradis|kitsune|nosivid|sic|xebec"), {"default": 1650}),
    cf("t-web3", "WEB Tier 03", R.format("florix|hone|kogi|lazycunts|monkee|nymphs|redhater"), {"default": 1600}),
    cf("t-bd1", "HD Bluray Tier 01", R.format("beast|cragsmen|ctrlhd|decibel|don|ebp|esir"), {"default": 1800}),
    cf("t-bd2", "HD Bluray Tier 02", R.format("chotab|crisp|ift|ntb|pter|zq"), {"default": 1750}),
    cf("t-repack", "Repack/Proper", R.format("repack|proper"), {"default": 5}),
    cf("t-notorig", "Language: Not Original", "Original", {"default": -10000}, impl="LanguageSpecification", negate=True),
    cf("t-german", "German DL", "german", {"default": -10000, "german": 11000}),
]
def profile(tid, name, cutoff, items, names, score_set="default", lang="Original"):
    return {"trash_id": tid, "name": name, "trash_score_set": score_set, "upgradeAllowed": True, "cutoff": cutoff,
            "minFormatScore": 0, "cutoffFormatScore": 10000, "minUpgradeFormatScore": 1, "language": lang,
            "items": items, "formatItems": {n: next(f["trash_id"] for f in FORMATS if f["name"] == n) for n in names}}
HD_ITEMS = [{"name": "Bluray-1080p", "allowed": True}, {"name": "WEB 1080p", "allowed": True, "items": ["WEBRip-1080p", "WEBDL-1080p"]},
            {"name": "Bluray-720p", "allowed": True}, {"name": "WEB 720p", "allowed": True, "items": ["WEBRip-720p", "WEBDL-720p"]}]
UHD_ITEMS = [{"name": "Bluray-2160p", "allowed": True}, {"name": "WEB 2160p", "allowed": True, "items": ["WEBRip-2160p", "WEBDL-2160p"]}]
REMUX_ITEMS = [{"name": "Remux-1080p", "allowed": True}, {"name": "WEB 1080p", "allowed": True, "items": ["WEBRip-1080p", "WEBDL-1080p"]}]
COMMON = ["BR-DISK", "LQ", "LQ (Release Title)", "3D", "Upscaled", "AMZN", "ATVP", "NF", "HMAX", "WEB Tier 01", "WEB Tier 02", "WEB Tier 03", "Repack/Proper"]
GUIDE = {
    "radarr": {
        "formats": FORMATS,
        "profiles": [
            profile("p-hd", "HD Bluray + WEB", "Bluray-1080p", HD_ITEMS, COMMON + ["x265 (HD)", "HD Bluray Tier 01", "HD Bluray Tier 02"]),
            profile("p-uhd", "UHD Bluray + WEB", "Bluray-2160p", UHD_ITEMS, COMMON),
            profile("p-remux", "Remux + WEB 1080p", "Remux-1080p", REMUX_ITEMS, COMMON + ["x265 (HD)"]),
            profile("p-sqp1", "SQP-1 (1080p)", "Bluray-1080p", HD_ITEMS[:2], COMMON + ["x265 (HD)", "HD Bluray Tier 01"], score_set="sqp-1-1080p"),
        ],
        "sizes": [{"type": "movie", "qualities": [
            {"quality": "Bluray-1080p", "min": 50.4, "preferred": 1999, "max": 2000},
            {"quality": "WEBDL-1080p", "min": 12.5, "preferred": 1999, "max": 2000},
            {"quality": "Bluray-720p", "min": 17.1, "preferred": 1999, "max": 2000}]},
            {"type": "anime", "qualities": []}],
    },
    "sonarr": {"formats": [], "profiles": [], "sizes": []},
}

QN = ["Unknown", "SDTV", "DVD", "WEBDL-720p", "WEBRip-720p", "Bluray-720p", "WEBDL-1080p", "WEBRip-1080p", "Bluray-1080p",
      "Remux-1080p", "WEBDL-2160p", "WEBRip-2160p", "Bluray-2160p", "Remux-2160p"]
Q = {n: {"id": i + 1, "name": n, "source": "x", "resolution": 1080} for i, n in enumerate(QN)}
def q(n, allowed=True): return {"quality": Q[n], "items": [], "allowed": allowed}
def grp(i, name, members, allowed=True): return {"id": i, "name": name, "allowed": allowed, "items": [q(m, allowed) for m in members]}

def arr_format(i, f, value=None):
    spec = f["specifications"][0]
    return {"id": i, "name": f["name"], "includeCustomFormatWhenRenaming": False, "specifications": [{
        "name": spec["name"], "implementation": spec["implementation"], "negate": spec["negate"], "required": True,
        "fields": [{"name": "value", "value": value or spec["fields"]["value"]}, {"name": "exceptLanguage", "value": False}]}]}

have_formats = [f for f in FORMATS if f["name"] not in ("HD Bluray Tier 02", "German DL")]
formats = [arr_format(i + 1, f) for i, f in enumerate(have_formats)]
# drift: TRaSH moved FLORiX to tier 03 and fixed LQ
formats[[f["name"] for f in formats].index("WEB Tier 02")] = arr_format(12, next(f for f in FORMATS if f["name"] == "WEB Tier 02"), R.format("dradis|florix|kitsune|nosivid|sic|xebec"))
formats[[f["name"] for f in formats].index("LQ")] = arr_format(2, next(f for f in FORMATS if f["name"] == "LQ"), R.format("yify|yts|rarbg|aoc|ivy|nahom|telly"))
fid = {f["name"]: f["id"] for f in formats}
def scores(**s): return [{"format": fid[n], "name": n, "score": s.get(n, 0)} for n in fid]
guide_scores = {f["name"]: f["trash_scores"]["default"] for f in FORMATS}
hd_scores = {n: guide_scores[n] for n in COMMON + ["x265 (HD)", "HD Bluray Tier 01"]}
hd_scores.update({"WEB Tier 02": 1700, "WEB Tier 03": 1550, "x265 (HD)": 0, "Language: Not Original": -30000, "BR-DISK": 0})
items_hd = [q("Unknown", False), q("SDTV", False), q("DVD", False), grp(1001, "WEB 720p", ["WEBDL-720p", "WEBRip-720p"]), q("Bluray-720p"),
            grp(1002, "WEB 1080p", ["WEBDL-1080p", "WEBRip-1080p"]), q("Bluray-1080p"), q("Remux-1080p", False),
            grp(1003, "WEB 2160p", ["WEBDL-2160p", "WEBRip-2160p"], False), q("Bluray-2160p", False), q("Remux-2160p", False)]
def arr_profile(i, name, items, cutoff, sc, **extra):
    return {"id": i, "name": name, "upgradeAllowed": True, "cutoff": cutoff, "minFormatScore": 0, "cutoffFormatScore": 10000,
            "minUpgradeFormatScore": 1, "language": {"id": -2, "name": "Original"}, "items": items, "formatItems": scores(**sc), **extra}
items_720 = [i for i in items_hd]
items_no720 = [q("Unknown", False), q("SDTV", False), q("DVD", False), grp(1001, "WEB 720p", ["WEBDL-720p", "WEBRip-720p"], False), q("Bluray-720p", False),
               grp(1002, "WEB 1080p", ["WEBDL-1080p", "WEBRip-1080p"]), q("Bluray-1080p"), q("Remux-1080p", False),
               grp(1003, "WEB 2160p", ["WEBDL-2160p", "WEBRip-2160p"], False), q("Bluray-2160p", False), q("Remux-2160p", False)]
profiles = [
    arr_profile(6, "HD Bluray + WEB", items_no720, 9, hd_scores, minFormatScore=0),
    arr_profile(7, "SQP-1 (1080p)", items_no720, 9, {**hd_scores, "LQ": -20000, "WEB Tier 02": 1650, "WEB Tier 03": 1600, "x265 (HD)": -10000, "BR-DISK": -10000}),
    arr_profile(8, "Any", items_hd, 9, {}),
    arr_profile(9, "NoDownload", items_no720, 9, {}),
]
definitions = [{"id": i, "quality": Q[n], "minSize": mn, "preferredSize": pr, "maxSize": mx} for i, (n, mn, pr, mx) in enumerate(
    [("Bluray-1080p", 50.4, 1999, 2000), ("WEBDL-1080p", 12.5, 1999, 2000), ("Bluray-720p", 25, 1999, 2000)])]
schema = arr_profile(0, "", [q(n, False) for n in QN], 1, {})
kw = {"schema": schema} if "schema" in inspect.signature(ArrState).parameters else {}
STATE = ArrState(formats=formats, profiles=profiles, definitions=definitions,
                 languages=[{"id": -2, "name": "Original"}, {"id": 1, "name": "English"}], **kw)

class FakeArr:
    def __init__(self): self.current = copy.deepcopy(STATE)
    def state(self): return copy.deepcopy(self.current)
    def add_format(self, body): self.current.formats.append({**body, "id": 50 + len(self.current.formats)})
    def update_format(self, i, body): self.current.formats = [body if f["id"] == i else f for f in self.current.formats]
    def update_profile(self, i, body): self.current.profiles = [body if p["id"] == i else p for p in self.current.profiles]
    def add_profile(self, body): self.current.profiles.append({**body, "id": 90 + len(self.current.profiles)})
    def update_definitions(self, body): pass

fake = FakeArr()
COMMIT = "8f3c2a1" + "0" * 33

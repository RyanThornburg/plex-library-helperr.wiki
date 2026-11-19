"""serves the web app on made-up data for the wiki's screenshots. Run from the repo root:
uv run python <this> [port]. Nothing here talks to a real service."""
import copy, inspect, json, logging, os, random, re, sys, tempfile, threading, time
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, os.getcwd())
sys.path.insert(0, str(Path(__file__).parent))
tmp = Path(tempfile.mkdtemp())
os.environ["DATA_DIR"] = str(tmp)
os.environ["HELPERR_VERSION"] = "2.7.0"

import requests, uvicorn
from sqlalchemy.orm import Session

import trash_guides
from trash_guides import ArrState
from results import JobResult, Change, PlannedRemoval, PlannedFile, TrashedItem, utc_now
from web.settings import WebSettings
from web.app import create_app
from web.db import (HealthIncident, KometaRun, LibraryItem, MediaRequest, Play, Playback)
from web.lookups import ArrLibrary
from web.sync import SyncStatus, save_status
from web import login, status as wstatus, status_routes
from web.status import ServiceStatus, Problem, Item, Stream, Download, Meter, StuckDownload
import main
import guide_fixture as G

NOW = utc_now()
rnd = random.Random(7)
log = logging.getLogger("main")

# ---------------------------------------------------------------- fake arrs for lookups
def media(i, title, genres, path, days, cert="PG-13", studio=None, network=None, tags=()):
    return SimpleNamespace(id=i, title=title, path=path, added=NOW - timedelta(days=days), genres=list(genres),
                           certification=cert, studio=studio, network=network, tvdbId=1000 + i,
                           tags=[SimpleNamespace(label=t) for t in tags], qualityProfile=SimpleNamespace(name="HD Bluray + WEB"))

M = "/data/media/movies"
MOVIES = [
    media(1, "Deep Blue Atlas", ["Documentary"], f"{M}/movies/Deep Blue Atlas (2024)", 2, "PG", "Wildframe"),
    media(2, "The Last Glacier", ["Documentary", "History"], f"{M}/movies/The Last Glacier (2023)", 5, "NR", "Northlight"),
    media(3, "Paper Lanterns", ["Animation", "Family"], f"{M}/movies/Paper Lanterns (2025)", 1, "G", "Bright Kite"),
    media(4, "Captain Sprocket", ["Animation", "Family", "Comedy"], f"{M}/movies/Captain Sprocket (2024)", 3, "PG", "Bright Kite"),
    media(5, "Night Shift", ["Crime", "Thriller"], f"{M}/movies/Night Shift (2025)", 2, "R", "Ironside"),
    media(6, "A Snowy Inn Christmas", ["Romance"], f"{M}/movies/A Snowy Inn Christmas (2022)", 40, "TV-G", "Hearthside Media", tags=["christmas"]),
    media(7, "Mistletoe Lane", ["Romance", "Comedy"], f"{M}/movies/Mistletoe Lane (2021)", 20, "TV-G", "Hearthside Media", tags=["christmas"]),
    media(8, "Orbit Nine", ["Science Fiction"], f"{M}/movies/Orbit Nine (2025)", 4, "PG-13", "Ironside"),
    media(9, "The Quiet Field", ["Drama"], f"{M}/movies/The Quiet Field (2024)", 6, "PG-13", "Northlight"),
    media(10, "Wild Coastlines", ["Documentary"], f"{M}/documentaries/Wild Coastlines (2022)", 90, "NR", "Wildframe"),
    media(11, "Puddle Jumpers", ["Animation", "Family"], f"{M}/kids/Puddle Jumpers (2023)", 120, "G", "Bright Kite"),
    media(12, "Holiday Swap", ["Romance", "Comedy"], f"{M}/movies/Holiday Swap (2025)", 3, "TV-G", "Hearthside Media"),
]
T = "/data/media/tv"
SERIES = [
    media(101, "The Nightly Desk", ["Talk Show", "Comedy"], f"{T}/tv/The Nightly Desk", 400, "TV-14", network="BCN", tags=["daily"]),
    media(102, "Kitchen Rivals", ["Reality"], f"{T}/tv/Kitchen Rivals", 900, "TV-PG", network="Foodline", tags=["rolling"]),
    media(103, "Morning Update", ["News"], f"{T}/tv/Morning Update", 700, "TV-G", network="BCN", tags=["daily"]),
    media(104, "Starlight Cadets", ["Animation", "Children"], f"{T}/tv/Starlight Cadets", 2, "TV-Y7", network="Kidstream"),
    media(105, "Treehouse Club", ["Children", "Family"], f"{T}/tv/Treehouse Club", 5, "TV-Y", network="Kidstream"),
    media(106, "Harbor Lights", ["Drama"], f"{T}/tv/Harbor Lights", 3, "TV-MA", network="Streamly"),
    media(107, "Planet Below", ["Documentary"], f"{T}/tv/Planet Below", 4, "TV-PG", network="Wildframe TV"),
    media(108, "Cold Case Files: Revisited", ["Crime", "Documentary"], f"{T}/tv/Cold Case Files Revisited", 8, "TV-14", network="Streamly"),
]
def roots(*paths): return [SimpleNamespace(path=p) for p in paths]
def profs(*names): return [SimpleNamespace(name=n) for n in names]
LIBS = {
    "radarr": ArrLibrary(MOVIES, roots(f"{M}/movies", f"{M}/documentaries", f"{M}/kids", f"{M}/holiday"),
                         profs("HD Bluray + WEB", "SQP-1 (1080p)", "Any", "NoDownload"), ["helperr", "christmas", "keep"], NOW),
    "sonarr": ArrLibrary(SERIES, roots(f"{T}/tv", f"{T}/kids", f"{T}/docuseries"),
                         profs("WEB-1080p", "WEB-2160p", "Any", "NoDownload"), ["helperr", "daily", "rolling", "keep"], NOW),
}

class Lookups:
    def clear(self): pass
    def arr_library(self, arr_name, arr, refresh=False): return LIBS[arr_name]
    def plex_libraries(self, plex):
        return [("Movies", "movie"), ("Documentaries", "movie"), ("Kids Movies", "movie"), ("Holiday", "movie"),
                ("TV Shows", "show"), ("Kids TV", "show"), ("Docuseries", "show")]
    def __getattr__(self, name):  # anything else the app asks for
        raise AttributeError(name)

# ---------------------------------------------------------------- fake job results
def fake_job(job, settings, **kw):
    r = JobResult(job)
    radarr_dry = settings.radarr.dry_run
    if job == "movers":
        log.info("RADARR\t Read 1,284 movies, 3 added within 7d")
        log.info("RADARR\t Moving 2 movies to %s/documentaries", M)
        st = "dry_run" if radarr_dry else "done"
        r.changes += [
            Change("RADARR", "move", f"{M}/documentaries", ["Deep Blue Atlas (2024)", "The Last Glacier (2023)"], st),
            Change("RADARR", "move", f"{M}/kids", ["Paper Lanterns (2025)"], st),
            Change("RADARR", "profile", "NoDownload", ["Holiday Swap (2025)"], st),
            Change("SONARR", "move", f"{T}/kids", ["Starlight Cadets"], "dry_run" if settings.sonarr.dry_run else "done"),
        ]
        if not radarr_dry:
            r.changes.append(Change("AUTOSCAN", "scan", "Autoscan", [f"{M}/movies", f"{M}/documentaries", f"{M}/kids"], "done"))
    elif job == "removers":
        log.info("SONARR\t Planning removals for 3 tagged series")
        log.info("RADARR\t Planning removals in %s/holiday", M)
        def files(n, base): return [PlannedFile(9000 + base + i, f"/data/media/tv/x/{base}-{i}.mkv") for i in range(n)]
        r.removals = [
            PlannedRemoval(101, "The Nightly Desk", "daily", ["S03E41", "S03E42", "S03E43", "S03E44", "S03E45"], files(5, 100), "dry_run", service="SONARR"),
            PlannedRemoval(102, "Kitchen Rivals", "rolling", ["Season 1", "Season 2", "Season 3"], files(30, 200), "dry_run", service="SONARR"),
            PlannedRemoval(103, "Morning Update", "daily", ["S12E101", "S12E102"], files(2, 300), "dry_run", service="SONARR"),
            PlannedRemoval(6, "A Snowy Inn Christmas (2022)", f"radarr:{M}/holiday", ["never played"],
                           [PlannedFile(601, f"{M}/holiday/A Snowy Inn Christmas (2022)/A Snowy Inn Christmas (2022).mkv")], "dry_run", service="RADARR"),
            PlannedRemoval(7, "Mistletoe Lane (2021)", f"radarr:{M}/holiday", ["last played 14 months ago"],
                           [PlannedFile(701, f"{M}/holiday/Mistletoe Lane (2021)/Mistletoe Lane (2021).mkv")], "dry_run", service="RADARR"),
        ]
    elif job == "duplicates":
        log.info("PLEX\t 3 items with more than one version")
        r.removals = [
            PlannedRemoval(52011, "Orbit Nine (2025)", "Movies", ["keep Orbit Nine (2025) Bluray-1080p.mkv"],
                           [PlannedFile(88101, "/mnt/nfs/movies/Orbit Nine (2025)/Orbit Nine (2025) WEBDL-1080p.mp4")], "dry_run", service="PLEX"),
            PlannedRemoval(52144, "Harbor Lights S02E04", "TV Shows", ["keep Harbor Lights - S02E04 - Undertow WEBDL-1080p.mkv"],
                           [PlannedFile(88233, "/mnt/nfs/tv/Harbor Lights/Season 02/Harbor Lights - S02E04 - Undertow HDTV-720p.mkv")], "dry_run", service="PLEX"),
            PlannedRemoval(52190, "The Quiet Field (2024)", "Movies", ["keep The Quiet Field (2024) Bluray-1080p.mkv"],
                           [PlannedFile(88301, "/mnt/nfs/movies/The Quiet Field (2024)/The Quiet Field (2024).mp4")], "dry_run", service="PLEX"),
        ]
    elif job == "empty_trash":
        r.changes += [Change("PLEX", "empty_trash", "Movies", ["4 items in the trash"], "done"),
                      Change("PLEX", "empty_trash", "TV Shows", ["31 items in the trash"], "done"),
                      Change("PLEX", "empty_trash", "Kids TV", [], "blocked", "Kids TV is scanning")]
        r.trash = [TrashedItem("TV Shows", "Kitchen Rivals S01E01", ["/mnt/nfs/tv/Kitchen Rivals/Season 01/Kitchen Rivals - S01E01.mkv"], None)]
    elif job == "clear_stuck":
        r.changes += [Change("SONARR", "remove_download", "Sonarr queue", ["Harbor Lights S02E07 (Harbor.Lights.S02E07.1080p.WEB.h264-GRP)"], "done", "stuck 7h: no files found are eligible for import")]
    elif job == "trash_sync":
        return main.run_job(job, settings, **kw)
    return r

# ---------------------------------------------------------------- the status page
def fake_check_all(settings, now):
    unraid = ServiceStatus("unraid", "Unraid", "warn", "7.2.1",
        facts=[("Array", "Started, 12 disks"), ("Free", "18.4 TB of 132 TB"), ("Parity check", "Running, 41%")],
        meters=[Meter("disk1", 91, "91% full", "warn"), Meter("disk2", 64, "64% full"), Meter("cache", 38, "38% full"),
                Meter("Parity check", 41, "41%, 6h 12m left", "ok", True)])
    unraid.problem("warn", "disk1 is 91% full, over its 90% warning", "space:disk1")
    plex = ServiceStatus("plex", "Plex", "ok", "1.42.2", facts=[("Streams", "3 (1 transcoding)"), ("Bandwidth", "38.4 Mbps")],
        streams=[Stream("alex", "Harbor Lights - S02E05 - Riptide", "Direct play", 2, 63, None, "31:40", "50:12", "Living Room TV"),
                 Stream("jordan", "Orbit Nine (2025)", "Transcode", 3, 22, 34, "28:05", "2:07:44", "iPhone", True, mbps=8.0,
                        cause="Quality limit", now="Remote quality 8 Mbps", change="Set Remote Quality to Original in the Plex app on iPhone"),
                 Stream("sam", "Treehouse Club - S01E03", "Direct stream", 4, 80, None, "17:22", "21:40", "Kids Tablet")],
        activity_note="38.4 Mbps")
    radarr = ServiceStatus("radarr", "Radarr", "ok", "6.0.4", facts=[("Movies", "1,284"), ("Missing", "12"), ("Queue", "2")],
        downloads=[Download("Orbit Nine (2025)", "Orbit.Nine.2025.2160p.WEB-DL.DDP5.1.HDR.H.265-GRP", "radarr", "downloading", 62, "14.1 GB of 22.8 GB", "4m", "sab1")])
    sonarr = ServiceStatus("sonarr", "Sonarr", "warn", "4.0.16", facts=[("Series", "412"), ("Missing", "37"), ("Queue", "3")],
        items=[Item("Harbor Lights S02E07", "Sonarr: No files found are eligible for import", "warn", "sab9", ["importBlocked"])],
        items_label="Stuck downloads",
        downloads=[Download("Kitchen Rivals S09E02", "Kitchen.Rivals.S09E02.1080p.WEB.h264-GRP", "sonarr", "queued", 0, "0 B of 2.1 GB", "", "sab2")])
    sonarr.problem("warn", "Indexers unavailable due to failures for more than 6 hours: NZBFinder", "health:IndexerLongTermStatusCheck")
    sab = ServiceStatus("sabnzbd", "SABnzbd", "ok", "4.5.3", facts=[("Speed", "42.1 MB/s"), ("Queue", "2, 10.8 GB left")],
        downloads=[Download("Orbit.Nine.2025.2160p.WEB-DL.DDP5.1.HDR.H.265-GRP", "", "", "downloading", 62, "14.1 GB of 22.8 GB", "4m", "sab1"),
                   Download("Kitchen.Rivals.S09E02.1080p.WEB.h264-GRP", "", "", "queued", 0, "0 B of 2.1 GB", "", "sab2")],
        activity_note="42.1 MB/s, 10.8 GB left")
    bazarr = ServiceStatus("bazarr", "Bazarr", "ok", "1.5.3", facts=[("Wanted", "8 episodes, 3 movies"), ("Providers", "4")])
    seerr = ServiceStatus("seerr", "Seerr", "ok", "2.7.3", facts=[("Requests", "1,036"), ("Pending", "2")])
    seerr.problems.append(Problem("info", "2 requests waiting for approval", "pending"))
    return [unraid, plex, radarr, sonarr, sab, bazarr, seerr]

STUCK = [StuckDownload("sab9", [41], ["Harbor Lights S02E07"], "Harbor.Lights.S02E07.1080p.WEB.h264-GRP", "SABnzbd",
                       "No files found are eligible for import", "warn", ["importBlocked"]),
         StuckDownload("sab8", [42, 43], ["Kitchen Rivals S08E11", "Kitchen Rivals S08E12"], "Kitchen.Rivals.S08.1080p.WEB.h264-GRP",
                       "SABnzbd", "Download failed: aborted, cannot be completed", "bad", ["failedPending"])]
wstatus.ArrQueue.stuck = lambda self: STUCK if self.service == "sonarr" else []
wstatus.ArrQueue.health = lambda self: []
status_routes.check_all = fake_check_all

# ---------------------------------------------------------------- trash guides
fake_arr = G.FakeArr()
trash_guides.latest_commit = lambda *a, **k: G.COMMIT
trash_guides.download = lambda commit, *a, **k: G.GUIDE
trash_guides.ArrSettings = lambda url, key, log_name: fake_arr

# ---------------------------------------------------------------- the app
settings = WebSettings(team_domain="", audience="", allowed_emails=frozenset(), database_path=tmp / "helperr.db",
                       secret_key="s" * 40, auth_mode="password", allow_remover_apply=True)
# ---------------------------------------------------------------- the assistant: a fake Claude
from unittest.mock import patch
from tests.test_assistant import FakeClient, Response, tool_use, THINKING
from web.assistant_actions import Plan
import web.assistant, web.assistant_tools, web.assistant_routes

ANSWER = """**The episode's file is gone from disk, and Sonarr hasn't noticed.** Plex lists S02E04 but its only version points at a file that no longer exists, so playback fails straight away.

What shows it:
- Sonarr imported `Harbor.Lights.S02E04.1080p.WEB.h264-GRP.mkv` on 12 Nov and has no deletion in its history since.
- Plex's item has one version, `/mnt/media/tv/Harbor Lights/Season 02/Harbor Lights - S02E04.mkv`, and Tautulli's last two plays of it (jordan, on the living room TV) stopped at 0%.
- Helperr's duplicate versions run #5 on 14 Nov kept the `.mp4` the converter made, but Sonarr still points at the `.mkv`.

**Fix:** rescan the series in Sonarr so it finds the `.mp4`, then refresh the episode in Plex. Both are proposed below."""
PLANS = iter([
    Plan({"media_id": 12}, "Sonarr refreshes Harbor Lights' information and rescans its folder (/data/media/tv/Harbor Lights) for files it lost track of.", "Refresh and rescan"),
    Plan({"rating_key": 48213}, "Plex refreshes the metadata of Harbor Lights – S02E04 – Low Tide and reads its files again.", "Refresh in Plex"),
])
RESULTS = {
    "find_media": '[{"service":"sonarr","id":12,"title":"Harbor Lights","year":2024,"path":"/data/media/tv/Harbor Lights"}]',
    "arr_get": '[{"id":3104,"relativePath":"Season 02/Harbor.Lights.S02E04.1080p.WEB.h264-GRP.mkv","dateAdded":"2026-11-12T03:14:00Z"}]',
    "plex_get": '{"Metadata":[{"ratingKey":"48213","title":"Low Tide","Media":[{"Part":[{"file":"/mnt/media/tv/Harbor Lights/Season 02/Harbor Lights - S02E04.mkv","exists":false}]}]}]}',
    "tautulli": '{"data":[{"user":"jordan","player":"Living Room TV","percent_complete":0},{"user":"jordan","player":"Living Room TV","percent_complete":0}]}',
    "helperr_query": '{"columns":["id","finished_at"],"rows":[[5,"2026-11-14 04:10"]]}',
}
fake_claude = FakeClient([])
patch("web.assistant.check", lambda settings, params: next(PLANS)).start()
patch("web.assistant_tools.run_tool", lambda ctx, name, args: (RESULTS.get(name, "[]"), False)).start()
patch("web.assistant_routes.perform", lambda *a: "Sonarr started RefreshSeries (command 8812, queued)").start()

app = create_app(settings, run_job=fake_job, run_scheduler=False, lookups=Lookups(), assistant_client=fake_claude)
engine = app.state.engine
TOKEN = ""

def with_auth(inner):
    async def wrapped(scope, receive, send):
        if scope["type"] == "http" and not scope["path"].startswith(("/login", "/setup")):
            scope = dict(scope)
            scope["headers"] = [*scope["headers"], (b"cookie", f"{login.SESSION_COOKIE}={TOKEN}".encode())]
        return await inner(scope, receive, send)
    return wrapped

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8790
threading.Thread(target=uvicorn.run, args=(with_auth(app),), kwargs={"port": PORT, "log_level": "warning"}, daemon=True).start()
time.sleep(3)
login.set_login(engine, "admin", "correct horse battery")
TOKEN = login.create_session(engine, "admin")
base = f"http://127.0.0.1:{PORT}"
s = requests.Session(); s.headers["Origin"] = base

store = app.state.store
def save(doc, note, secrets=None):
    v, _ = store.document()
    store.save(doc, "admin", note, v, secrets or {})

doc = {
    "settings": {"dry_run": False, "filter_time": "7d"},
    "web": {"min_free_gb": 100},
    "plex": {"baseurl": "http://192.168.1.10:32400", "empty_trash": {"max_items": 100, "max_deleted_items": 50}},
    "tautulli": {"url": "http://tautulli:8181", "public_url": "https://tautulli.example.com"},
    "seerr": {"url": "http://seerr:5055", "public_url": "https://requests.example.com"},
    "sabnzbd": {"url": "http://sabnzbd:8080"},
    "bazarr": {"url": "http://bazarr:6767"},
    "unraid": {"url": "http://192.168.1.10"},
    "autoscan": {"url": "http://autoscan:3030", "username": "autoscan"},
    "links": [{"name": "Tracearr", "url": "http://192.168.1.10:3000", "service": "plex"}],
    "radarr": {"baseurl": "http://radarr:7878", "public_url": "https://radarr.example.com", "tag": "helperr"},
    "sonarr": {"baseurl": "http://sonarr:8989", "public_url": "https://sonarr.example.com", "tag": "helperr"},
    "assistant": {"model": "claude-opus-5-5", "effort": "high", "max_tool_calls": 30},
}
SECRETS = {"radarr.apikey": "k", "sonarr.apikey": "k", "plex.token": "k", "tautulli.apikey": "k", "seerr.apikey": "k",
           "sabnzbd.apikey": "k", "bazarr.apikey": "k", "unraid.apikey": "k", "autoscan.password": "k",
           "assistant.apikey": "k"}
save(doc, "Connections", SECRETS)
doc["radarr"]["movers"] = [
    {"path": f"{M}/documentaries", "genres": ["Documentary"], "plex_library": "Documentaries"},
    {"path": f"{M}/kids", "genres": ["Animation", "Family"], "certifications": ["G", "PG"], "exclude_genres": ["Horror"]},
    {"path": f"{M}/holiday", "tags": ["christmas"]},
]
doc["radarr"]["profilers"] = [{"profile": "NoDownload", "studios": ["Hearthside Media"]}]
doc["sonarr"]["movers"] = [
    {"path": f"{T}/kids", "genres": ["Children"], "networks": ["Kidstream"]},
    {"path": f"{T}/docuseries", "genres": ["Documentary"], "exclude_genres": ["Crime"]},
]
save(doc, "Movers for documentaries, kids and holiday")
doc["sonarr"]["removers"] = [
    {"type": "episodes", "keep": 10, "tags": ["daily"], "min_age": "14d", "skip_if_watched_within": "7d"},
    {"type": "seasons", "keep": 2, "tags": ["rolling"], "min_age": "90d", "skip_if_watched_within": "30d"},
]
doc["sonarr"]["remover_settings"] = {"max_deletes": 200}
doc["radarr"]["removers"] = [{"path": f"{M}/holiday", "min_age": "730d", "skip_if_watched_within": "365d"}]
doc["radarr"]["remover_settings"] = {"max_deletes": 25}
save(doc, "Removers")
doc["sonarr"]["queue_cleanup"] = {"enabled": True, "stuck_for": "6h", "dry_run": False}
doc["radarr"]["queue_cleanup"] = {"enabled": True, "stuck_for": "6h"}
save(doc, "Stuck downloads on")

def version():
    return re.search(r'name="version" value="(\d+)"', s.get(base + "/settings").text).group(1)
s.post(base + "/settings/trash-guides/check")
s.post(base + "/settings/trash-guides/radarr", data={"version": version(), "formats": "1", "quality_sizes": "movie",
    "profile": ["HD Bluray + WEB", "SQP-1 (1080p)", "Any", "NoDownload"], "guide_0": "p-hd", "settings_0": "1",
    "scores_0": "Language: Not Original = -30000", "guide_1": "p-sqp1"})

# schedules
for name, job, cron, dry in [("Movers nightly", "movers", "0 3 * * *", False), ("Removers plan", "removers", "0 5 * * 1", False),
                             ("Empty trash", "empty_trash", "30 4 * * *", False), ("TRaSH Guides", "trash_sync", "0 6 * * *", False),
                             ("Duplicates", "duplicates", "0 7 1 * *", True)]:
    r = s.post(base + "/api/schedules", json={"name": name, "job": job, "cron": cron, "timezone": "America/New_York", "dry_run": dry, "enabled": True})
    if r.status_code >= 300: print("schedule", r.status_code, r.text[:300])

# runs, oldest first
def run(job, dry):
    r = s.post(base + f"/api/jobs/{job}", json={"dry_run": dry})
    if r.status_code >= 300: print("run", job, r.status_code, r.text[:300])
    app.state.runner.wait_idle() if hasattr(app.state, "runner") else time.sleep(2)
for job, dry in [("movers", True), ("empty_trash", False), ("movers", False), ("clear_stuck", False),
                 ("duplicates", False), ("trash_sync", False), ("removers", False)]:
    run(job, dry)
from web.db import JobRun
# spread the runs over the last days, most by their schedules, so they don't all say just now
AGO = {1: (50, "schedule", 1), 2: (29.5, "followup", None), 3: (27, "schedule", 1), 4: (8, "health", None),
       5: (26, "schedule", 5), 6: (3.2, "schedule", 4), 7: (2.1, "schedule", 2)}
with Session(engine) as db:
    for r in db.query(JobRun):
        hours, trigger, sched = AGO[r.id]
        r.created_at = r.started_at = NOW - timedelta(hours=hours)
        r.finished_at = r.started_at + timedelta(seconds={7: 64, 6: 9, 5: 41, 3: 23}.get(r.id, 4))
        r.trigger, r.schedule_id, r.requested_by = trigger, sched, None
    db.commit()

# ---------------------------------------------------------------- stats
USERS = [(11, "alex"), (12, "jordan"), (13, "sam"), (14, "taylor"), (15, "morgan"), (16, "casey"), (17, "riley")]
with Session(engine) as db:
    REQ = [("movie", "Orbit Nine", 2025), ("movie", "Night Shift", 2025), ("tv", "Harbor Lights", 2023), ("movie", "Paper Lanterns", 2025),
           ("tv", "Planet Below", 2024), ("movie", "The Quiet Field", 2024), ("tv", "Cold Case Files: Revisited", 2022),
           ("movie", "Captain Sprocket", 2024), ("tv", "Starlight Cadets", 2025), ("movie", "Deep Blue Atlas", 2024),
           ("movie", "Holiday Swap", 2025), ("tv", "Treehouse Club", 2021), ("movie", "Ashfall", 2023), ("movie", "Copper Valley", 2022),
           ("tv", "The Long Road", 2020), ("movie", "Second Wind", 2024), ("movie", "Glass Harbor", 2023), ("tv", "Borderline", 2025)]
    rid = 1
    for n in range(46):
        idx = n % len(REQ)
        mt, title, year = REQ[idx]
        uid, user = USERS[[0, 0, 1, 1, 1, 2, 3, 3, 4, 5, 6][n % 11]]
        items = 1 if mt == "movie" else rnd.choice([8, 10, 12, 22])
        avail = rnd.random() > 0.08
        watched = 0 if not avail else rnd.choice([0, 0, items, items, items // 2, 1 if items > 1 else items])
        req_at = NOW - timedelta(days=rnd.randint(3, 300))
        db.add(MediaRequest(id=rid, media_type=mt, tmdb_id=500 + idx, tvdb_id=None if mt == "movie" else 700 + idx, title=title, year=year,
                            status="approved", media_status="available" if avail else "processing", is_4k=False,
                            seasons=[] if mt == "movie" else [1], requested_at=req_at,
                            available_at=req_at + timedelta(hours=rnd.randint(1, 30)) if avail else None,
                            requester_id=uid, requester=user, requester_user_id=uid * 10, items=items, watched=watched,
                            started=max(watched, rnd.choice([0, 1])) if avail else 0, requester_plays=watched * 2,
                            last_played_at=min(NOW - timedelta(hours=3), req_at + timedelta(days=rnd.randint(1, 20))) if watched else None,
                            other_viewers=rnd.choice([0, 0, 1, 2, 3]), synced_at=NOW))
        rid += 1
    LIB = [("Movies", "movie", "Ashfall", 2023), ("Movies", "movie", "Copper Valley", 2022), ("Movies", "movie", "Second Wind", 2024),
           ("Movies", "movie", "Glass Harbor", 2023), ("Movies", "movie", "Orbit Nine", 2025), ("Movies", "movie", "Night Shift", 2025),
           ("Movies", "movie", "The Quiet Field", 2024), ("Movies", "movie", "Dust & Echoes", 2019), ("Movies", "movie", "Lanternfall", 2018),
           ("Movies", "movie", "Red Meridian", 2020), ("Documentaries", "movie", "Deep Blue Atlas", 2024),
           ("Documentaries", "movie", "Wild Coastlines", 2022), ("Kids Movies", "movie", "Puddle Jumpers", 2023),
           ("Kids Movies", "movie", "Captain Sprocket", 2024), ("Holiday", "movie", "Mistletoe Lane", 2021),
           ("Holiday", "movie", "A Snowy Inn Christmas", 2022), ("TV Shows", "show", "Harbor Lights", 2023),
           ("TV Shows", "show", "The Long Road", 2020), ("TV Shows", "show", "Borderline", 2025), ("TV Shows", "show", "Kitchen Rivals", 2014),
           ("Docuseries", "show", "Planet Below", 2024), ("Kids TV", "show", "Treehouse Club", 2021)]
    IDS = {title: i for i, (_, title, _) in enumerate(REQ)}
    for i, (lib, kind, title, year) in enumerate(LIB):
        known = IDS.get(title)
        plays = rnd.choice([0, 0, 0, 1, 3, 7, 12, 25])
        added = NOW - timedelta(days=rnd.randint(30, 900))
        last = added + (NOW - added) * rnd.random() if plays else None
        db.add(LibraryItem(kind=kind, rating_key=30000 + i, season=None, library=lib, title=title, year=year,
                           tmdb_id=500 + known if known is not None and kind == "movie" else None,
                           tvdb_id=700 + known if known is not None and kind == "show" else None,
                           added_at=added, episodes=None if kind == "movie" else rnd.choice([10, 22, 48]), plays=plays,
                           viewers=min(plays, rnd.randint(1, 4)) if plays else 0, last_played_at=last,
                           last_viewer=rnd.choice(USERS)[1] if plays else None, synced_at=NOW))
    PLAYERS = [("Roku", "Plex for Roku", "Living Room TV"), ("iOS", "Plex for iOS", "iPhone"), ("Android", "Plex for Android (TV)", "Bedroom Shield"),
               ("Chrome", "Plex Web", "Chrome"), ("tvOS", "Plex for Apple TV", "Den Apple TV"), ("Android", "Plex for Android (Mobile)", "Kids Tablet")]
    pid = 1
    for d in range(30):
        for _ in range(rnd.randint(3, 9)):
            uid, user = rnd.choice(USERS)
            plat, prod, player = PLAYERS[(uid + rnd.randint(0, 1)) % len(PLAYERS)]
            kind = rnd.choice(["movie", "episode", "episode"])
            title = rnd.choice(["Orbit Nine", "Night Shift", "Harbor Lights - S02E03", "Planet Below - S01E05", "Treehouse Club - S01E02", "Ashfall"])
            profile, vdec, adec, sdec, dr, vc = "Original", "direct play", "direct play", None, "SDR", "h264"
            dec = "direct play"
            roll = rnd.random()
            if player == "iPhone" and roll < 0.7:
                profile, vdec, dec = "4 Mbps 720p", "transcode", "transcode"
            elif player == "Living Room TV" and roll < 0.4:
                adec, dec = "transcode", "transcode"
            elif player == "Bedroom Shield" and roll < 0.45:
                vdec, dec, dr, vc = "transcode", "transcode", "HDR10", "hevc"
            elif player == "Chrome" and roll < 0.5:
                sdec, vdec, dec = "burn", "transcode", "transcode"
            elif roll < 0.15:
                dec = "copy"; vdec = "copy"
            db.add(Playback(id=pid, started_at=NOW - timedelta(days=d, hours=rnd.randint(0, 20)), user_id=uid, user=user, media_type=kind,
                            rating_key=40000 + pid, title=title, platform=plat, product=prod, player=player,
                            location="wan" if player == "iPhone" else "lan", transcode_decision=dec, details=True, quality_profile=profile,
                            container="mkv", stream_container="mkv" if dec != "transcode" else "mpegts", container_decision="direct play",
                            video_decision=vdec, video_codec=vc, stream_video_codec="h264", video_resolution="1080" if dr == "SDR" else "4k",
                            stream_video_resolution="720" if profile != "Original" else "1080", video_dynamic_range=dr, stream_video_dynamic_range="SDR",
                            audio_decision=adec, audio_codec="truehd" if adec == "transcode" else "eac3", stream_audio_codec="ac3" if adec == "transcode" else "eac3",
                            audio_channels=8 if adec == "transcode" else 6, stream_audio_channels=6, subtitle_decision=sdec,
                            subtitle_codec="pgs" if sdec else None, bitrate=18000, stream_bitrate=4000 if profile != "Original" else 18000,
                            hw_decoding=True, hw_encoding=True))
            pid += 1
    for i, (svc, key, level, text, start_h, dur_h) in enumerate([
        ("sonarr", "health:IndexerLongTermStatusCheck", "warn", "Indexers unavailable due to failures for more than 6 hours: NZBFinder", 9, None),
        ("unraid", "space:disk1", "warn", "disk1 is 91% full, over its 90% warning", 50, None),
        ("radarr", "down", "bad", "Couldn't connect to Radarr: connection refused", 30, 0.2),
        ("sabnzbd", "failed:SABnzbd_nzo_x1", "warn", "Failed download: Some.Show.S01E01.1080p (Aborted, cannot be completed)", 70, 3),
        ("plex", "down", "bad", "Couldn't connect to Tautulli: timed out", 120, 0.4),
        ("unraid", "temp:disk4", "warn", "disk4 is 51 °C, over its 50 °C warning", 100, 1.5),
        ("sonarr", "queue:sab7", "warn", "Kitchen Rivals S08E10: No files found are eligible for import", 140, 6.1),
    ]):
        started = NOW - timedelta(hours=start_h)
        db.add(HealthIncident(service=svc, key=key, level=level, text=text, started_at=started,
                              last_seen_at=started + timedelta(hours=dur_h or start_h),
                              ended_at=started + timedelta(hours=dur_h) if dur_h else None))
    for day in range(6, 0, -1):
        st = NOW - timedelta(days=day, hours=-2)
        errors = [] if day != 1 else [{"text": "Collection Error: List ID 'holiday-classics' not found", "where": "Movies › Holiday Classics", "critical": False}]
        db.add(KometaRun(started_at=st, finished_at=st + timedelta(minutes=23), run_seconds=1380,
                         counts={"collections_modified": 4, "items_added": 12, "items_removed": 3}, errors=errors,
                         version="2.2.1", latest_version="2.2.2"))
    db.commit()
for key in ("stats_sync", "library_sync", "playback_sync", "health_check"):
    save_status(engine, SyncStatus(started_at=NOW - timedelta(minutes=12), finished_at=NOW - timedelta(minutes=11),
                                   plays_read=184, requests=46, library_items=len(LIB)), key)

# a log for the Events page
logs = tmp / "logs"; logs.mkdir(exist_ok=True)
lines = []
for i, (lvl, comp, msg) in enumerate([
    ("INFO", "WEB", "Helperr 2.4.0 starting, auth mode password"),
    ("INFO", "HEALTH", "Health check: 7 services, 2 need attention"),
    ("INFO", "WEB", "Starting movers run 3 (dry_run forced: False)"),
    ("INFO", "RADARR", "Read 1,284 movies, 3 added within 7d"),
    ("INFO", "RADARR", "Moving 2 movies to /data/media/movies/documentaries"),
    ("INFO", "AUTOSCAN", "Sent 3 folders to Autoscan"),
    ("WARNING", "SONARR", "Kitchen Rivals: skipped, an episode is downloading"),
    ("INFO", "WEB", "Webhook from Radarr: movie added, Orbit Nine (2025)"),
    ("ERROR", "HEALTH", "Couldn't connect to Radarr: connection refused"),
    ("INFO", "STATS", "Stats sync: 184 new plays, 46 requests"),
    ("INFO", "PLAYBACK", "Playback sync: 12 new plays"),
    ("INFO", "WEB", "Starting trash_sync run 6 (dry_run forced: False)"),
]):
    t = (NOW - timedelta(minutes=90 - i * 7)).strftime("%Y-%m-%d %H:%M:%S,000")
    lines.append(f"{lvl} {t} [jobs.py:{100 + i}]\t {comp}\t {msg}")
(logs / "web.log").write_text("\n".join(lines) + "\n")

# assistant chats: two short ones, then the investigation the screenshots show
for q in ("Why didn't Orbit Nine download?", "Who transcoded the most this week?"):
    fake_claude.script.append(Response("end_turn", {"type": "text", "text": "Orbit Nine is waiting for a 1080p release: Radarr searched twice and found only 2160p, which the profile doesn't allow."}))
    s.post(base + "/assistant", data={"question": q})
    app.state.assistant.wait_idle()
fake_claude.script += [
    Response("tool_use", THINKING, tool_use("a", "find_media", query="harbor lights", service="sonarr")),
    Response("tool_use", THINKING, tool_use("b", "arr_get", service="sonarr", path="episodefile", params={"seriesId": 12}),
             tool_use("c", "arr_get", service="sonarr", path="history/series", params={"seriesId": 12}),
             tool_use("d", "plex_get", path="library/metadata/48213")),
    Response("tool_use", THINKING, tool_use("e", "tautulli", cmd="get_history", params={"rating_key": 48213}),
             tool_use("f", "helperr_query", sql="SELECT id, finished_at FROM job_runs WHERE job = 'duplicates' ORDER BY id DESC LIMIT 1")),
    Response("tool_use", THINKING,
             tool_use("g", "propose_action", action="sonarr_series_refresh", media_id=12, reason="Sonarr still tracks the deleted .mkv; a rescan finds the .mp4 next to it."),
             tool_use("h", "propose_action", action="plex_refresh", rating_key=48213, reason="Plex then reads the episode's files again.")),
    Response("end_turn", {"type": "text", "text": ANSWER}),
]
s.post(base + "/assistant", data={"question": "S02E04 of Harbor Lights won't play on the living room TV, it errors straight away"})
app.state.assistant.wait_idle()
from web.db import AssistantAction
with Session(engine) as db:
    first = min(a.id for a in db.query(AssistantAction))
s.post(base + f"/assistant/actions/{first}/confirm")

print("READY", base, flush=True)
while True: time.sleep(60)

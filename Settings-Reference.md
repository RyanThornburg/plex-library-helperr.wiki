Everything is edited in the app (see [[Settings]]). This page lists the names behind the forms. You'll see them in error messages (like `[[radarr.movers]] #2: ...`), in a version's diff on **Settings → History**, and in `GET`/`PUT /api/config` (see [[API]]).

Durations are written like `15m`, `12h`, `7d`. A typo is refused rather than guessed at.

## General

`[settings]` and `[web]`, on **Settings → General**.

| Key | What it does |
| --- | --- |
| `dry_run` | Preview changes without making them (default: on). Radarr, Sonarr and empty trash can each override it. |
| `filter_time` | Movers and profilers only look at media added within this window, e.g. `7d`, `12h`. Empty means the whole library. |
| `followup_delay` | How long after a live move, removal or upgrade to empty the trash (default `15m`) |
| `followup_attempts` | How many times to retry when that empty trash is blocked, `0` turns it off (default `3`) |
| `followup_lookback` | Runs and upgrades older than this aren't followed up (default `2d`) |
| `plan_max_age` | A removers, duplicates or TRaSH Guides plan older than this can't be applied (default `7d`) |
| `min_free_gb` | Warn on Status when a root folder or SABnzbd folder has less free space than this (default `100`, `0` is off) |
| `disk_full_percent` | Warn on Status's Library disk card when a disk holding Radarr/Sonarr root folders is this full, in percent (default `90`, `0` is off). It's an error once that disk would fill within 30 days at the current rate. |
| `disk_min_free_tb` | The same warning when that disk has less free space than this, in TB (default `0`, off). Either threshold warns. |

Each Radarr and Sonarr section (`[radarr]`, `[sonarr]`) also has its own `dry_run`, and a `tag` to add to everything its movers move.

## Movers

`[[radarr.movers]]`, `[[sonarr.movers]]`. Rules run in order and the first match wins. Each needs at least one of genres, tags, studios, networks or certifications. See [[Movers and Profilers]].

| Key | What it does |
| --- | --- |
| `path` | Root folder to move matches into |
| `genres` / `genre_match` | Genres to match, `any` or `all` |
| `tags` / `tag_match` | Tags to match, `any` or `all` |
| `certifications` | Ratings to match, e.g. `G`, `PG` |
| `studios` | Studios to match (Radarr only) |
| `networks` | Networks to match (Sonarr only) |
| `exclude_genres`, `exclude_tags`, `exclude_certifications`, `exclude_paths` | Skip anything with these |
| `plex_library` | Plex library to refresh after moving, when Autoscan isn't set up |

## Profilers

`[[radarr.profilers]]`, `[[sonarr.profilers]]`.

| Key | What it does |
| --- | --- |
| `profile` | Quality profile to set |
| `titles` | Titles to match |
| `studios` / `networks` | Studios (Radarr) or networks (Sonarr) to match |
| `monitored` | Also set monitored on or off. Leave empty to not change it. |

## Sonarr removers

`[[sonarr.removers]]`, picked by series tag. See [[Removers]].

| Key | What it does |
| --- | --- |
| `type` | `seasons` or `episodes` |
| `keep` | How many of the latest seasons or episodes to keep |
| `tags` | Series with any of these tags use this rule. A tag can only belong to one rule. |
| `exclude_tags` | Skip series with these tags |
| `min_age` | Required. Only remove what was first imported longer ago than this, e.g. `90d` |
| `include_specials` | Also remove specials |
| `skip_if_watched_within` | Keep anything watched within this window |
| `plex_library` | Plex library to refresh after, when Autoscan isn't set up |

## Radarr removers

`[[radarr.removers]]`, picked by root folder.

| Key | What it does |
| --- | --- |
| `path` | Required. The root folder this rule cleans up. One rule per folder. |
| `min_age` | Required. Remove movies added and released longer ago than this, e.g. `730d` |
| `exclude_tags` | Skip movies with these tags |
| `skip_if_ever_watched` | Keep anything that's ever been played |
| `skip_if_watched_within` | Keep anything played within this window |
| `plex_library` | Plex library to refresh after, when Autoscan isn't set up |

Each arr also has `[radarr.remover_settings]` / `[sonarr.remover_settings]` with `max_deletes`: if a run would delete more of its files than this, it deletes none of them.

## Empty trash

`[plex.empty_trash]`, on **Settings → Empty trash**. See [[Empty Trash]].

| Key | What it does |
| --- | --- |
| `libraries` | Which Plex libraries to empty. Empty means every movie and TV library. |
| `max_items` | Skip a library with more than this many items in the trash (default `100`) |
| `max_deleted_items` | Skip a library with more than this many fully deleted items that Helperr's removers didn't delete (default `50`) |
| `dry_run` | Override the general dry run for this job |

## Duplicate versions

`[plex.duplicates]`, on **Settings → Duplicates**. See [[Duplicate Versions]].

| Key | What it does |
| --- | --- |
| `libraries` | Which Plex libraries to check. Empty means every movie and TV library. |
| `min_age` | Skip an item whose Radarr/Sonarr file was added within this window (default `3d`, at least `1h`) |
| `max_deletes` | If applying a plan would delete more files than this, it deletes none of them (default `100`) |

Applying a plan needs `REMOVERS_ALLOW_APPLY=true`, like removers.

## Stuck downloads

`[radarr.queue_cleanup]`, `[sonarr.queue_cleanup]`, on **Settings → Stuck downloads**. See [[Stuck Downloads]].

| Key | What it does |
| --- | --- |
| `enabled` | Remove stuck downloads automatically (default off) |
| `stuck_for` | How long the health check has seen a download stuck before it's removed, at least `1h` (default `6h`) |
| `states` | Which stuck downloads to remove: `failed` (the download failed), `import_blocked` (a release of several files where some won't import, such as a season pack with a bad episode), `import_pending` (downloaded, not imported: Radarr and Sonarr also put a single file they refused here, such as one that isn't an upgrade; a TBA episode title imports by itself 48 hours after airing, so keep Sonarr's `stuck_for` over 2 days). Default `failed` and `import_blocked` |
| `method` | `client` removes it from the download client too, deleting the download; `ignore` only removes it from the queue (default `client`) |
| `blocklist` | `none`, `search` (blocklist the release and search for another) or `only` (blocklist, don't search) (default `search`) |
| `max_per_run` | Remove none when more than this are due at once. `0` means no limit (default `10`) |
| `dry_run` | List what would be removed, remove nothing. Starts on, whatever the general dry run says |

## TRaSH Guides

`[radarr.trash]`, `[sonarr.trash]`, on **Settings → TRaSH Guides**. See [[TRaSH Guides Sync]].

| Key | What it does |
| --- | --- |
| `formats` | Keep every custom format named as in the guides in line with them (default off) |
| `auto_formats` | Apply those custom format updates without review (default off, needs `formats`) |
| `quality_sizes` | The guides' quality sizes to follow: `movie`, `sqp-streaming`, `sqp-uhd`, `anime` (Radarr), `series`, `anime` (Sonarr). Empty leaves them alone |
| `profiles` | `[[radarr.trash.profiles]]` tables: `profile` (the arr's quality profile, by name), `guide` (the guide profile's trash_id), `score_set` (empty: the guide profile's), `settings` (also qualities, cutoff, minimum scores and language, default off), `scores` (your own scores, `"Custom format = score"`), `create` (imported: make the profile when the arr doesn't have one by that name, needs `settings`; default off) |

## Assistant

`[assistant]`, on **Settings → Assistant**. Its API key (`apikey`) is stored encrypted, like the connections' keys. See [[Assistant]].

| Key | What it does |
| --- | --- |
| `model` | `claude-opus-5-5` (default, investigates best), `claude-sonnet-5-5` or `claude-haiku-5-5` |
| `effort` | How hard Claude thinks before each step: `low`, `medium`, `high` (default), `xhigh` or `max`. Higher digs further and costs more |
| `max_tool_calls` | Lookups one question may make before it has to answer, 1 to 100 (default 30) |

## Connections

`[radarr]`, `[sonarr]`, `[plex]`, `[tautulli]`, `[seerr]`, `[sabnzbd]`, `[bazarr]`, `[unraid]`, `[autoscan]` and `[plex_host]`, on **Settings → Connections**. See [[Getting Started]].

Each takes an address (`baseurl` for Radarr, Sonarr and Plex, `url` for the rest) and a key (`apikey`; Plex's `token`; Autoscan's optional `username`/`password`; Plex host's optional `username`/`password` and its `mounts` and `min_free_gb`). Most also take a `public_url`, which is what the Status page links to when you're away from home. Bazarr's URL needs its base URL if it has one, e.g. `http://bazarr:6767/subs`.

Keys and passwords are encrypted with `HELPERR_SECRET_KEY` before they're saved, are never shown again, and are never in the settings document or its history. `GET /api/config` lists which are saved, and `PUT /api/config` refuses a document holding one.

`[[links]]` are the other tools under **Other links** (`name`, `url` and/or `public_url`, optional `service` to sit next to on Status).

### Autoscan path rewrites

With Autoscan set up, movers and removers send the old and new folders to Autoscan instead of refreshing whole Plex libraries. Paths are sent the way Radarr and Sonarr see them. If Plex sees them differently, add a rewrite on your Autoscan Plex target:

```yaml
targets:
  plex:
    - url: http://192.168.1.10:32400
      token: xxxxx
      rewrite:
        - from: /data/media/
          to: /mnt/media/
```

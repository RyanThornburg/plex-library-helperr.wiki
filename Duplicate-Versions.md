The **Duplicate versions** job finds movies and episodes that have more than one version in Plex and plans deleting every version that isn't the file Radarr or Sonarr tracks.

Duplicates pile up when, for example, a disk drops out, Radarr and Sonarr download everything on it again, and then the old copies come back. Plex shows both. Radarr and Sonarr only know about one.

## Setting it up

1. In Plex: **Settings → Library → Allow media deletion** on. Helperr deletes versions through Plex.
2. In Helperr: **Settings → Duplicates**.

![Duplicate versions settings](images/duplicates-settings.png)

| Setting | What it does |
| --- | --- |
| Libraries | Which Plex libraries to check. Empty means every movie and TV library. |
| Skip files added within | Skip an item whose Radarr/Sonarr file was added within this window (default 3 days, at least 1 hour), so an import in progress is left alone |
| Max deletes | If applying a plan would delete more files than this, it deletes none of them (default 100) |

## What it plans

For each Plex item with two or more versions, Helperr finds the file Radarr or Sonarr tracks (by **file name**, since Plex and the arrs often see different paths) and plans deleting the rest. It skips the item when it can't be sure:

- Radarr/Sonarr has no file for it, or it's downloading
- the tracked file was added within Skip files added within
- the tracked file isn't exactly one of Plex's versions
- a version is much longer or shorter than the tracked one (more than 10%, at least 2 minutes): it may be another episode or a different cut
- an episode version holds several episodes

Why each item was skipped is in the run's log.

## Reviewing and applying

Run **Duplicate versions** from Activity → Runs. The run lists what it would keep and delete:

![A duplicate versions plan](images/duplicates-plan.png)

Tick what to delete, **Review selected…**, then confirm. Applying reads each item from Plex again and deletes only the approved versions that are still planned.

Like [[Removers]], applying needs `REMOVERS_ALLOW_APPLY=true`, a plan younger than **Plans expire after** (Settings → General), and each plan applies once. There's no auto-approve for duplicates.

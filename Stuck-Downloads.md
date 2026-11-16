Radarr and Sonarr leave some downloads in their queue forever: a download that failed, or one that finished but won't import. Helperr can remove them for you, by hand from the Status page or automatically once they've been stuck a while.

## By hand

On [[Status]], a Radarr or Sonarr card with stuck downloads has **Remove stuck downloads…**, which opens that arr's queue page (also in the sidebar under Status while something is stuck).

![Stuck in Sonarr's queue](images/stuck-queue.png)

Tick the downloads to remove, then pick:

- **The download:** remove it from the download client too (deleting the download), or only from the queue.
- **The release:** don't blocklist, blocklist and search for a replacement, or blocklist only.

This works like Remove in Radarr's or Sonarr's own queue. Each selected download is checked again first, and one that isn't stuck any more is left alone. A season pack is one row even though the arr has a queue record per episode.

## Automatically

**Settings → Stuck downloads** has one set of options for Radarr and one for Sonarr.

![Stuck downloads settings](images/queue-settings.png)

| Setting | What it does |
| --- | --- |
| Remove stuck downloads automatically | Off until you turn it on |
| Stuck for | How long the health check has seen a download stuck before it's removed, at least 1 hour (default 6 hours) |
| Remove | Which kinds to remove: **Failed downloads**, **Import blocked** (a release of several files where some won't import, like a season pack with a bad episode), **Import pending** (see below). Default: failed and import blocked |
| Download / Release | The same choices as removing by hand |
| Max per run | Remove none if more than this are due at once (default 10, 0 = no limit) |
| Dry run | List what would be removed, remove nothing. On by default for this job, whatever the general dry run says |

How it works:

1. The health check (every 5 minutes) notes when each download got stuck.
2. Once one has been stuck for **Stuck for**, it starts a **Clear stuck downloads** run.
3. The run reads the queue fresh and removes everything that's due at once.

The queue page shows when each download will go ("Removed automatically in 5h 59m"), and the run's page lists what was removed.

![A Clear stuck downloads run](images/clear-stuck-run.png)

### When it won't remove anything

- **While Radarr or Sonarr reports** a missing root folder or mount, a download client it can't reach, or a wrong remote path mapping. Every import fails then, and the downloads aren't the problem.
- **When more than Max per run are due at once.** The run reports them as blocked, and tries again after another Stuck for.
- **For a download only flagged with a warning**, not failed or blocked. A download client hiccup can flag the whole queue.

### Import pending

Radarr and Sonarr call a single file they refused to import (not an upgrade, a sample, a title they can't match) *import pending*, not *import blocked*. Add **Import pending** to remove those too.

Sonarr imports an episode with a TBA title by itself 48 hours after it airs, so give Sonarr a Stuck for of more than 2 days if you add Import pending there.

Stuck downloads don't need `REMOVERS_ALLOW_APPLY`: they remove downloads, not media from your library.

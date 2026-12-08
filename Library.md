**Library** lists every movie, show and season in Plex with everyone's plays of it, to find what nobody watches. It needs Tautulli and Plex connected; Seerr adds who requested each item.

![Library page](images/library.png)

## Filters

| Filter | Choices |
| --- | --- |
| Show | **Never watched or stale** (the default), **Never watched** (no plays, and in Plex for at least *For* days), **Watched, but not lately** (stale: no play in the last *For* days), **Watched lately**, **Everything** |
| For | The number of days for never watched and stale (180 by default) |
| Library | One Plex library, or any |
| Type | Movies or shows |
| Requester | Someone in Seerr, **requested by someone**, **requested by no one**, or either |
| Sort | **Longest idle** (last play, else when it was added, oldest first; the default), Title, Added, Last played, Plays, Requester. **Reverse** flips it |
| TV by season | A row per season instead of per show |

## What's on it

- **By requester** and **By library** count never watched and stale items per person and per library. They count everything in the library, type and seasons you picked, whatever the Show and Requester filters say, and each number links to that list.
- **The list**: each item with its library, who requested it, when it was added and how long ago, its last play (when and who), and how many plays by how many people.

Plays count partial plays and every user. Plays of episodes that removers deleted, or of media moved to another library, still count: Helperr matches plays by Plex's own IDs, which survive a move, and by older agent IDs for plays from before late 2021.

The list shows the first rows; **Show all** lists the rest. **Download CSV** downloads every matching row.

## Keeping it up to date

The library syncs every hour along with [[Requests]] (and **Sync now** in the toolbar). The first sync reads all of Tautulli's history and can take a few minutes on a big server. It runs in the background and never holds up jobs.

The same data is at `GET /api/library` (see [[API]]).

## Growth

**Library → Growth** shows how big each Radarr and Sonarr root folder is over time, what each month added, and when each disk fills at the current rate. It needs Radarr or Sonarr connected, nothing else.

- **Disks**: each disk holding root folders (the arrs' own disk space mounts; Radarr's and Sonarr's `/data` count once when they report the same size), how full it is, how fast it's growing and how long until it's full.
- **Size**: the library at the end of each month, as a line.
- **Added each month**: the last 24 months as columns. A month that shrank (removers, deleted shows) goes below the line.
- **Root folders**: items with a file, files (Sonarr counts episodes), size, and the change over the last 30 days and the last year.

Helperr reads the arrs every 6 hours and keeps one snapshot a day for good (**Sync now** reads again). The first time it reads an arr, it also works out the past from the files the arr has now, back to the earliest date the arr knows of. A file counts from when its movie or show was added, or when it aired or was released if that was later: a file's own date resets on every upgrade and re-download. Files deleted since aren't in that estimate and an upgraded file counts at today's size, so the past reads a little smaller than it was; the page draws it dashed (the line) or lighter (the columns).

"Full in" uses the rate the library grew over the last 90 days until there's a month of snapshots, then the rate the disk's free space went down, which also counts downloads, backups and anything else on the disk. A disk past a threshold is a warning on [[Status]]'s Library disk card: set them on Settings → General (see [[Settings Reference]]).

The same data is at `GET /api/library/growth` (see [[API]]).

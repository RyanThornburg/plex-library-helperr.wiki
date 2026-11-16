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

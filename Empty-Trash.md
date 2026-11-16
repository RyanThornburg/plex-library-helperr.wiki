If Plex's **Empty trash automatically after every scan** is off (a good idea when a disk or mount can drop out), something has to empty the trash. That's this job.

Movers and removers only trigger a Plex scan. The scan moves the old files into the trash, and **Empty Plex trash** clears it, but only for libraries that look safe.

## Safety checks

Before emptying a library it checks:

- **Scanning?** A library that's scanning right now is skipped.
- **Max items in the trash.** A library with more than this many items in the trash is skipped (default 100). A missing mount makes Plex trash a whole library, and this keeps that from wiping it.
- **Max fully deleted items.** Plex's trash holds two kinds of things: old versions left by upgrades (harmless) and items with no version left at all. If more than this many items are fully gone, and Helperr's removers didn't delete them, the library is skipped (default 50).

A skipped library shows as **blocked** on the run with the reason.

![An empty trash run](images/empty-trash-run.png)

The run lists every fully deleted item it emptied, and which removers run deleted it when Helperr knows.

## Settings → Empty trash

![Empty trash settings](images/empty-trash-settings.png)

| Setting | What it does |
| --- | --- |
| Libraries | Which libraries to empty. Empty means every movie and TV library. |
| Max items | Skip a library with more items than this in the trash |
| Max fully deleted items | Skip a library with more fully deleted items than this that Helperr's removers didn't delete |
| Dry run | Override the general dry run for this job |

## The follow-up

You don't have to schedule it often. About 15 minutes after a live run moves or removes something, or after Radarr/Sonarr report an upgrade through the [[webhook|Webhooks and Kometa]], Helperr queues an empty trash by itself (trigger **followup** on the run). The wait gives Plex time to scan first.

If that run is blocked (a library was scanning, say), it tries again later. A steady stream of work can push it back, but only so far. These live under the follow-up on **Settings → General**:

| Setting | Default | What it does |
| --- | --- | --- |
| Delay | `15m` | How long after the work to empty the trash |
| Attempts | `3` | Follow-ups tried in all when they're blocked. `0` turns the follow-up off. |
| Look back | `2d` | Runs and upgrades older than this aren't followed up |

A daily schedule is still a good safety net.

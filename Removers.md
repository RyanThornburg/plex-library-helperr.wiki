Removers clean up old media:

- **Sonarr removers** delete old seasons or episodes of tagged series and keep the latest ones. Good for daily shows, talk shows and reality series nobody rewatches.
- **Radarr removers** delete old movies from a root folder. Good for a holiday or "watch once" folder.

They're the one part of Helperr that deletes media, so they're careful. **A removers run only makes a plan.** Nothing is deleted until you approve it.

## The Removers page

![Removers page](images/removers.png)

Every rule is listed with what it removes, what it keeps, its age and watch protection, and whether auto-approve is on. **Add Sonarr remover** / **Add Radarr remover** in the toolbar add rules.

**Max files deleted per run** (Sonarr) and **Max movies deleted per run** (Radarr): if a run would delete more than this, it deletes none of them. Plans waiting for review don't count.

## Sonarr rules

![A Sonarr remover](images/remover-form-sonarr.png)

| Field | What it does |
| --- | --- |
| Removes | **Whole seasons**: a season goes only when every file in it is old enough. **Episodes**: each file on its own, for daily and talk shows. |
| Keep the latest | How many seasons or episodes to always keep. Only ones with files count. Specials never count. |
| Series tagged | Series with any of these Sonarr tags use this rule. A tag can only belong to one remover. |
| Not tagged | Skip series with any of these tags (a `keep` tag, say) |
| Older than | Required. Every file must have been **first imported** longer ago than this, e.g. `90d` |
| Unless watched within | Keep anything someone watched within this window, and everything after it |
| Remove specials too | Specials (season 0) are left alone unless this is on |

Example: **Whole seasons**, keep the latest **2**, older than **90d**, on a show with seasons 1 to 5, removes seasons 1 to 3 once every file in them is over 90 days old.

How it decides, in more detail:

- **Age is the first import.** A file that was upgraded, or lost and found again (a disk dropped out, a converter rewrote it), keeps its original date, so it doesn't start the clock over.
- **Watch protection** only looks at what would be removed. Watching the newest episodes never blocks removing old ones; watching an old season keeps it and everything after it. It needs Tautulli (or Plex) to read watch history; if history can't be read, rules that use it are skipped.
- **Whole series are skipped** when the series was added more recently than Older than, has anything downloading, or Sonarr returns data that doesn't add up. Bad data is logged and skipped, never guessed at.
- **Episodes are unmonitored first**, so Sonarr doesn't download them again. If unmonitoring fails, nothing is deleted.

## Radarr rules

![A Radarr remover](images/remover-form-radarr.png)

| Field | What it does |
| --- | --- |
| Root folder | Required. The folder this rule cleans up. One rule per folder. |
| Older than | Required. A movie goes once it was both added to Radarr and released longer ago than this, e.g. `730d` |
| Not tagged | Skip movies with these tags |
| Watched movies | Remove them anyway, keep anything **ever** played, or keep anything played **within** a window |

Plays come from Tautulli, so watch options need Tautulli connected. A movie that Plex doesn't have, or whose plays can't be read, is kept. The movie is deleted from Radarr with its files, without an import exclusion, so it can be requested again.

## Reviewing a plan

Run **Removers** from Activity → Runs (or on a schedule). When it finishes, the Activity badge shows a plan is waiting. Open the run:

![A removers plan waiting for review](images/removers-plan.png)

Each row is a series or movie: which rule picked it, what would be removed, and the files (click to unfold). Tick what should go:

![Picking removals](images/removers-review.png)

**Review selected…** shows exactly what will be deleted, per arr, with its `max_deletes`:

![Confirming removals](images/removers-apply.png)

**Delete N files** queues an apply run. It doesn't trust the old plan: every selected series and movie is **planned again from fresh data**, and only what you approved and is still eligible is removed. Anything watched, replaced, downloading or no longer old enough since the plan was made is skipped and reported as blocked. A season with a file replaced since is kept whole.

Rules for plans:

- A plan can be applied once.
- A plan older than **Plans expire after** (Settings → General, 7 days by default) can't be applied. Run removers again for a fresh one.
- Nothing is deleted unless the container has `REMOVERS_ALLOW_APPLY=true`. Without it, the run page says why it can't apply.

## Auto-approve

Once you trust a rule, **Auto-approve…** on the Removers page lets its removals skip review:

![Turning on auto-approve](images/auto-approve.png)

- Only runs that aren't forced dry use it (Run…, or a schedule without Force dry run). A dry run never deletes.
- `max_deletes` still applies.
- Other rules' removals still wait for review in the same run's plan.
- Editing or deleting the rule turns its auto-approve off.
- It needs `REMOVERS_ALLOW_APPLY=true` too.

The job's mode then shows as **review with auto-approve**.

## After removing

Removed files go to Plex's trash after Plex scans (Autoscan gets the folders, or the rule's Plex library is refreshed). The follow-up empty trash clears them, and recognises them as Helperr's removals so they don't count as suspicious deletions. See [[Empty Trash]].

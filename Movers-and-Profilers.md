The **Movers & profilers** job reads every movie in Radarr and every series in Sonarr, and:

- **Movers** move what matches a rule to another root folder (Radarr/Sonarr move the files). I use them to split documentaries, kids' shows and holiday movies into their own Plex libraries.
- **Profilers** set the quality profile (and optionally monitored) of what matches. A handy trick: give some requests a profile that can never be met, and they quietly never download.

Both are on the **Movers** page, one section per arr.

![Movers page](images/movers.png)

## Arr options

At the top of each section:

- **Dry run**: on means this arr's movers and profilers only list what they would do. Turning it off asks you to confirm.
- **Tag**: a tag added to everything a mover moves, so you can find it in Radarr/Sonarr later.

**Only media added within** (Settings → General) limits runs to media added within that window, e.g. `7d`. Leave it empty to check the whole library every run.

## Movers

Rules run in order, top to bottom, and **the first match wins**: something an earlier mover matched isn't looked at by later ones. Use the arrows to reorder them.

![A mover rule](images/mover-form.png)

A mover needs a **Move to** root folder and at least one thing to match on:

| Field | Matches |
| --- | --- |
| Genres (any of / all of) | The genres in Radarr/Sonarr |
| Tags (any of / all of) | Radarr/Sonarr tags |
| Certifications | Ratings, e.g. `G`, `PG`, `TV-Y7` |
| Studios | Radarr only |
| Networks | Sonarr only |

Every filter you fill in has to match. Comparisons ignore case. Under **Skip movies with** (or series), anything with one of those genres, tags or certifications, or already in one of **In these folders**, is left alone. Media already in the target folder is skipped too.

**Plex library** is refreshed after a move when Autoscan isn't set up. With Autoscan, Helperr sends it just the old and new folders instead.

The pick lists (folders, tags, genres, profiles, Plex libraries) come from Radarr, Sonarr and Plex, cached for 10 minutes. **Reload** fetches them again.

### Preview

**Preview matches** shows what the rule matches right now, without saving anything:

![Preview of a mover](images/mover-preview.png)

It counts the whole library, says how many are within your filter time (only those would move on the next run), and leaves out what earlier movers would claim first.

## Profilers

![A profiler rule](images/profiler-form.png)

| Field | What it does |
| --- | --- |
| Profile | The quality profile to set |
| Titles | Titles to match |
| Studios / Networks | Studios (Radarr) or networks (Sonarr) to match |
| Monitored | Also set monitored on or off. Leave it as is to not change it. |

## After a move

A live run moves the files through Radarr/Sonarr, then:

1. With **Autoscan** connected: sends the old and new folders to Autoscan, which tells Plex to scan just those. Paths are sent the way Radarr and Sonarr see them; if Plex sees them differently, add a rewrite to your Autoscan Plex target.
2. Without Autoscan: refreshes each mover's Plex library.

Plex puts the old copies in its trash. With "Empty trash automatically after every scan" off in Plex, Helperr empties it later. See [[Empty Trash]].

## Running movers as soon as something is added

With the Radarr/Sonarr webhook set up, adding a movie or series starts a movers run right away, so it lands in the right folder before anything downloads. See [[Webhooks and Kometa]].

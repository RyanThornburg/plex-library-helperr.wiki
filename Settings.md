Everything is set up in the app; there's no config file to edit. **Settings** in the sidebar opens these pages:

| Page | What's there | More |
| --- | --- | --- |
| General | Dry run, which media runs look at, the follow-up empty trash, plan expiry, low disk space | Below |
| Connections | Each service's address and key, with Test; links to other tools | [[Getting Started]] |
| Empty trash | Which libraries, safety limits, dry run | [[Empty Trash]] |
| Duplicates | Which libraries, minimum age, max deletes | [[Duplicate Versions]] |
| Stuck downloads | Auto-remove for Radarr and Sonarr | [[Stuck Downloads]] |
| TRaSH Guides | What each arr follows | [[TRaSH Guides Sync]] |
| Assistant | The Anthropic API key, model, effort and lookups per question | [[Assistant]] |
| Webhook | The API key, Radarr/Sonarr and Kometa setup | [[Webhooks and Kometa]] |
| Login | Password and signed-in browsers | Below |
| History | Every saved version of the settings | Below |

Movers, profilers and removers are edited on their own pages in the sidebar. [[Settings Reference]] lists the names behind every field, as error messages and the API use them.

## General

![Settings, General](images/settings-general.png)

| Setting | What it does |
| --- | --- |
| Dry run | On: jobs only list what they'd do. Radarr, Sonarr and empty trash can each override it. Turning it off asks you to confirm. |
| Only media added within | Movers and profilers only look at media added within this window, e.g. `7d`. Empty means the whole library. |
| Follow-up empty trash: Delay, Attempts, Look back | See [[Empty Trash#the-follow-up]] |
| Plans expire after | A removers, duplicates or TRaSH Guides plan older than this can't be applied (default `7d`) |
| Low disk space below | Warn on Status when a root folder or SABnzbd folder has less free space than this many GB (default 100, 0 is off) |

Durations are written like `15m`, `12h`, `7d`. A typo is refused rather than guessed at, so a bad value can never mean "now" or "everything".

## Saving and going live

- Anything that makes a job live where it wasn't asks you to confirm first, saying which job and which arr.
- Every form remembers which version of the settings it was opened at. If something else saved in between (another tab, the API), your save is refused and the form says so, instead of quietly overwriting the other change. Reload and make yours again.
- Toolbar **Save** buttons save the whole page.

## Connections and secrets

API keys and tokens are encrypted with `HELPERR_SECRET_KEY` before they're saved, are never shown again, and are left out of the settings history. A key field left empty keeps the saved key.

**Plex's machine**, in Plex's connection, is the machine Plex runs on when that isn't Unraid, read through node_exporter (see [Plex host](Status#plex-host) for setting it up). Its username and password are optional, for when node_exporter has basic auth; **Mounts** lists the media mounts that must be there; **Low disk space below** is its own (50 GB by default), since that machine holds Plex's data, not the library. An empty URL turns it off.

If the secret key changes, the saved keys can't be read any more. The pages say which ones; enter them again.

## History

Every save is kept as a version, with who saved it and a note on what changed.

![Settings history](images/settings-history.png)

Open a version to see what changed from the one before, as a diff, and **Restore** it. Restoring saves the old settings again as a new version, so nothing is lost.

![A settings version](images/settings-version.png)

## Login

![Settings, Login](images/settings-login.png)

With password sign-in: change the password, see how many browsers are signed in and **sign out every other browser**. Changing the password signs the others out too. With Cloudflare Access this page says Access signs you in.

The page also has the command to reset a forgotten password: see [[Installation#with-a-password-the-default]].

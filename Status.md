**Status** is the landing page. It answers one question first: does anything need you?

![Status page](images/status.png)

## Reading the page

From the top:

1. **The verdict.** One line saying which services need you and for how long, each linking to its card. Under it, what's happening right now (streams, downloads, a parity check).
2. **Cards for services with problems.** A service with a warning or error gets a card with its problems first, how long each has been going on, and its key facts.
3. **Right now.** What Plex is playing (who, what, how far in, and for a transcode, why and what to change), what's downloading (Radarr's or Sonarr's title joined with SABnzbd's progress), and a running parity check.
4. **Healthy services**, one line each. Click one to unfold its facts. Unconnected services link to their Connections form.
5. **Recent problems** from the last 7 days, ongoing ones first.

The page refreshes every minute. **Pause auto-refresh** in the toolbar (or `?refresh=0`) stops that. Every service links to its own web UI; **Options** picks public or local addresses for this browser.

On a phone the sidebar folds into a menu and the cards stack:

![Status on a phone](images/status-phone.png)

## What each service reports

| Service | What it checks |
| --- | --- |
| Unraid | Array state, each disk's state, errors, temperature and fill level (against the thresholds you set in Unraid), parity checks, containers set to autostart that aren't running, Unraid's own warnings and alerts |
| Plex (through Tautulli) | Server reachable, streams and how they play, bandwidth |
| Radarr, Sonarr | Health checks, the queue (and what's stuck in it), missing and cutoff unmet counts, root folder free space |
| SABnzbd | Queue, speed, failed downloads in the last 7 days, warnings, free space |
| Bazarr | Health, wanted subtitles, throttled providers, its connection to Radarr/Sonarr |
| Seerr | Pending requests and open issues (not kept in the incident history: they are work, not faults) |
| Kometa | Its last run and its errors (see [[Webhooks and Kometa]]) |

**Low disk space** is a warning when a Radarr/Sonarr root folder or a SABnzbd folder has less free space than **Low disk space below** (Settings → General, 100 GB by default, 0 turns it off).

## Muting a problem

Each warning has a **Mute** link. A muted problem drops out of the verdict and its card goes neutral, in this browser only. The mute ends by itself once that problem clears, so you'll hear about it if it comes back. Services that are down, have stuck downloads, or too many problems can't be muted.

## Health checks and history

The same checks run in the background every 5 minutes, page open or not. Each problem becomes an **incident** with when it started, when it was last seen and when it cleared. A problem that comes back within 15 minutes continues the same incident instead of starting a new one. The sidebar badge and the header pill ("Sonarr needs you") come from the open incidents.

**Status → Incident history** shows every incident over a period you pick (24 hours to 12 months), filterable by service, with a summary per service: how many incidents, how many are ongoing, and how long it was down.

![Incident history](images/status-history.png)

Incidents are kept for a year.

## Stuck downloads

A Radarr or Sonarr card lists downloads stuck in its queue (failed, or downloaded but won't import). **Remove stuck downloads…** opens that arr's queue page. See [[Stuck Downloads]].

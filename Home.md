**Plex Library Helperr** is a web app that keeps an eye on a Plex setup (Plex, Radarr, Sonarr, SABnzbd, Seerr, Bazarr, Unraid, Kometa) and runs maintenance jobs against Radarr, Sonarr and Plex from one place.

This wiki walks through each part of the app with screenshots. The [README](https://github.com/RyanThornburg/plex-library-helperr#readme) has the short version.

![The Status page](images/status.png)

## Start here

1. [[Installation]]: run the container on Unraid (or any Docker host) and sign in.
2. [[Getting Started]]: connect your services and do your first dry runs.

## Watching your setup

- [[Status]]: what every service is doing, what needs you, and a history of problems.
- [[Stuck Downloads]]: remove downloads Radarr and Sonarr won't finish, by hand or automatically.
- [[Library]], [[Requests]], [[Playback]]: what nobody watches, who watches what they asked for, and who is transcoding and why.
- [[Assistant]]: ask Claude about a problem in plain words; it investigates your services and proposes a fix you confirm.

## Jobs

- [[Runs and Schedules]]: run any job by hand or on a schedule, and see what each run did.
- [[Movers and Profilers]]: move media to other root folders, and set quality profiles, by genre, tag, studio, network or rating.
- [[Removers]]: plan and review deleting old seasons, episodes and movies.
- [[Duplicate Versions]]: clean up extra versions Plex has of the same movie or episode.
- [[Empty Trash]]: empty Plex's trash safely when "Empty trash automatically" is off.
- [[TRaSH Guides Sync]]: keep custom formats, quality profiles and quality sizes in line with TRaSH Guides, reviewed before anything changes.

## Everything else

- [[Webhooks and Kometa]]: let Radarr, Sonarr, Kometa and Tautulli tell Helperr what happened.
- [[Settings]]: general options, connections, settings history and your login.
- [[Settings Reference]]: the names behind every setting, as in error messages and the API.
- [[Events and Logs]]: the app's own log.
- [[API]]: the JSON endpoints behind the pages.
- [[Command Line]]: run a job without the web app.
- [[Troubleshooting]]: common problems and how to fix them.

## Safety first

Helperr is built so nothing surprising happens to your library:

- A new install starts in **dry run**. Turning a job live always asks you to confirm.
- Anything that deletes media (removers, duplicate versions) only **plans**. You review the plan and pick what goes.
- Deleting also needs `REMOVERS_ALLOW_APPLY=true` on the container, which nothing in the app can turn on.
- Every settings change is kept as a version you can compare and restore.

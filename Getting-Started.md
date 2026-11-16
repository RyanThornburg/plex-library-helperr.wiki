Once you're signed in (see [[Installation]]), set things up in this order. Nothing here changes your library until you turn dry run off.

## 1. Connect your services

Go to **Settings → Connections**. Each service is one line; click it to open its form.

![Settings, Connections](images/settings-connections.png)

For each service you use, enter its address and API key (or token), then press **Test**. Radarr and Sonarr are the only ones the jobs need. The rest add to the Status page and the stats pages:

| Service | What it adds |
| --- | --- |
| Radarr, Sonarr | Movers, profilers, removers, stuck downloads, TRaSH Guides sync, their Status cards |
| Plex | Empty trash, duplicate versions, refreshing libraries after a move, the Library page |
| Tautulli | Plex's Status card (streams), watch history for removers, Library, Requests, Playback |
| Seerr | Requests, who asked for what on Library |
| SABnzbd, Bazarr | Their Status cards and downloads in the Right now band |
| Unraid | Array, disks, parity checks and containers on Status (Unraid 7.2+, a **Viewer** API key) |
| Autoscan | Scans just the folders that changed instead of whole Plex libraries |

![A connection form](images/settings-connections-radarr.png)

Things to know:

- **Public URL** is optional. It's where the Status page links to when you're away from home. On Status, **Options** picks which address links open in this browser.
- **Keys are write-only.** They're encrypted before they're saved and never shown again. Leave the field empty to keep the saved key.
- **Bazarr's URL** needs its base URL if it has one, e.g. `http://bazarr:6767/subs`.
- **Unraid's URL** is the address you open its web UI at. If Unraid redirects http to https, use the https one.
- **Other links** at the bottom adds links to tools Helperr doesn't talk to (Tracearr, say). They show up on Status next to the service you pick.

## 2. Check the Status page

Open **Status**. Every connected service should be there. If one shows an error, its card says why (wrong key, can't connect, and so on). See [[Status]].

## 3. Add your rules

- **Movers** (sidebar): rules that move media to another root folder, and profilers that set quality profiles. Every rule form has **Preview matches**, which shows what the rule would match right now without saving anything. See [[Movers and Profilers]].
- **Removers** (sidebar): rules that plan deleting old seasons, episodes or movies. See [[Removers]].
- **Settings → TRaSH Guides**: if you want your custom formats and quality profiles kept in line with TRaSH Guides. See [[TRaSH Guides Sync]].

## 4. Do some dry runs

Go to **Activity → Runs** and press **Dry run** on a job. The run's page lists every change it would have made, and its log.

![Runs page](images/runs.png)

## 5. Schedule them

**Activity → Schedules → New schedule**. New schedules force dry run until you untick it, so you can watch a few scheduled runs before they do anything. See [[Runs and Schedules]].

## 6. Go live

When the dry runs look right, turn dry run off: **Settings → General** for everything, or per Radarr/Sonarr on the **Movers** page. Helperr asks you to confirm anything that makes a job live.

Removers and duplicate versions are different: they never delete without your review, and need `REMOVERS_ALLOW_APPLY=true` on the container on top of that.

## 7. Optional extras

- **Webhooks** so movers run the moment Radarr or Sonarr adds something, and Kometa reports its runs. See [[Webhooks and Kometa]].
- **Auto-remove stuck downloads.** See [[Stuck Downloads]].

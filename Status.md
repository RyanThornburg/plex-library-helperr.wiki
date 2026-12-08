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
| Unraid | Array state, each disk's state, errors, temperature and fill level (against the thresholds you set in Unraid), parity checks, containers set to autostart that aren't running, Unraid's own warnings and alerts (until you dismiss them in Unraid, or Unraid says they're over: a disk back to normal temperature or usage, a plugin's all-clear) |
| Plex | Through Tautulli: server reachable, streams and how they play, bandwidth. With Tautulli's playback webhook: someone who keeps failing to start a title (see [[Webhooks and Kometa]]). With the Plex token: each library's trash, whether Plex can read each library's newest files, remote access, and the settings Helperr relies on (see below) |
| Plex host | The machine Plex runs on, through node_exporter: media mounts, disk space, a disk gone read-only, CPU, load, memory, temperature, network (see below) |
| Radarr, Sonarr | Health checks, the queue (and what's stuck in it), missing and cutoff unmet counts, root folder free space |
| SABnzbd | Queue, speed, failed downloads in the last 7 days, warnings, free space |
| Bazarr | Health, wanted subtitles, throttled providers, its connection to Radarr/Sonarr |
| Seerr | Pending requests and open issues (not kept in the incident history: they are work, not faults) |
| Kometa | Its last run and its errors (see [[Webhooks and Kometa]]) |
| Library disk | Each disk holding Radarr/Sonarr root folders: how full it is and when it fills at the current rate, from [[Library]] → Growth's snapshots. A warning when a disk reaches **Library disk full at** (90% by default) or drops under **or free space below** (off by default), both on Settings → General; an error when it would also fill within 30 days. Also a warning when no snapshot has been taken for 2 days |

### Plex's own checks

With the Plex token saved on Settings → Connections, the Plex card also asks Plex directly. These matter most when Plex runs on its own machine and reads the media over the network, since nothing else watches that mount:

- **Trash** per library. Over Empty trash's **max items** is a warning (Empty trash skips that library); a trash holding a tenth of the library or more is an error, because that's what a missing media mount looks like after a scan.
- **Files.** Plex checks that it can read each library's three newest files. If it can't read any of them, or takes over 10 seconds (a hung mount), that's an error.
- **Settings.** "Empty trash automatically after every scan" turned on is a warning: with it on, a scan while the mount is missing removes the whole library before Empty trash can stop it. Remote access turned on but failing is a warning, since viewers away from home then go through Plex's relay (about 2 Mbps). Hardware transcoding or encoding off, and Allow media deletion off, are notes.
- **CPU transcodes.** A video transcode encoded on the CPU while hardware transcoding is on is a warning: Plex has lost its GPU (Quick Sync, NVENC), usually after a kernel, driver or Plex update.

Without Tautulli the card still works from the token alone, without streams.

### Plex host

When Plex runs on its own machine, it reads the media over the network, and nothing on Unraid can see whether that machine's mounts are healthy. The **Plex host** card reads the machine through [Prometheus node_exporter](https://github.com/prometheus/node_exporter), a small read-only agent (you don't need Prometheus itself):

- **Media mounts.** A network mount (NFS, SMB) that stops answering is an error: node_exporter gives up on a hung mount after a few seconds and says so, instead of hanging. A mount listed under **Mounts** in its connection is also an error when it isn't mounted at all.
- **Disks.** Free space against the machine's own **Low disk space below** (50 GB by default: its disk holds Plex's database, metadata and transcodes, not the media, so the library-sized threshold on Settings → General doesn't apply), and a disk Linux has remounted read-only (what it does when a disk has errors) is an error.
- **Load and memory.** A 15-minute load over twice the number of cores, or under 5% of memory available, is a warning. A CPU at 90°C or more is a warning.
- **Facts:** CPU use, load, memory, CPU temperature, network in and out, uptime. CPU use and network are averaged since the previous check, so they appear from the second check on.

#### Setting up node_exporter (Ubuntu or Debian)

1. Install it: `sudo apt install prometheus-node-exporter`. It starts at once and on every boot, listening on port 9100. Check with `curl -s http://localhost:9100/metrics | head`.
2. Debian's and Ubuntu's node_exporter leaves out every mount under `/mnt` and `/media`, which is where media mounts usually are. Tell it to include them: in `/etc/default/prometheus-node-exporter`, set

   ```bash
   ARGS="--collector.filesystem.mount-points-exclude=^/(dev|proc|run|sys|var/lib/docker/.+|var/lib/containers/storage/.+)($|/)"
   ```

   then `sudo systemctl restart prometheus-node-exporter`. `curl -s http://localhost:9100/metrics | grep 'mountpoint="/mnt'` should now list your mounts. Without this the Plex host card warns that your mounts aren't among node_exporter's.
3. Don't leave it open: anyone who can reach port 9100 can read the machine's details. Do one or both of these.
   - **A password.** Make a bcrypt hash (`sudo apt install apache2-utils`, then `htpasswd -nBC 12 "" | tr -d ':\n'`). The package doesn't create `/etc/prometheus`, so `sudo mkdir -p /etc/prometheus`, then save the hash in `/etc/prometheus/web-config.yml`:

     ```yaml
     basic_auth_users:
       helperr: <the hash>
     ```

     Let only root and node_exporter read it: `sudo chown root:prometheus /etc/prometheus/web-config.yml && sudo chmod 640 /etc/prometheus/web-config.yml`. Add `--web.config.file=/etc/prometheus/web-config.yml` to the same `ARGS` line (a space between the two options), and `sudo systemctl restart prometheus-node-exporter`. `curl -s -o /dev/null -w '%{http_code}\n' http://localhost:9100/metrics` now answers 401. In Helperr the username is `helperr` and the password the one you hashed.
   - **A firewall rule** that lets only the server running Helperr in. With ufw: `sudo ufw allow from 192.168.1.15 to any port 9100 proto tcp` (Helperr's container reaches it from its server's address). If ufw isn't on yet, allow SSH and Plex (32400) before `sudo ufw enable`.
4. In Helperr, **Settings → Connections → Plex**, under **Plex's machine**: node_exporter's URL (`http://<plex machine>:9100`), the username and password if you set one, the media mounts under **Mounts**, one per line (e.g. `/mnt/unraid/data`), and **Low disk space below** for the machine's own disk. **Test** tests Plex and the machine, then **Save**. Emptying the URL turns the machine's stats off.

**Low disk space** is a warning when a Radarr/Sonarr root folder or a SABnzbd folder has less free space than **Low disk space below** (Settings → General, 100 GB by default, 0 turns it off).

## Muting a problem

Each warning has a **Mute** link. A muted problem drops out of the verdict and its card goes neutral, in this browser only. The mute ends by itself once that problem clears, so you'll hear about it if it comes back. Services that are down, have stuck downloads, or too many problems can't be muted.

## Health checks and history

The same checks run in the background every 5 minutes, page open or not. Each problem becomes an **incident** with when it started, when it was last seen and when it cleared. A problem that comes back within 15 minutes continues the same incident instead of starting a new one. The sidebar badge and the header pill ("Sonarr needs you") come from the open incidents.

**Status → Incident history** shows every incident over a period you pick (24 hours to 12 months), filterable by service, with a summary per service: how many incidents, how many are ongoing, and how long it was down.

![Incident history](images/status-history.png)

Incidents are kept for a year.

## Backups that stop containers

Unraid's Appdata Backup plugin stops each container while it copies its appdata. Without telling Helperr, every night's backup shows up as a string of incidents: Radarr, Sonarr and Plex (Tautulli) can't be checked, containers set to autostart aren't running, Bazarr loses touch with the arrs. The plugin can run a script before and after each backup, and that script tells Helperr a backup is running.

1. In Unraid's terminal (as root), create `/mnt/user/appdata/plex-library-helperr/appdata-backup.sh`:

   ```bash
   #!/bin/bash
   # Appdata Backup runs this with pre-run before the backup and post-run after it
   case "$1" in
     pre-run)  docker exec plex-library-helperr python main.py --maintenance start "Appdata Backup" ;;
     post-run) docker exec plex-library-helperr python main.py --maintenance end ;;
   esac
   exit 0
   ```

2. Make it executable: `chmod +x /mnt/user/appdata/plex-library-helperr/appdata-backup.sh`. The plugin skips a script that isn't.
3. In **Settings → Appdata Backup**, set that path as both the **pre-run script** and the **post-run script**, and save.

Put the script next to Helperr's `config` folder, not inside it. Appdata Backup runs it as root, and the container can write to its `config` folder: a script in there could be changed from inside the container, and root would run whatever it became. Created as root one folder up, only root can change it. The script always exits 0, so it can never stop a backup. Use the container's name if yours isn't `plex-library-helperr`.

While the backup runs, and for 10 minutes after it finishes (services take a minute to answer again), the health check doesn't record services that can't be reached, stopped containers or Bazarr losing touch with an arr. The Status page says a backup is running. Anything still wrong after those 10 minutes is recorded as usual, and problems that were open before the backup carry on. If the backup never says it finished (the post-run script didn't run), it stops counting after 6 hours.

Anything else that stops containers on purpose can do the same: `--maintenance start "<what>"` before, `--maintenance end` after (see [[Command Line]]).

## Stuck downloads

A Radarr or Sonarr card lists downloads stuck in its queue (failed, or downloaded but won't import). **Remove stuck downloads…** opens that arr's queue page. See [[Stuck Downloads]].

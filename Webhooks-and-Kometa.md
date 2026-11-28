Webhooks let Radarr, Sonarr, Kometa and Tautulli tell Helperr when something happens, instead of Helperr waiting for a schedule. **Settings → Webhook** has everything to copy.

![Settings, Webhook](images/settings-webhook.png)

## The API key

Radarr, Sonarr, Kometa and Tautulli send Helperr's API key with their webhooks. It's only accepted on the webhook addresses, and all they can do is start movers and record Kometa's runs and Plex sessions. Everything else needs you to sign in.

**Regenerate** makes a new key and stops the old one working right away. Paste the new one into Radarr, Sonarr, Kometa and Tautulli.

## Radarr and Sonarr

What it does:

- **Movie added / series added** starts a movers run right away, so new media goes to the right root folder before anything downloads. Adds close together share one run.
- **An upgrade** leaves the old file in Plex's trash, so Helperr queues a follow-up empty trash once Plex has had time to scan. See [[Empty Trash]].

In Radarr and Sonarr: **Settings → Connect → + → Webhook**:

| Field | Value |
| --- | --- |
| Triggers | Radarr: **On Movie Added**. Sonarr: **On Series Add**. Both: **On File Import** and **On File Upgrade** under it (only upgrades are used, other imports are ignored) |
| URL | `http://plex-library-helperr:8080/webhooks/arr` (the container's name on the shared Docker network) |
| Method | POST |
| Headers | `X-Api-Key` = the API key (turn on Show Advanced to see the field) |
| Username / Password | Leave empty, or put the key in Password with any username instead of the header |

The **Test** button in Radarr/Sonarr should succeed without starting a run. Keep a daily movers schedule as a safety net in case a webhook is missed.

## Kometa

Kometa has no API, so it reports its runs to Helperr through its own webhooks. Settings → Webhook shows the lines to paste under `webhooks:` in Kometa's `config.yml`, with your key already in them:

```yaml
webhooks:
  run_start: http://helperr:<key>@plex-library-helperr:8080/webhooks/kometa
  run_end: http://helperr:<key>@plex-library-helperr:8080/webhooks/kometa
  error: http://helperr:<key>@plex-library-helperr:8080/webhooks/kometa
  version: http://helperr:<key>@plex-library-helperr:8080/webhooks/kometa
```

Kometa can't send headers, so the key goes in the URL as its password. Kometa sends it as a login (basic auth), not in the address, and hides the URL in its own log. Leave out `changes` and `delete`: Helperr doesn't use them, and `changes` carries posters too large to accept.

The Status page then has a **Kometa** card:

- when the last run finished, how long it took and what it changed
- Kometa's errors from that run, such as a list that no longer exists or a filter Kometa doesn't know (critical ones are errors, the rest warnings)
- a warning when no run has finished for a while. Helperr learns how often Kometa runs from the past week of runs and warns after half again the longest usual gap plus an hour. Until it has a day of runs, it assumes once a day.
- a note when a newer Kometa version is out

Kometa's problems go into the incident history like any other service's. **Forget Kometa** on Settings → Webhook deletes its stored runs if you stop using it. Runs are kept for 30 days.

## Tautulli

Someone who tries a title, can't get it to start and gives up often doesn't tell you. Tautulli's history leaves those tries out (plays under its ignore interval, 2 minutes by default), so nothing else in Helperr sees them. Tautulli still sends notifications for them, so a webhook agent can send every session to Helperr.

In Tautulli: **Settings → Notification Agents → Add a new notification agent → Webhook**:

| Field | Value |
| --- | --- |
| Webhook URL | `http://helperr:<key>@plex-library-helperr:8080/webhooks/tautulli` (Settings → Webhook has it with your key and a Copy button) |
| Webhook Method | POST |
| Triggers | **Playback Start**, **Playback Stop**, **Playback Error** |
| Data | For each of those three triggers, paste the JSON from Settings → Webhook into **JSON Data**. Leave JSON Headers empty. |

The key is the URL's password: Tautulli sends it as a login (basic auth), not in the address. The address uses the container's name, so Tautulli and Helperr need to share a Docker network; otherwise use Helperr's LAN address.

What Helperr does with it:

- A **failed start** is a session that stopped within 2 minutes having played under 30 seconds, or one Plex reported an error for.
- A title that failed **3 times** for one person, with no play of it for them since, is a warning on the [[Status]] page's Plex card. So are **4** failed starts of different titles on one person's device. The warning stays until the title (or anything on that device) plays for them, or for 3 days, and goes into the incident history like any other problem.
- [[Playback]] lists them under **Couldn't start**, and every failed start in the window under **Failed starts**.

Sessions are kept for a year.

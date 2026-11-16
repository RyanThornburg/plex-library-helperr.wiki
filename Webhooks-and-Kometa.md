Webhooks let Radarr, Sonarr and Kometa tell Helperr when something happens, instead of Helperr waiting for a schedule. **Settings → Webhook** has everything to copy.

![Settings, Webhook](images/settings-webhook.png)

## The API key

Radarr, Sonarr and Kometa send Helperr's API key with their webhooks. It's only accepted on the two webhook addresses, and all they can do is start movers and record Kometa's runs. Everything else needs you to sign in.

**Regenerate** makes a new key and stops the old one working right away. Paste the new one into Radarr, Sonarr and Kometa.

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

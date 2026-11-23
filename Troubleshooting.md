## The container won't start

Its log says why. The usual causes:

- **`HELPERR_SECRET_KEY` missing or shorter than 32 characters.**
- **Cloudflare mode half set up**: `AUTH_MODE=cloudflare` (or any `CF_ACCESS_*`/`ALLOWED_EMAILS` set) needs all of `CF_ACCESS_TEAM_DOMAIN`, `CF_ACCESS_AUD` and `ALLOWED_EMAILS`. Helperr refuses to start rather than run with sign-in half working.
- **`REMOVERS_ALLOW_APPLY` set to something other than `true` or `false`.**
- **Can't write to `/config`**: `chown 99:100` the folder on Unraid.

## I can't sign in

- **No password yet**: the setup token is in the container's log. A restart writes a new one.
- **Forgot it**: `docker exec plex-library-helperr python main.py --reset-login`. See [[Installation]].
- **Locked out**: five wrong passwords within 15 minutes lock sign-in until the first of them is 15 minutes old (15 minutes at most; the page says how long is left). Restarting the container clears it. Behind a reverse proxy everyone shares that count, since Helperr can't trust a forwarded address.
- **Cloudflare mode**: check the Access application's AUD tag matches `CF_ACCESS_AUD`, and your email is in `ALLOWED_EMAILS`. Denials are logged on Events, with the reason.

## A connection test fails

- **"Connection refused" or a timeout**: the address can't be reached from inside the container. Don't use `localhost`; use the server's IP or the container name, and put Helperr on the same Docker network as the *arrs.
- **401 / 403**: wrong API key.
- **Bazarr returns its web page**: add its base URL, e.g. `http://bazarr:6767/subs`.
- **Unraid redirects**: use the https address Unraid redirects to. The key needs the Viewer role, and Unraid 7.2 or later.

## A saved key can't be read

The saved keys were encrypted with a different `HELPERR_SECRET_KEY`. Put the old key back, or enter the keys again on Connections.

## A run did nothing

- Check its **mode** on the run's page: a dry run only lists.
- **Movers**: **Only media added within** (Settings → General) limits runs to recently added media. Preview the rule to see what it matches in the whole library.
- **Removers**: the run's log says why each series or movie was skipped (too new, downloading, watched recently, bad data).

## A plan can't be applied

The run's page says why:

- **`REMOVERS_ALLOW_APPLY` is off** (removers and duplicates only). Set it to `true` on the container and restart.
- **The plan is too old**: older than Plans expire after (7 days by default). Run the job again.
- **Already applied**: each plan applies once.

Changes that are **blocked** on the apply run were planned again from fresh data and no longer matched what you approved. That's the safety net working; the detail says what changed.

## Empty trash keeps being blocked

The run says which check stopped it. **Scanning** clears on its own (the follow-up tries again). **Max items** or **Max fully deleted items**: look at the library in Plex first. A large trash often means a mount or disk dropped out, and emptying it would delete everything Plex thinks is gone. Once you're sure, raise the limit for one run, then put it back.

## Duplicate versions can't delete

Turn on **Allow media deletion** in Plex (Settings → Library). Plex answers 401 without it, and the run says so.

## The Status page shows a service as down, but it's fine

The check runs from inside the container, so it's the container's view of the network. Open the service's card for the exact error. A brief blip clears on the next check; the incident history shows how long it lasted.

## Services show as down every night

That's usually Unraid's Appdata Backup stopping each container while it backs it up. Set up its pre-run and post-run script so Helperr knows when a backup is running: see [Backups that stop containers](Status#backups-that-stop-containers).

## Library, Requests or Playback are empty

They need Tautulli (and Plex; Requests also needs Seerr), and the first sync can take a few minutes on a big server. The page names any connection it's missing and when it last synced. **Sync now** runs one straight away; errors show on the page and in Events.

## The Assistant

- **There's no Ask button:** add an Anthropic API key on Settings → Assistant. The button shows on every page except the Assistant page itself.
- **"Your credit balance is too low":** the key's Anthropic account needs credits (Billing in the Anthropic Console). API use isn't covered by a Claude.ai subscription.
- **The answer appears all at once instead of as it's written:** something between your browser and Helperr (a proxy or tunnel) is holding back the live updates. The chat notices and checks every 3 seconds instead, so it still works.
- **A proposed fix can't be confirmed:** it was proposed over a day ago. Ask again for a fresh look.

## Still stuck?

Open an [issue](https://github.com/RyanThornburg/plex-library-helperr/issues) with your version (bottom of the sidebar), what you expected, and what happened. Check logs for keys, addresses and names you don't want public before pasting them.

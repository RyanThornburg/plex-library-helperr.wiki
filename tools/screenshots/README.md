# Wiki screenshots

Not a wiki page: the scripts that take the wiki's screenshots. They run the real web app on made-up data (fake Radarr/Sonarr/Plex, seeded runs, stats and health history), so nothing touches a real library.

From a checkout of the main repo (after `uv sync`):

```bash
tools/screenshots/restart.sh          # starts the app on made-up data at http://127.0.0.1:8790
uv run --no-project --with playwright python tools/screenshots/shots.py images [name ...]
```

`shots.py` uses Playwright's Chromium (`playwright install chromium`), or the browser at `$CHROME`. `restart.sh` expects the main repo at `../plex-library-helperr`.

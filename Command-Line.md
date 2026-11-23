`main.py` can run one job and exit, without the web app. It uses the web app's database, so it needs the same `/config` folder and `HELPERR_SECRET_KEY`.

```bash
python main.py                  # movers and profilers
python main.py --remove         # removers (plans only, never deletes from here)
python main.py --duplicates     # duplicate versions (plans only)
python main.py --empty-trash    # empty Plex trash
python main.py --serve          # the web app
python main.py --reset-login    # forgot the web app's password
python main.py --maintenance start "Appdata Backup"   # a backup is stopping containers
python main.py --maintenance end                      # ...and it's finished
```

`--maintenance` doesn't run a job: it tells the web app's health check that something is stopping containers on purpose, so it doesn't record them as problems until 10 minutes after `end` (6 hours at most without one). It's meant for a backup's pre-run and post-run scripts; see [Backups that stop containers](Status#backups-that-stop-containers).

Each run logs a summary and exits with status 1 if anything failed.

## In Docker

Inside the running container:

```bash
docker exec plex-library-helperr python main.py --empty-trash
```

Or add a second container from the same image with the job as its Post Arguments (`--empty-trash`, say), the same `/config` path and variables, and Autostart off, then start it whenever you want the job to run.

Runs started this way aren't on the Runs page; their log is in `/config/logs/log.log`. For anything regular, a schedule in the web app is simpler.

## From source

Needs Python 3.14 and [uv](https://github.com/astral-sh/uv):

```bash
uv sync
uv run main.py --serve
uv run pytest tests/
```

Set `DATA_DIR` to keep `helperr.db` and `logs/` somewhere other than the repo.

Helperr keeps its own log, like Sonarr's and Radarr's System → Events and Logs. Both are under **Activity**.

## Events

![Events](images/events.png)

Each line of the log, newest first: its level, when, which part of the app (`WEB`, `HEALTH`, `RADARR`, `SONARR`, `PLEX`...) and what happened. A line with more to it (a traceback, say) unfolds.

- **Level** shows that level and worse: info, warning or error.
- **HTTP requests** adds the web server's access lines, left out by default.

Each run's own log is also on its page under Activity → Runs, which is usually the quicker place to look.

## Log files

![Log files](images/logs.png)

Download the log files: `web.log` and the older `web.log.1`, `web.log.2` it rotates into. They're also in `/config/logs` on the server.

## Secrets in logs

API keys and tokens Helperr knows about are redacted from every log line, run log and error message it stores or shows, and again when a page reads an old line. URLs in errors are cut to their path. Even so, check logs for anything private (addresses, titles, usernames) before posting them in an issue.

Most pages have a matching JSON endpoint under `/api/...`. They need the same sign-in as the pages: a browser session (password mode) or Cloudflare Access. There's no separate API token yet, and no `/docs` page on purpose.

Requests that change something (`POST`, `PUT`, `DELETE`) must come from the app's own origin, so they can't be triggered from another site.

## Jobs and runs

| Endpoint | What it does |
| --- | --- |
| `POST /api/jobs/{job}` | Start a job. Body `{"dry_run": true}` (the default) or `false`. `409` if it's already queued or running. Jobs: `movers`, `removers`, `duplicates`, `empty_trash`, `clear_stuck`, `trash_sync` |
| `GET /api/runs` | Recent runs |
| `GET /api/runs/{id}` | One run with its result |
| `POST /api/runs/{id}/apply` | Apply a plan. Removers/duplicates: `{"items": ["sonarr:1", "radarr:2"]}`. TRaSH Guides: the change keys, plus `"parts": {key: [row ids]}` to apply part of one. `422` with `error` when refused |

## Schedules

| Endpoint | What it does |
| --- | --- |
| `GET /api/schedules`, `POST /api/schedules` | List or create. New schedules default to dry run. |
| `GET/PUT/DELETE /api/schedules/{id}` | Read, change or delete one. `422` with `errors` when invalid |

Body: `{"name", "job", "cron", "timezone", "dry_run", "enabled"}`.

## Removers

| Endpoint | What it does |
| --- | --- |
| `GET /api/removers` | The remover rules and their auto-approve state |
| `POST /api/removers/auto-approve` | `{"rule", "enabled"}`. Turning on needs the rule in the settings |

## Settings

| Endpoint | What it does |
| --- | --- |
| `GET /api/config` | The settings document, its version, and which secrets are set (never their values) |
| `PUT /api/config` | `{"version", "config", "confirm_live"}`. `409` if the version isn't current, `422` if invalid. Secrets are refused here (set them on Connections), and a change that makes a job live needs `"confirm_live": true` |
| `GET /api/config/versions`, `GET /api/config/versions/{id}` | Settings history |
| `POST /api/config/versions/{id}/restore` | Restore a version |

## Status and stats

| Endpoint | What it does |
| --- | --- |
| `GET /api/status` | Every service's status and the Right now band. `503` when the settings can't load |
| `GET /api/status/history` | Incidents. `days` (1, 7, 30, 90, 365), `service` |
| `GET /api/status/{radarr\|sonarr}/queue` | Stuck downloads |
| `POST /api/status/{radarr\|sonarr}/queue/remove` | `{"downloads", "method", "blocklist"}` |
| `GET /api/library` | The Library page's rows, with the same filters as the page |
| `GET /api/library/growth` | Library → Growth: the library's size, every root folder, each month's size and what it added (`estimated` for the worked-out past), and each disk's free space, growth a day and `days_left` |
| `GET /api/requests`, `GET /api/requests/users` | Requests and per-requester totals. `user`, `type`, `progress`, `min_days`, `period` (`year`, `last_year`, `30d`, `90d`, `365d`, `all`, `custom` with `since`/`until`) |
| `GET /api/playback` | The Playback report, with `failed_starts`. `window`, `user` |
| `GET /api/events` | Log events. `level`, `requests`, `page` |

Invalid filters return `422` with what's wrong.

## Assistant

| Endpoint | What it does |
| --- | --- |
| `POST /api/assistant` | Ask: `{"question": "...", "chat_id": 3}` (leave out `chat_id` for a new chat). `202` with `{"chat_id"}`, `409` while that chat is answering |
| `GET /api/assistant` | Recent chats |
| `GET /api/assistant/{id}` | A chat: status, questions, answers, lookups and proposals |
| `POST /api/assistant/{id}/stop` | Stop the question it's answering, after its current step |

Proposed fixes are confirmed on the page only. See [[Assistant]].

## Webhooks

`POST /webhooks/arr`, `POST /webhooks/kometa` and `POST /webhooks/tautulli` are the only addresses that take the app's API key instead of a sign-in. See [[Webhooks and Kometa]].

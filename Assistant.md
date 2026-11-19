The **Assistant** lets you ask Claude about a problem in plain words ("S02E04 won't play on the living room TV", "why didn't this movie download?") and it investigates your setup for you: Radarr, Sonarr, SABnzbd, Plex, Tautulli, Bazarr, Seerr and Helperr's own runs, health history and log. It tells you what it found and proposes a fix when there's one it can make. Nothing changes until you confirm it.

![An investigation on the Assistant page](images/assistant.png)

## Setting it up

The Assistant uses Anthropic's API, so it needs an API key:

1. Create a key at [console.anthropic.com](https://console.anthropic.com/settings/keys). API use is billed per question to that account, separately from a Claude.ai subscription. A dedicated key in its own workspace with a spend limit keeps the cost capped.
2. Paste it on **Settings → Assistant**, click **Test**, then **Save**. The key is stored encrypted, like the connections' keys, and never shown again.

![Settings, Assistant](images/assistant-settings.png)

| Setting | What it does |
| --- | --- |
| Model | Claude Opus 5.5 (the default) investigates best. Sonnet 5.5 costs about half as much; Haiku 5.5 is far cheaper but weaker at digging. |
| Effort | How hard Claude thinks before each step: low, medium, high (the default), xhigh or max. Higher digs further and costs more. |
| Lookups per question | After this many lookups Claude has to answer with what it found (default 30). This caps what one question can cost. |

**Turn off** removes the key and hides the Assistant.

## Asking

Once it's set up, an **Ask** button sits at the bottom right of every page. It opens the chat as a popup that stays open, on the same chat, as you move between pages. **Expand** opens the chat on the Assistant page, which lists every chat.

![The chat popup over the Status page](images/assistant-popup.png)

- Press **Enter** to send and **Shift+Enter** for a new line.
- While Claude works, the line under your question says what it's looking up ("Looking up Sonarr episodefile?seriesId=12 · 3 lookups so far"). The answer appears as Claude writes it.
- You can write your next question while it works. **Stop** ends the question after the step it's on; the chat carries on from there.
- If an answer comes while the popup is closed, the button says **Answer ready**.
- Every lookup is folded under the answer ("8 lookups"), with what Claude asked and what came back, so you can check its work.
- Follow-up questions keep the context of the chat, including what became of fixes you confirmed or dismissed.

## What Claude can read

It reads on its own, without asking:

- **Radarr and Sonarr:** media, files, history, queue, logs, health, wanted lists. Never their indexer, download client or notification settings, which hold other services' keys.
- **Plex:** libraries, items, their versions and files, sessions. Never a scan or refresh.
- **Tautulli:** play history and stream details (why a play transcoded).
- **SABnzbd:** queue, history and warnings.
- **Bazarr:** each episode's and movie's subtitles, what's wanted, history, providers and health.
- **Seerr:** requests and reported issues.
- **Helperr:** the Status page's check, the log, and read-only queries of its database (runs, plays, playback, requests, health incidents). Never the login, sessions, keys or the webhook key.

## Proposed fixes

When Claude finds a fix it can make, it proposes it as a card under its answer, with a button that says what happens:

| Fix | Button |
| --- | --- |
| Search for episodes, a season or a movie | Search for 2 episodes, Search season 3, Search for the movie |
| Refresh and rescan a series or movie | Refresh and rescan |
| Remove a stuck download from Radarr's or Sonarr's queue, optionally blocklisting it | Remove the download (red) |
| Refresh an item in Plex | Refresh in Plex |

The card's description is written by Helperr from the services' own data, not by Claude, so it always says what the button really does. A proposal expires after a day: ask again for a fresh look. **Nothing Claude can propose deletes library media**; removing a download takes it out of the queue, like the [[Stuck Downloads]] page does.

## What leaves your network

Your questions, and what Claude reads to answer them (titles, file names and paths, release names, Plex usernames, plays, log lines), are sent to Anthropic's API. Helperr removes its keys and tokens from everything first, and cuts web addresses to their host, which also removes indexer keys from download links.

Chats are kept for 90 days after their last question. Delete one with **Delete chat** on its page.

## From the API

| Endpoint | What it does |
| --- | --- |
| `POST /api/assistant` | `{"question": "...", "chat_id": 3}` (leave out `chat_id` for a new chat). Answers `202` with `{"chat_id"}` |
| `GET /api/assistant` | Recent chats |
| `GET /api/assistant/{id}` | A chat: its status, questions, answers, lookups and proposals |
| `POST /api/assistant/{id}/stop` | Stop the question it's answering |

Proposals are confirmed on the page only.

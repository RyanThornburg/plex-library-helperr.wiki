**Requests** answers: who requests what, and do they watch it? It needs Seerr and Tautulli connected (and Plex, to know what's there).

![Requests page](images/requests.png)

## By requester

A row per person: how many requests, their last one, how many reached Plex, and how many they **finished**, **started** or **haven't started**, including **not started 30 days or more** after it reached Plex. Every number links to that list.

## The request list

Each request with who made it, when, when it reached Plex, the requester's progress, their last play, and how many **others** watched it.

| Progress | Means |
| --- | --- |
| Finished | The requester watched all of it (every requested episode of a show) |
| Started | The requester played some of it |
| Not started | Nothing yet |
| Not in Plex | It never arrived (or isn't there any more) |
| No Plex user | The requester couldn't be matched to a Tautulli user |

A show's progress counts the seasons that were requested (every numbered season when none were named) and only episodes Plex has now. Requesters are matched to Tautulli users by Plex ID, then username, then email.

## Filters

- **Requested**: This year (the default, since 1 January), Last year, Last 30 or 90 days, Last 12 months, All time, or Custom dates.
- **Requester**, **Type**, **Progress**.
- **In Plex for at least** N days: leave out what only just arrived.

Declined requests are left out. The list shows the first requests; **Show all** lists the rest.

## Syncing

Requests sync every hour in the background (and with **Sync now**). The same data is at `GET /api/requests` and `GET /api/requests/users`.

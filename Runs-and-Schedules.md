Everything Helperr does to your library is a **job**, and every time a job runs it's kept as a **run** with what it changed and its log. Both live under **Activity**.

## The jobs

| Job | What it does | Page |
| --- | --- | --- |
| Movers & profilers | Moves media to other root folders, sets quality profiles | [[Movers and Profilers]] |
| Removers | Plans deleting old seasons, episodes and movies | [[Removers]] |
| Duplicate versions | Plans deleting extra Plex versions | [[Duplicate Versions]] |
| Empty Plex trash | Empties Plex's trash, safely | [[Empty Trash]] |
| Clear stuck downloads | Removes downloads stuck in the Radarr/Sonarr queue | [[Stuck Downloads]] |
| TRaSH Guides sync | Plans bringing custom formats, profiles and sizes in line with TRaSH Guides | [[TRaSH Guides Sync]] |

Only one job runs at a time. Others wait their turn in the queue, and a job that's already queued or running can't be started again.

## Activity → Runs

![Runs page](images/runs.png)

The **Jobs** table shows each job's mode, when it next runs (and which schedule runs it), and how its last run went. "Review the plan" means a plan is waiting for you, and the Activity badge in the sidebar counts those too.

Each job has two buttons:

- **Dry run** runs it right away with dry run forced on. Nothing changes.
- **Run…** asks first, saying exactly what this run will do with your current settings.

![Run confirmation](images/run-confirm.png)

### Modes

Every job and run has one of these, shown as a tag:

| Mode | Means |
| --- | --- |
| dry run | Lists what it would do, changes nothing |
| live | Makes the changes |
| live for some *arrs | Live for Radarr or Sonarr, dry for the other |
| plan for review | Makes a plan for you to approve (removers, duplicates, TRaSH Guides) |
| review with auto-approve | Removers with some rules set to delete without review |
| apply plan | A run applying a plan you approved |

## A run's page

Click a run's number to see what it did: when it ran, who or what started it (you, a schedule, a webhook, the health check), every change with its status, and the run's own log.

![A movers run](images/run-movers.png)

Each change has a status:

- **done**: made.
- **dry run**: would have been made.
- **blocked**: a safety check stopped it (`max_deletes`, a library that's scanning, too many items in a trash...). The detail says which.
- **failed**: the service returned an error. The detail says what.

A run with errors or failed changes shows as failed, and the Activity badge counts failed runs from the last day.

A plan's run (removers, duplicates, TRaSH Guides) lists what it planned with checkboxes. See those jobs' pages for how reviewing works.

## Activity → Schedules

![Schedules](images/schedules.png)

**New schedule** opens the form:

![New schedule](images/schedule-form.png)

- **When** is a cron expression: `minute hour day month weekday`. `0 4 * * *` is daily at 04:00, `30 3 * * 1` is Mondays at 03:30, `*/30 * * * *` every half hour. `@hourly`, `@daily`, `@weekly` and `@monthly` work too.
- **Time zone** is the zone the cron's times are in. It starts as your browser's, and daylight saving is handled: when clocks go back, the repeated time runs once.
- **Force dry run** is on for new schedules. Untick it and the runs follow each job's dry run setting, listed under the checkbox.
- **Enabled**: pause a schedule without deleting it (or use Pause on the list).

A time missed while the app was down runs once when it comes back, but never for times before the app started or before the schedule was last edited.

### Suggested schedules

| Job | When | Why |
| --- | --- | --- |
| Movers & profilers | Daily (`0 3 * * *`) | A safety net. With [[webhooks|Webhooks and Kometa]] they also run the moment something is added. |
| Removers | Weekly | Makes a plan, which waits for your review |
| TRaSH Guides sync | Daily | You hear about guide updates through the Activity badge |
| Duplicate versions | Monthly | Duplicates build up slowly |
| Empty Plex trash | Daily, or rely on the follow-up | See [[Empty Trash]] |

You don't need to schedule **Clear stuck downloads**: the health check starts it when a download is due.

The **TRaSH Guides sync** keeps Radarr's and Sonarr's custom formats, quality profiles and quality sizes in line with [TRaSH Guides](https://trash-guides.info/), like Recyclarr or Notifiarr's sync. The difference: every change is **planned for your review first**, and you can take part of a change and leave the rest.

What it never does:

- delete anything (custom formats, profiles or qualities)
- touch custom formats or profiles the guides don't name, or that you haven't linked
- change a profile you haven't linked to a guide profile

Applying a plan doesn't need `REMOVERS_ALLOW_APPLY`, since nothing is deleted.

## How it works, in short

1. Helperr downloads the guides' data from GitHub and keeps it.
2. On **Settings → TRaSH Guides** you say what to follow for each arr, and the page shows how your arr differs from the guides right now.
3. The **TRaSH Guides sync** job plans those differences.
4. You tick what to apply on the run's page and confirm.
5. Applying reads the arr again, plans again from the **same version** of the guides, and sends only changes that are still exactly as you reviewed them.

## Step 1: download the guides

Connect Radarr and/or Sonarr first ([[Getting Started]]). Then open **Settings → TRaSH Guides** and press **Download the guides**.

![TRaSH Guides settings](images/guides.png)

The first download is about 25 MB, once. After that, **Check for updates** (and every sync run) only downloads when the guides' JSON has changed. The commit you have is linked at the top. If GitHub can't be reached, the last downloaded version is used.

Each arr then gets its own section, with a count of differences from the guides at the top right.

## Step 2: custom formats

![Custom formats and quality sizes](images/guides-formats.png)

**Keep custom formats in line**: every custom format in your arr that's **named as in the guides** gets the guides' conditions. This is how you pick up TRaSH's fixes, like a release group added to a regex. The page lists each one that differs, with the words its regex adds (green) or removes (struck through). Unfold one to see yours next to the guide's.

Custom formats a linked profile needs and the arr doesn't have are listed as **new custom format**, with their conditions and which profile scores them. They're added whatever this checkbox says, before the profile that needs them.

**Apply those without review** sends condition fixes straight away on each sync run, without waiting for you. New custom formats, scores and sizes still wait for review. Turning this on asks you to confirm, like making a job live.

## Step 3: quality sizes

Pick which of the guides' size sets to follow: `movie`, `sqp-streaming`, `sqp-uhd` or `anime` for Radarr; `series` or `anime` for Sonarr. Only the qualities the guides size are changed; the rest are left as they are. **Leave Radarr's alone** turns it off.

## Step 4: link your quality profiles

Under **Quality profiles**, each of your arr's profiles can **follow** a guide profile. Profiles named exactly like a guide profile are suggested for you (marked "suggested, not saved yet" until you save).

![A linked profile and its custom format table](images/guides-profile.png)

For each linked profile:

- **Follows**: the guide profile it follows, or Not linked.
- **Score set**: which of the guides' score sets to use. *The guide profile's* is usually right; pick another, `german` say, for a German profile.
- **Also its allowed qualities and their order, cutoff, minimum scores and language**: off, only scores are synced. On, the profile's qualities, their order, the cutoff ("Upgrade until"), minimum scores and (Radarr) the language follow the guide too.

What a linked profile gets:

- the guide profile's custom formats, with the guide's scores
- the guides' score for **every custom format it already scores**, even ones the guide profile doesn't list
- your own scores, which always win

Everything else in the profile is left alone.

### The custom format table

Unfold **N custom formats scored** to see every custom format the profile scores, the ones the sync would change first:

| Column | Shows |
| --- | --- |
| Radarr now | The score in your arr. `0 → -10,000` means the sync would change it to -10,000. |
| Guide | The guides' score in the chosen score set |
| Your score | Your own score, if you set one |

- An **empty** score follows the guide (its value shows greyed).
- **Type a score** to keep your own. Clicking the arr's current score copies it in, so keeping what you have is one click.
- **Clear** it to follow the guide again.
- **Score another custom format…** picks any other custom format from a list and gives it a score, so names are never typed.
- A custom format marked **added to Radarr first** doesn't exist in the arr yet; the sync adds it before scoring it.

Under the table, the profile's **settings** (upgrades allowed, upgrade until, minimum scores, language) and **allowed qualities, best first** are shown next to the guide's. When the checkbox above is off the heading says "not followed" and nothing there changes.

Unlinked profiles are folded under **N other profiles, not linked**.

Press **Save Radarr** (or Sonarr). Every save is a settings version you can compare and restore under Settings → History.

## Step 5 (optional): import a guide profile

At the bottom of each section, **Import a guide profile** lists guide profiles your arr doesn't have yet, with their qualities, cutoff, number of custom formats and score set.

![Import a guide profile](images/guides-import.png)

Tick the ones you want and **Import selected**. Importing only **links** them, marked "new, made when you apply". The next sync plans making each profile, named and set up like the guide's (qualities, cutoff, minimum scores and every custom format it scores), and adds the custom formats it needs first. Once made, it's linked like any other profile.

An import is refused if the arr already has a profile by that name; link that one instead.

## Step 6: plan the changes

Either click **Plan them for review** at the top of an arr's section, or go to **Activity → Runs** and run **TRaSH Guides sync**. The run's page lists every planned change:

![A TRaSH Guides plan](images/guides-run-open.png)

Each change shows what it does:

- **custom format** (conditions differ): the regex words added or removed, yours next to the guide's.
- **new custom format**: its conditions and which profile scores it.
- **quality profile**: only the scores that change (yours → the guide's), how many already match, your own scores kept, and the qualities or settings that differ.
- **new quality profile** (imported): what it'll be made with.
- **quality sizes**: each quality's min, preferred and max, old → new.

## Step 7: pick what to apply

Tick the changes you want. Inside a quality profile or the quality sizes, **every row has its own checkbox**, ticked by default. Untick a row to leave that score, setting or quality as it is for now. It's planned again next time.

To keep something different from the guides **for good**, set your own score in the profile's table on Settings → TRaSH Guides instead, and it stops being planned.

**Review selected…** shows what you picked:

![Confirming a TRaSH Guides plan](images/guides-apply.png)

**Apply N changes** queues an apply run. It:

1. reads the arr again,
2. plans again from the same version of the guides the plan used,
3. sends custom formats first (new ones too), then the profiles that need them,
4. sends only changes whose planned result is still exactly what you reviewed. One that changed since (you edited the profile in Radarr, say) is **blocked** and reported, and a change that's no longer needed shows as done.

A profile change applied in part is reported as "N of M left for a later plan".

A plan can be applied once, and only until it's older than **Plans expire after** (Settings → General, 7 days by default), like removers plans.

## Step 8: schedule it

Add a schedule for **TRaSH Guides sync** (daily is plenty; see [[Runs and Schedules]]). Each run plans whatever differs. When a plan is waiting, the **Activity** badge in the sidebar and **Review the plan** on the Runs page say so, so you hear about guide updates without checking.

With **Apply those without review** on, scheduled runs fix custom format conditions by themselves and leave the rest for you. A forced dry run never applies anything.

## Tips

- **Start with one profile.** Link it, look at its table, set the scores you care about, and apply. Then do the next.
- **Your own scores win.** If you deliberately score something differently from TRaSH (a custom format you hate, a language), set it in the table once and it stays.
- **Already use Recyclarr or Notifiarr?** Turn their sync off for the same arr, or they'll fight over the same settings.
- **Something looks wrong?** The run's log (on its page) and Events say what was sent and why anything was blocked. Nothing is ever deleted, so a bad apply is fixed by changing the setting back in the arr or in Helperr and applying again.

## Settings reference

One set for Radarr (`[radarr.trash]`) and one for Sonarr (`[sonarr.trash]`), as shown in `GET /api/config` and error messages:

| Key | What it does |
| --- | --- |
| `formats` | Keep every custom format named as in the guides in line with them (default off) |
| `auto_formats` | Apply those condition updates without review (default off, needs `formats`) |
| `quality_sizes` | The guides' sizes to follow: `movie`, `sqp-streaming`, `sqp-uhd`, `anime` (Radarr), `series`, `anime` (Sonarr). Empty leaves them alone |
| `profiles` | One per linked profile: `profile` (your profile's name), `guide` (the guide profile's trash_id), `score_set` (empty: the guide profile's), `settings` (also qualities, cutoff, minimum scores, language), `scores` (your scores, `"Custom format = score"`), `create` (imported: make it when the arr doesn't have it) |

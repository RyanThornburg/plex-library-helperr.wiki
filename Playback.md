**Playback** shows how Plex streamed every movie and episode once it stopped, and **why** plays transcoded, so you know what to change. It needs Tautulli.

![Playback page](images/playback.png)

## Fix these

The page leads with a short list of what to change, worst first. Transcodes are grouped by **person and device**, because a quality setting lives in one app on one device. Each row has how many of that person's plays on that device transcoded, the main cause, its current value, and the fix:

| Cause | Change to |
| --- | --- |
| Quality setting (below Original) | Original or Maximum, in that app's remote and home quality settings. If many remote players stop at the same bitrate, check Plex's Remote Access → Limit remote stream bitrate. |
| Subtitles burned in (PGS, VobSub, styled ASS) | SRT subtitles |
| HDR to SDR | An SDR version, or an HDR player |
| Video codec | An H.264 version, or a newer player |
| Resolution | A 1080p version |
| Audio | The Plex app's audio passthrough setting |

The list stops once it covers most of the transcodes. The rest are under **By device**.

A quality setting below Original transcodes any file, so the file's format, HDR and resolution only count as the cause when quality is Original. Audio only counts when the video wasn't transcoded.

## Folded sections

- **Why plays transcoded**: every cause, with a hint.
- **By user**, **By device**: transcode rate, the most common quality limit and file format, latest play.
- **File formats that transcode**: which formats (HEVC, HDR10, TrueHD, PGS subtitles...) make players transcode, and how often.
- **Recent transcodes**: play by play.

Pick a **window** (24 hours to a year, 7 days by default) and a **user** at the top.

## Right now

What's playing now, and why a current stream transcodes, is on the [[Status]] page's Right now band, with a link to that person on Playback.

## Syncing

Plays sync every 10 minutes. The first sync reads the last 30 days only: the point is where problems happen now. Plays are kept for a year. The same data is at `GET /api/playback`.

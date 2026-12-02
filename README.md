# Morning Brief

One web page that plays the newest episode of each show, in order, back to back.

Live page: https://42ultimateanswer.github.io/morning-brief/

## How it works

1. `build_brief.py` reads `feeds.json`, pulls each show's RSS feed, grabs the newest episode,
   and writes `site/index.html` plus `site/episodes.json`.
2. `make_icons.py` draws the app icons and writes the web manifest into `site/`.
3. GitHub Actions (`.github/workflows/build.yml`) runs both and publishes `site/` to GitHub Pages.

## Daily use

Tap **Play**. It plays top to bottom and moves to the next show on its own.
**+15** skips ahead 15 seconds (handy for ads). Lock screen and Bluetooth controls work.
An open page checks for a newer build every 10 minutes and swaps in fresh episodes for
anything you haven't played yet, without interrupting what's playing.
Progress is saved per device.

## Playback reliability

- **Tracking redirects are stripped.** Many feeds route audio through tracking services
  (Podtrac, Spotify's prefix, pdst.fm, pdrl.fm, etc.) before the real file. DNS filters
  that block ad/tracking domains can make those episodes hang and skip. The build saves
  the direct file as `audio` and the original link as `audio_orig`; the player uses the
  direct file and falls back to the original if it fails. Ads are still inserted by the
  audio host, and downloads still count for the show.
- **Dropped connections resume.** If a download errors or sits stuck for 20 seconds, the
  player reloads the same episode at the same spot (up to 3 tries). If the phone is offline
  with the screen off, it waits and resumes when the page is opened again.
- **Lock screen controls:** play/pause, previous/next show, skip 15 seconds where Android
  shows them, and a progress bar.
- **Finished shows** stay checked for 12 hours, so hourly shows like NPR News Now don't
  reappear as unplayed after a refresh.
- **Playback log** (bottom of the page) shows what the player did and when, including
  screen on/off. Use it to tell a blocked start from a dropped connection.

## Changing the lineup

Edit `feeds.json`. Order in the file is the play order. Each show needs a `name` and either
a `feed` (RSS URL) or an `apple_id` (the number in the show's Apple Podcasts link,
`.../id1071831261`). With only `apple_id`, the script looks up the feed URL itself.

## Schedule

The workflow runs every 10 minutes, 10:00-14:50 UTC, Monday to Friday
(5:00-9:50 AM Eastern in winter, 6:00-10:50 in summer). GitHub's scheduler can run late or
skip runs. Use **Actions > Build Morning Brief > Run workflow** to refresh any time.

GitHub turns off scheduled workflows after 60 days with no repo activity. If that happens,
re-enable it from the Actions tab.

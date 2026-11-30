# Morning Brief

One web page that plays the newest episode of each show, in order, back to back.
GitHub rebuilds it every 30 minutes on weekday mornings, so it's always current.

## Setup (one time, about 5 minutes)

1. Create a new **public** GitHub repo (free GitHub Pages needs public). Name it something like `morning-brief`.
2. Upload everything in this folder, including the hidden `.github` folder.
3. Repo **Settings > Pages > Build and deployment > Source**: pick **GitHub Actions**.
4. **Actions** tab > **Build Morning Brief** > **Run workflow**.
5. When it goes green, your page is at `https://<your-username>.github.io/morning-brief/`.
6. Open that on your phone and add it to your home screen.

## Daily use

Tap **Play**. It plays top to bottom and moves to the next show on its own.
Lock screen, Bluetooth speaker, and headphone next/previous buttons work.
Progress is saved per device, so if you switch from phone to computer, the
computer starts from the top (tap the show you want to pick up where you are).

## Changing the lineup

Edit `feeds.json`. Order in the file is the play order. Each show needs a
`name` and either a `feed` (RSS URL) or an `apple_id` (the number in the
show's Apple Podcasts link, `.../id1071831261`). With only `apple_id`, the
script looks up the feed URL itself.

## Schedule

`.github/workflows/build.yml` runs every 30 min from 5:00 to 9:30 AM Eastern
(6:00 to 10:30 during daylight time), Monday to Friday. GitHub can run
scheduled jobs a few minutes late. Use **Run workflow** to refresh any time.

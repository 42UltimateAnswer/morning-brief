#!/usr/bin/env python3
"""Build the Morning Brief page.

Reads feeds.json, grabs the newest episode from each podcast RSS feed,
and writes site/index.html: one player that plays them in order.

Shows with no "feed" in feeds.json get their feed URL from Apple's
public podcast lookup (itunes.apple.com/lookup?id=<apple_id>).
Standard library only, so nothing to install.
"""

import html
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = "MorningBrief/1.0 (personal podcast page)"
ITUNES_NS = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def lookup_feed(apple_id: int) -> str:
    data = json.loads(fetch(f"https://itunes.apple.com/lookup?id={apple_id}&entity=podcast"))
    for result in data.get("results", []):
        if result.get("feedUrl"):
            return result["feedUrl"]
    raise RuntimeError(f"Apple lookup returned no feed URL for id {apple_id}")


# Tracking redirect services that some feeds put in front of the real audio URL,
# e.g. https://pdst.fm/e/pdrl.fm/85df76/traffic.megaphone.fm/X.mp3. Each hop is one
# more server that can be slow or blocked (ad-blocking DNS often blocks them), so the
# page plays the real file directly and keeps the original as a fallback.
TRACKING_HOSTS = {
    "pdst.fm", "pdrl.fm", "prfx.byspotify.com", "play.podtrac.com", "dts.podtrac.com",
    "chrt.fm", "chtbl.com", "op3.dev", "pfx.vpixl.com", "verifi.podscribe.com",
    "mgln.ai", "arttrk.com", "claritaspod.com", "pscrb.fm",
}


def strip_tracking(url: str) -> str:
    from urllib.parse import urlsplit
    for _ in range(6):  # prefixes can be chained
        parts = urlsplit(url)
        if parts.hostname not in TRACKING_HOSTS:
            return url
        segs = parts.path.lstrip("/").split("/")
        nxt = next((i for i, seg in enumerate(segs) if "." in seg and not seg.lower().endswith((".mp3", ".m4a", ".aac"))), None)
        if nxt is None:
            return url
        url = "https://" + "/".join(segs[nxt:]) + (("?" + parts.query) if parts.query else "")
    return url


def parse_date(text):
    if not text:
        return None
    try:
        dt = parsedate_to_datetime(text.strip())
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def parse_duration(text):
    """itunes:duration can be seconds or HH:MM:SS / MM:SS."""
    if not text:
        return None
    try:
        parts = [int(float(p)) for p in text.strip().split(":")]
    except ValueError:
        return None
    seconds = 0
    for p in parts:
        seconds = seconds * 60 + p
    return seconds or None


def newest_episode(xml_bytes: bytes) -> dict:
    root = ET.fromstring(xml_bytes)
    best = None
    for item in root.iter("item"):
        enc = item.find("enclosure")
        if enc is None or not enc.get("url"):
            continue
        ep = {
            "title": (item.findtext("title") or "").strip(),
            "audio": enc.get("url"),
            "guid": (item.findtext("guid") or enc.get("url")).strip(),
            "published": parse_date(item.findtext("pubDate")),
            "duration": parse_duration(item.findtext(f"{ITUNES_NS}duration")),
        }
        # Feeds are usually newest-first, but compare dates to be sure.
        if best is None or (ep["published"] and (best["published"] is None or ep["published"] > best["published"])):
            best = ep
    if best is None:
        raise RuntimeError("no episodes with audio found in feed")
    return best


def build(config_path: Path, out_path: Path) -> int:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    episodes, failures = [], []

    for show in config["shows"]:
        name = show["name"]
        try:
            feed = show.get("feed") or lookup_feed(show["apple_id"])
            ep = newest_episode(fetch(feed))
            ep["show"] = name
            episodes.append(ep)
            print(f"OK    {name}: {ep['title']}")
        except Exception as exc:  # keep going so one bad feed doesn't kill the page
            failures.append(name)
            print(f"FAIL  {name}: {exc}", file=sys.stderr)

    built = datetime.now(timezone.utc)
    payload = [
        {
            "show": e["show"],
            "title": e["title"],
            "audio": strip_tracking(e["audio"]),
            "audio_orig": e["audio"],
            "id": e["guid"],
            "published": e["published"].isoformat() if e["published"] else None,
            "duration": e["duration"],
        }
        for e in episodes
    ]

    template = (HERE / "template.html").read_text(encoding="utf-8")
    page = (
        template.replace("{{TITLE}}", html.escape(config.get("title", "Morning Brief")))
        .replace("{{BUILT}}", built.isoformat())
        .replace("{{FAILED}}", html.escape(", ".join(failures)))
        # </ is escaped so a feed title can't close the script tag
        .replace("{{EPISODES}}", json.dumps(payload).replace("</", "<\\/"))
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(page, encoding="utf-8")
    # Same data as a separate file, so an open page can check for newer episodes.
    (out_path.parent / "episodes.json").write_text(
        json.dumps({"built": built.isoformat(), "failed": failures, "episodes": payload}),
        encoding="utf-8",
    )
    print(f"Wrote {out_path} ({len(episodes)} episodes, {len(failures)} failed)")
    return 0 if episodes else 1


if __name__ == "__main__":
    sys.exit(build(HERE / "feeds.json", HERE / "site" / "index.html"))

#!/usr/bin/env python3
"""Build podcast/feed.xml (RSS 2.0 + Apple Podcasts / Spotify itunes tags).

Reads podcast/episodes.json, measures each episode MP3 with ffprobe for the
exact duration and os.stat for the exact byte length, then writes feed.xml
next to this script.

Usage:
    python3 podcast/build_feed.py            # build feed.xml
    python3 podcast/build_feed.py --check    # build and validate feed.xml
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "episodes.json"
OUT = HERE / "feed.xml"
ITUNES_NS = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ATOM_NS = "http://www.w3.org/2005/Atom"
CONTENT_NS = "http://purl.org/rss/1.0/modules/content/"


def probe_duration_seconds(path: Path) -> float:
    """Return the audio duration reported by ffprobe."""
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def hms(seconds: float) -> str:
    total = int(round(seconds))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def rfc2822(iso: str) -> str:
    dt = datetime.fromisoformat(iso)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return format_datetime(dt)


def indent_block(text: str, n: int) -> str:
    pad = " " * n
    return "\n".join(pad + line if line else line for line in text.splitlines())


def build() -> dict:
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    p = cfg["podcast"]
    episodes = cfg["episodes"]
    if not episodes:
        raise SystemExit("episodes.json has no episodes")

    items_xml = []
    summary = []
    latest_pub = None
    for ep in episodes:
        audio_path = HERE / ep["file"]
        if not audio_path.is_file():
            raise SystemExit(f"missing audio file: {audio_path}")
        size = audio_path.stat().st_size
        dur_seconds = probe_duration_seconds(audio_path)
        dur = ep.get("itunesDuration") or hms(dur_seconds)
        url = p["baseUrl"].rstrip("/") + "/" + ep["file"].lstrip("/")
        description_html = ep["descriptionHtml"].strip()
        pub = rfc2822(ep["pubDate"])
        latest_pub = max(latest_pub, pub) if latest_pub else pub

        item = f"""<item>
  <title>{escape(ep['title'])}</title>
  <link>{escape(ep['page'])}</link>
  <guid isPermaLink="false">{escape(ep['guid'])}</guid>
  <pubDate>{escape(pub)}</pubDate>
  <description>{escape(description_html)}</description>
  <content:encoded><![CDATA[{description_html}]]></content:encoded>
  <enclosure url="{escape(url)}" length="{size}" type="audio/mpeg"/>
  <itunes:title>{escape(ep['title'])}</itunes:title>
  <itunes:summary>{escape(ep.get('summary', ''))}</itunes:summary>
  <itunes:image href="{escape(p['image'])}"/>
  <itunes:explicit>{'true' if ep.get('explicit', False) else 'false'}</itunes:explicit>
  <itunes:duration>{escape(dur)}</itunes:duration>
  <itunes:season>{int(ep.get('season', 1))}</itunes:season>
  <itunes:episode>{int(ep.get('episode', 1))}</itunes:episode>
  <itunes:episodeType>{escape(ep.get('episodeType', 'full'))}</itunes:episodeType>
  <itunes:keywords>{escape(ep.get('keywords', p.get('keywords', '')))}</itunes:keywords>
</item>"""
        items_xml.append(item)
        summary.append(
            {
                "guid": ep["guid"],
                "title": ep["title"],
                "url": url,
                "bytes": size,
                "duration_seconds": round(dur_seconds, 3),
                "itunes_duration": dur,
            }
        )

    categories = "\n".join(
        f'    <itunes:category text="{escape(c["text"])}">\n'
        f'      <itunes:category text="{escape(c["sub"])}"/>\n'
        f'    </itunes:category>'
        if c.get("sub")
        else f'    <itunes:category text="{escape(c["text"])}"/>'
        for c in p.get("categories", [])
    )

    items_block = "\n".join(indent_block(item, 4) for item in items_xml)
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
     xmlns:itunes="{ITUNES_NS}"
     xmlns:atom="{ATOM_NS}"
     xmlns:content="{CONTENT_NS}">
  <channel>
    <title>{escape(p['title'])}</title>
    <link>{escape(p['link'])}</link>
    <atom:link href="{escape(p['feedUrl'])}" rel="self" type="application/rss+xml"/>
    <language>{escape(p['language'])}</language>
    <copyright>{escape(p['copyright'])}</copyright>
    <description>{escape(p['description'])}</description>
    <lastBuildDate>{escape(latest_pub or '')}</lastBuildDate>
    <generator>{escape(p['generator'])}</generator>
    <itunes:author>{escape(p['author'])}</itunes:author>
    <itunes:subtitle>{escape(p['subtitle'])}</itunes:subtitle>
    <itunes:summary>{escape(p['description'])}</itunes:summary>
    <itunes:owner>
      <itunes:name>{escape(p['ownerName'])}</itunes:name>
      <itunes:email>{escape(p['ownerEmail'])}</itunes:email>
    </itunes:owner>
    <itunes:image href="{escape(p['image'])}"/>
    <itunes:explicit>{'true' if p.get('explicit', False) else 'false'}</itunes:explicit>
    <itunes:type>{escape(p.get('type', 'episodic'))}</itunes:type>
    <itunes:keywords>{escape(p.get('keywords', ''))}</itunes:keywords>
{categories}
{items_block}
  </channel>
</rss>
"""
    OUT.write_text(feed, encoding="utf-8")
    return {"feed": str(OUT), "bytes": OUT.stat().st_size, "episodes": summary}


def check(result: dict) -> None:
    import xml.etree.ElementTree as ET

    tree = ET.parse(OUT)
    root = tree.getroot()
    ns = {"itunes": ITUNES_NS, "atom": ATOM_NS, "content": CONTENT_NS}
    assert root.tag == "rss" and root.attrib.get("version") == "2.0"
    ch = root.find("channel")
    assert ch is not None
    required_channel = [
        "title", "link", "language", "description", "lastBuildDate",
        "itunes:author", "itunes:owner", "itunes:image", "itunes:explicit",
        "itunes:type", "itunes:category",
    ]
    for tag in required_channel:
        found = ch.find(tag, ns)
        assert found is not None, f"channel missing {tag}"
    self_link = ch.find("atom:link", ns)
    assert self_link is not None and self_link.attrib.get("rel") == "self"
    assert ch.find("itunes:owner/itunes:email", ns).text == "jwh46701@gmail.com"

    items = ch.findall("item")
    assert len(items) == len(result["episodes"])
    for item, meta in zip(items, result["episodes"]):
        enc = item.find("enclosure")
        assert enc is not None
        assert enc.attrib["url"] == meta["url"]
        assert enc.attrib["type"] == "audio/mpeg"
        assert int(enc.attrib["length"]) == meta["bytes"] == os.path.getsize(
            HERE / "episodes" / os.path.basename(meta["url"])
        )
        dur = item.find("itunes:duration", ns).text
        assert dur == meta["itunes_duration"]
        for tag in ("title", "link", "guid", "pubDate", "description",
                    "itunes:summary", "itunes:explicit", "itunes:episode"):
            assert item.find(tag, ns) is not None or item.find(tag) is not None, (
                f"item missing {tag}"
            )
        assert item.find("content:encoded", ns) is not None
    print("VALID: RSS 2.0 + itunes tags parsed, enclosure length/duration match audio")


if __name__ == "__main__":
    res = build()
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if "--check" in sys.argv:
        check(res)

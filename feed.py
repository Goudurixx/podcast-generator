"""Generate a podcast RSS feed (podcast.xml) from a YAML file (feed.yaml)."""

import argparse
import sys
import xml.etree.ElementTree as ET
from datetime import date, datetime, time, timezone
from email.utils import format_datetime

import yaml

ITUNES = "http://www.itunes.com/dtds/podcast-1.0.dtd"
DEFAULT_AUDIO_TYPE = "audio/mpeg"

CHANNEL_KEYS = ("title", "author", "description", "image", "language", "category", "link", "item")
ITEM_KEYS = ("title", "description", "published", "file", "duration", "length")


class FeedError(ValueError):
    """The YAML file cannot be turned into a valid feed."""


def require(data, keys, where):
    if not isinstance(data, dict):
        raise FeedError(f"{where}: expected a mapping of keys to values")
    missing = [key for key in keys if data.get(key) in (None, "")]
    if missing:
        raise FeedError(f"{where}: missing {', '.join(missing)}")


def join_url(base, path):
    return f"{str(base).rstrip('/')}/{str(path).lstrip('/')}"


def format_duration(value):
    # YAML 1.1 reads an unquoted 1:05:20 as a base-60 integer, i.e. seconds.
    if isinstance(value, int):
        minutes, seconds = divmod(value, 60)
        hours, minutes = divmod(minutes, 60)
        return f"{hours:02}:{minutes:02}:{seconds:02}"
    return str(value)


def format_length(value, where):
    digits = str(value).replace(",", "").strip()
    if not (digits.isascii() and digits.isdigit()):
        raise FeedError(f"{where}: length must be a file size in bytes, got {value!r}")
    return digits


def format_published(value):
    # YAML turns ISO dates into date objects; RSS wants RFC 822.
    if isinstance(value, date) and not isinstance(value, datetime):
        value = datetime.combine(value, time())
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return format_datetime(value)
    return str(value)


def add(parent, tag, text=None, **attributes):
    element = ET.SubElement(parent, tag, attributes)
    if text is not None:
        element.text = str(text)
    return element


def build_feed(data):
    require(data, CHANNEL_KEYS, "feed")
    if not isinstance(data["item"], list):
        raise FeedError("feed: item must be a list of episodes")

    link = data["link"]
    audio_type = data.get("format") or DEFAULT_AUDIO_TYPE

    rss = ET.Element("rss", {"version": "2.0", "xmlns:itunes": ITUNES})
    channel = add(rss, "channel")
    add(channel, "title", data["title"])
    add(channel, "link", link)
    add(channel, "description", data["description"])
    add(channel, "language", data["language"])
    add(channel, "itunes:author", data["author"])
    if data.get("subtitle"):
        add(channel, "itunes:subtitle", data["subtitle"])
    add(channel, "itunes:image", href=join_url(link, data["image"]))
    add(channel, "itunes:category").set("text", str(data["category"]))

    for number, episode in enumerate(data["item"], start=1):
        where = f"episode {number}"
        require(episode, ITEM_KEYS, where)
        url = join_url(link, episode["file"])

        item = add(channel, "item")
        add(item, "title", episode["title"])
        add(item, "itunes:author", data["author"])
        add(item, "description", episode["description"])
        add(item, "itunes:duration", format_duration(episode["duration"]))
        add(item, "pubDate", format_published(episode["published"]))
        add(item, "guid", url, isPermaLink="false")
        add(item, "enclosure", url=url, type=str(audio_type),
            length=format_length(episode["length"], where))

    ET.indent(rss)
    return ET.ElementTree(rss)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", default="feed.yaml")
    parser.add_argument("output", nargs="?", default="podcast.xml")
    args = parser.parse_args(argv)

    try:
        with open(args.source, encoding="utf-8") as file:
            tree = build_feed(yaml.safe_load(file))
    except (OSError, yaml.YAMLError, FeedError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    tree.write(args.output, encoding="UTF-8", xml_declaration=True)
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

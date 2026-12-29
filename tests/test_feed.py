import copy
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import feed  # noqa: E402

EXAMPLE = ROOT / "examples" / "feed.yaml"
NS = {"itunes": feed.ITUNES}


@pytest.fixture
def data():
    return copy.deepcopy(yaml.safe_load(EXAMPLE.read_text(encoding="utf-8")))


def channel_of(data):
    return ET.fromstring(ET.tostring(feed.build_feed(data).getroot())).find("channel")


def test_example_feed(data):
    channel = channel_of(data)
    item = channel.find("item")
    enclosure = item.find("enclosure")
    assert channel.findtext("title") == "My Podcast"
    assert channel.find("itunes:category", NS).get("text") == "Technology"
    assert enclosure.get("url") == "https://user.github.io/repo/audio/EP01.mp3"
    assert enclosure.get("length") == "576324"
    assert item.findtext("guid") == enclosure.get("url")


@pytest.mark.parametrize("raw, expected", [
    ("00:00:36", "00:00:36"),
    ("1:05:20", "01:05:20"),
    ("36:20", "00:36:20"),
    ("3920", "01:05:20"),
])
def test_duration_as_parsed_by_yaml(raw, expected):
    assert feed.format_duration(yaml.safe_load(raw)) == expected


@pytest.mark.parametrize("raw, expected", [
    ("Thu, 12 Jan 2023 18:00:00 GMT", "Thu, 12 Jan 2023 18:00:00 GMT"),
    ("2023-01-12", "Thu, 12 Jan 2023 00:00:00 +0000"),
    ("2023-01-12T18:00:00Z", "Thu, 12 Jan 2023 18:00:00 +0000"),
])
def test_published_as_parsed_by_yaml(raw, expected):
    assert feed.format_published(yaml.safe_load(raw)) == expected


def test_length_accepts_thousands_separators(data):
    data["item"][0]["length"] = "576,324"
    assert channel_of(data).find("item/enclosure").get("length") == "576324"


def test_length_rejects_text(data):
    data["item"][0]["length"] = "5 MB"
    with pytest.raises(feed.FeedError, match="episode 1: length"):
        feed.build_feed(data)


def test_optional_keys(data):
    del data["subtitle"], data["format"]
    channel = channel_of(data)
    assert channel.find("itunes:subtitle", NS) is None
    assert channel.find("item/enclosure").get("type") == "audio/mpeg"


def test_missing_key_names_the_episode(data):
    del data["item"][0]["file"]
    with pytest.raises(feed.FeedError, match="episode 1: missing file"):
        feed.build_feed(data)


def test_main_reports_errors_without_traceback(tmp_path, capsys):
    assert feed.main([str(tmp_path / "nope.yaml"), str(tmp_path / "out.xml")]) == 1
    assert "error:" in capsys.readouterr().err


def test_main_writes_file(tmp_path):
    output = tmp_path / "podcast.xml"
    assert feed.main([str(EXAMPLE), str(output)]) == 0
    assert ET.parse(output).getroot().tag == "rss"

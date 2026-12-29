# podcast-generator

A GitHub Action that turns a YAML file into a podcast RSS feed (`podcast.xml`) and commits it back to the repository.

> Course exercise. Built to learn how podcast feeds and GitHub Actions fit together. It is not a production tool.

## What it does

1. Reads `feed.yaml` (podcast metadata and a list of episodes) from the repository root.
2. Writes an RSS 2.0 file with the iTunes namespace to `podcast.xml`.
3. If the feed changed, commits `podcast.xml` as `🤖 : Update Feed` and pushes it to the branch the workflow runs on.

Audio files and artwork stay in the repo. Every enclosure and image URL is built as `link` + `file` (or `image`) from `feed.yaml`, so the feed works once the repository is served over HTTP, for example with GitHub Pages.

## How the Action works

- `action.yml` declares a Docker action (`runs: using: docker`) with two inputs, `name` and `email`, which default to the workflow actor.
- `Dockerfile` builds a small image (Python 3.13, PyYAML, git) and copies in `feed.py` and `entrypoint.sh`.
- `entrypoint.sh` sets the git identity, runs `feed.py` in the mounted workspace, then commits and pushes `podcast.xml` only. On tags and pull requests it generates the feed without pushing.
- `feed.py` parses the YAML with PyYAML and builds the XML with `xml.etree.ElementTree`.

## Feed format

```yaml
title: My Podcast
subtitle: Short subtitle
author: Author Name
description: What the show is about.
image: /images/artwork.jpg
language: en-us
category: Technology
format: audio/mpeg
link: https://<user>.github.io/<repo>/
item:
  - title: EP01-First episode
    description: What this episode covers.
    published: Thu, 12 Jan 2023 18:00:00 GMT
    file: /audio/EP01.mp3
    duration: 00:00:36
    length: 576324
```

- `length` is the file size in bytes. `576324` and `576,324` both work.
- `duration` is `HH:MM:SS`, or a number of seconds.
- `published` is an RFC 822 date as above, or an ISO date such as `2023-01-12`.
- `subtitle` and `format` are optional. `format` is the MIME type of the audio files and defaults to `audio/mpeg`.

If a required key is missing, the script says which one and in which episode. A complete example is in [`examples/feed.yaml`](examples/feed.yaml).

## Usage

Add a workflow to the repository that holds `feed.yaml`:

```yaml
name: Generate Podcast Feeds
on: [push]
jobs:
  build:
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - name: Checkout Repo
        uses: actions/checkout@v7
      - name: Run Feed Generator
        uses: Goudurixx/podcast-generator@main
```

The `contents: write` permission lets the workflow push the feed. Serve the repo with GitHub Pages to publish the feed.

To run the script locally without the Action:

```bash
pip install -r requirements.txt
python3 feed.py   # reads feed.yaml, writes podcast.xml in the current directory
python3 feed.py examples/feed.yaml out.xml   # or choose both paths
```

To run the tests:

```bash
pip install pytest
python3 -m pytest
```

## Limitations

- One category and one audio format per feed.
- Dates written as text are copied as they are, without checking the format.

## Credits

Written as an exercise. The example feed used during testing is [podcast-provider](https://github.com/Goudurixx/podcast-provider), a feed for *The Future in Tech* by Ray Villalobos (LinkedIn Learning). The podcast content in that repo is not mine.

## License

MIT, see [LICENSE](LICENSE).

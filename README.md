# podcast-generator

[![CI](https://github.com/Goudurixx/podcast-generator/actions/workflows/ci.yml/badge.svg)](https://github.com/Goudurixx/podcast-generator/actions/workflows/ci.yml)

A GitHub Action that turns a YAML file into a podcast RSS feed. Describe your show in `feed.yaml`, push, and the Action commits an up-to-date `podcast.xml` to your repository.

> Started as a course exercise in 2024, to learn how podcast feeds and GitHub Actions fit together. It is not a production tool.

## Quick start

**1. Add `feed.yaml`** to the root of the repository that holds your audio files:

```yaml
title: My Podcast
subtitle: Short subtitle
author: Author Name
description: What the show is about.
image: /images/artwork.jpg
language: en-us
category: Technology
format: audio/mpeg
link: https://user.github.io/repo/
item:
  - title: EP01-First episode
    description: What this episode covers.
    published: Thu, 12 Jan 2023 18:00:00 GMT
    file: /audio/EP01.mp3
    duration: 00:00:36
    length: 576324
```

**2. Add a workflow**, for example `.github/workflows/podcast.yml`:

```yaml
name: Generate podcast feed
on:
  push:
    branches: [main]
permissions:
  contents: write   # lets the Action push podcast.xml
jobs:
  feed:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: Goudurixx/podcast-generator@main
```

**3. Serve the repository over HTTP**, for example with GitHub Pages. With the `link` above, the feed is at `https://user.github.io/repo/podcast.xml`.

## `feed.yaml` reference

### Show

| Key | Required | Notes |
| --- | --- | --- |
| `title` | yes | |
| `author` | yes | Also used as the author of every episode |
| `description` | yes | |
| `link` | yes | Base URL of the site. Image and audio paths are added to it |
| `image` | yes | Path to the artwork |
| `language` | yes | For example `en-us` or `fr` |
| `category` | yes | A single iTunes category |
| `item` | yes | The list of episodes |
| `subtitle` | no | |
| `format` | no | MIME type of the audio files, `audio/mpeg` by default |

### Episode

| Key | Required | Notes |
| --- | --- | --- |
| `title` | yes | |
| `description` | yes | |
| `published` | yes | `Thu, 12 Jan 2023 18:00:00 GMT`, or an ISO date such as `2023-01-12` (UTC) |
| `file` | yes | Path to the audio file. The resulting URL is also the episode's unique ID, so renaming a file makes it a new episode |
| `duration` | yes | `HH:MM:SS`, or a number of seconds |
| `length` | yes | File size in bytes. `576324` and `576,324` both work |

If a required key is missing, the run fails with a message such as `error: episode 2: missing file`.

## Action inputs

Both are optional and set the identity used for the feed commit.

| Input | Default |
| --- | --- |
| `name` | The user who triggered the workflow |
| `email` | `<that user>@localhost` |

## How it works

1. `action.yml` runs the Action in a Docker image (Python 3.13, PyYAML, git).
2. `feed.py` reads `feed.yaml` and writes `podcast.xml`, an RSS 2.0 file with the iTunes tags.
3. `entrypoint.sh` commits `podcast.xml`, and only that file, to the branch the workflow runs on. If the feed has not changed, there is no commit. On tags and pull requests, the feed is generated but not pushed.

## Run it locally

```bash
pip install -r requirements.txt
python3 feed.py                              # feed.yaml -> podcast.xml
python3 feed.py examples/feed.yaml out.xml   # or choose both paths
```

Run the tests:

```bash
pip install pytest
python3 -m pytest
```

## Limitations

- One category and one audio format per feed.
- Dates written as text are copied as they are, without checking the format.
- `duration` and `length` come from `feed.yaml`. They are not read from the audio files.

## Credits

Written as an exercise. The example feed used during testing is [podcast-provider](https://github.com/Goudurixx/podcast-provider), a feed for *The Future in Tech* by Ray Villalobos (LinkedIn Learning). The podcast content in that repo is not mine.

## License

MIT, see [LICENSE](LICENSE).

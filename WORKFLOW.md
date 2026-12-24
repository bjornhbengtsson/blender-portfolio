# Project workflow

One project is one folder in `projects/`. The main page shows finished projects only: title, loop, links.

## 1. Start

```sh
python projects/project.py start "Walk cycle"
```

Give it its own repo if it has code, data or hardware worth showing, other contributors, or a source file you want versioned. Otherwise the folder here is enough.

`.blend` files and renders go in `projects/<name>/work/`, which git ignores. **That folder is not backed up by GitHub, so keep a copy elsewhere.**

## 2. Make

Do not go to the next step until the current one looks right.

| Step | Render | Decide |
|---|---|---|
| Plan | None: a sketch of the shots | Story, order, length |
| Grey | 480x270, clay | Motion and framing |
| Look | 960x540, a few stills | Lighting and materials |
| Final | 1920x1080 | Only after the first three |

These are the [Flightkit](toolkit/library/flightkit) quality tiers. A `moodboard.md` or `references.md` is optional; if one is in the folder, it gets a link.

## 3. Before it goes public

- Everything shown is mine, or I have permission and the credit is in the project's repo or the video description.
- Nothing shown is private, export-controlled or under an NDA.
- Numbers on screen are real, or labelled as simulated.

## 4. Finish

Upload the film to YouTube, then:

```sh
python projects/project.py finish walk-cycle --film final.mp4 --clips 3-6,20-24 --video https://youtu.be/... --repo https://github.com/...
```

This cuts the clips into a loop under 6 MB, adds the links and puts the project at the top of the main page. `--video` and `--repo` are optional. It needs [ffmpeg](https://ffmpeg.org) (Windows: `winget install Gyan.FFmpeg`).

## 5. Publish

```sh
git add -A
git commit -m "Add Walk cycle"
git push
```

Look at the page on GitHub. If the project taught you a reusable trick, move that code into Flightkit.

## Changing something later

Edit `projects/<name>/project.json`, run `python projects/project.py build`, then publish. Do not edit the project cards in the READMEs by hand; the next build overwrites them.

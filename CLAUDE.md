# How to use this repo

This repo is two things: Bjorn's Blender portfolio, and the working memory and tools for making the next film. Bjorn may hand it to you beside another project's repo. It works from any folder.

## Starting a film

1. Read [BLENDER_FILM_WORKFLOW.md](BLENDER_FILM_WORKFLOW.md) and [LESSONS.md](LESSONS.md). The workflow is Bjorn's and it decides the process. Change its steps only when he says so.
2. Run `python projects/project.py start "Title" --at PATH_TO_PROJECT_REPO`. Leave out `--at` if the film has no repo of its own.
3. Fill in `film/BRIEF.md` from what Bjorn gave you. List what is missing or guessed. Stop for approval.

## Stages

Run `film/scene/film.py` with `blender -b -P film.py -- STAGE`, or `python film.py STAGE` with the `bpy` wheel.

| Workflow stage | Command | Show Bjorn |
|---|---|---|
| 3. Storyboard | `storyboard`; redo some with `--only 3 9` | `film/storyboard/index.html` |
| 4. Look test | `looks --only 2 5 8 11 14` | `film/looks/index.html` |
| 5. Stills | `stills --only 9` or `--at 12.5` | `film/stills/` |
| 6. Motion test | `motion`, then `video motion` | `film/renders/motion.mp4` |
| 7. Final render | `final --test`, then `final`, then `video final` | 3 stills, then `film/renders/final.mp4` |
| 8. Audio | `events` | `film/events.csv` |

- **Stop at the end of every stage.** Approval is Bjorn saying so in chat. Then commit with a message like `storyboard approved`. `git log` is the record of where the film is.
- Look at every image yourself before showing it. Fix bad framing, hidden subjects and dark shots first.
- Feedback comes by frame number. Change only what was named, and rerun only those frames.
- After changing a shot late, use `--beat NAME --force` on `motion` or `final`. If a beat's length changed, every later frame moved, so force the whole run.
- Titles are drawn in 2D over the render. Never put a number on screen without its source in `BRIEF.md`.
- Altium boards: `film/tools/converters/altium/board_prep.py`, then `flightkit.board.add_board`. For another format, check `film/tools/` in earlier films before writing a converter.

## Getting smarter

After each film, and whenever something had to be redone:

1. Add a line to "Improve this next time" in the workflow: what took longest, what was redone, which stage should have caught it.
2. Put any reusable code back into `toolkit/library/flightkit/`, with a test. Films keep their own copy, so old ones still render.
3. Put what is left into `LESSONS.md`, by its rules.

Show Bjorn these changes before pushing them.

## Finishing and publishing

1. Ask Bjorn to confirm, and do not answer for him: he has the rights to everything shown; nothing is private, export-controlled or under an NDA; numbers are real or labelled as simulated.
2. When the film is on YouTube: `python projects/project.py finish SLUG --film film/renders/final.mp4 --clips 3-6,20-24 --video URL --repo URL`. It cuts the loop and puts the project first on the main page.
3. `python projects/project.py check`, commit, push, look at the page.

## House rules

- Project cards are title, loop and links. No case studies, summaries, stills or mood boards unless Bjorn asks. Never hand-edit the cards; edit `project.json` and run `project.py build`.
- No filler or stock-looking images. Only show work Bjorn made.
- Renders are not committed. Scene files, storyboards and approved stills are, up to 50 MB each.
- Push when Bjorn asks for a change to be published, not on your own.
- Do not buy anything. Paid addons are links only.
- After changing `toolkit/addon-notes/`, run `python toolkit/install/build_docs.py`.

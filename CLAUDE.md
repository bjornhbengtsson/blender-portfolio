# How to use this repo

This repo is Bjorn's Blender portfolio, and the working memory and tools for making the next film. He will often just paste its link into a new chat and say "use this to make an animation of X". That is enough to begin.

## Given only the link

1. Clone it (`git clone https://github.com/bjornhbengtsson/blender-portfolio`), beside the project's repo if there is one. If you can only read web pages, read this file, the workflow and the lessons through raw.githubusercontent.com, and tell him you cannot render here.
2. Read [BLENDER_FILM_WORKFLOW.md](BLENDER_FILM_WORKFLOW.md) and [LESSONS.md](LESSONS.md). The workflow is Bjorn's and it decides the process. Change its steps only when he says so.
3. Run `python projects/project.py doctor` and install what it lists as missing, except on Bjorn's own computer, where you ask first.
4. Get into the film. Do not summarise this repo or explain the workflow back to him. Open with what you understood the film to be, and ask only for what is missing from: the story in one sentence, the source files or repo, a reference and what he likes about it, the length. Offer a default for each.

## Starting a film

1. Run `python projects/project.py start "Title" --at PATH_TO_PROJECT_REPO`. Leave out `--at` if the film has no repo of its own. Everything the film needs is copied into its `film/` folder.
2. Fill in `film/BRIEF.md` from what Bjorn gave you. List what is missing or guessed. Stop for approval.

If you cannot push to a repo from this chat, keep going: send him the storyboard page and files, and say what is not saved to GitHub yet. A cloud workspace does not last.

## Stages

Run `film/scene/film.py` with `blender -b -P film.py -- STAGE`, or `python film.py STAGE` with the `bpy` wheel.

| Workflow stage | Command | Show Bjorn |
|---|---|---|
| 3. Storyboard | `storyboard`; redo some with `--only 3 9` | `film/storyboard/index.html` |
| 4. Look test | `looks --only 2 5 8 11 14` | `film/looks/index.html` |
| 5. Stills | `stills --only 9` or `--at 12.5` | `film/stills/` |
| 3 to 7. Titles | `film.py titles`, then `python film/tools/titles/titles.py film STAGE` | `storyboard/titled.html`, `stills/titled/`, `*-titled.mp4` |
| 6. Motion test | `motion`, then `video motion` | `film/renders/motion.mp4` |
| 7. Final render | `final --test`, then `final`, then `video final` | 3 stills, then `film/renders/final.mp4` |
| 8. Audio | `events` | `film/events.csv` |

- **Stop at the end of every stage.** Approval is Bjorn saying so in chat. Then commit with a message like `storyboard approved`. `git log` is the record of where the film is.
- Look at every image yourself before showing it. Fix bad framing, hidden subjects and dark shots first.
- Feedback comes by frame number. Change only what was named, and rerun only those frames.
- After changing a shot late, use `--beat NAME --force` on `motion` or `final`. If a beat's length changed, every later frame moved, so force the whole run.
- Titles live in `film/titles.json` and are drawn over the render, so changing words needs no rerender. Rerun `film.py titles` only after changing timing, camera or anchors. An anchor is an object name, such as `OBC U3` on a board. Every fact needs a `source`.
- Altium boards: `film/tools/converters/altium/board_prep.py`, then `flightkit.board.add_board`. For another format, check `film/tools/` in earlier films before writing a converter.

## Behind the scenes

- [studio/REFERENCES.md](studio/REFERENCES.md): when Bjorn gives a reference, log it under the project with what he likes about it.
- [studio/SOUNDS.md](studio/SOUNDS.md): look here first for sound. Log every pack or sound that is tried and liked, with its licence and where it was used. Never publish one marked `check`. Audio files go in `studio/sounds/`, which git ignores.
- Keep both off the main README and the project cards.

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

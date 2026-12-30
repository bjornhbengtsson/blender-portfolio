# Behind the scenes workflow

How to make a video about a finished film: what inspired it, how it was made, and its world seen from outside.

It uses the stages and approvals of [BLENDER_FILM_WORKFLOW.md](BLENDER_FILM_WORKFLOW.md). This page holds only what is different. Every video made this way gets an entry in [the log](studio/BEHIND_THE_SCENES_LOG.md). Read the log before starting one.

**Status:** corrected on 30 December 2026 from the first video made with it, Hinds' Feet on High Places.

## When

After the film itself is approved and published. The film is never changed for its behind the scenes.

## What it must have

1. **The inspiration.** The verse, painting, person or problem the film came from, and why it matters, in Bjorn's own words. Ask for them; never write them for him.
2. **How it was made.** Three to five steps that can be seen, not explained.
3. **The world in 3D.** The camera leaves the film's frame and shows the whole scene, open edges included.
4. **The way back.** It ends on the film's own last shot.
5. **Music like the film's.** The same players and themes, newly arranged.

## Brief: ask these as well

- Why this verse, painting or project?
- Who made the source work, and how should they be credited?
- Is there anything from the making that should stay private?
- Where should the music peak, or should it not?

## Starting

1. `python projects/project.py start "FILM TITLE, Behind the Scenes"`, on its own branch.
2. Copy the film's `scene/` and `sound/` into the new project and work on the copy.
3. Gather what exists: source art, storyboard, stills, `git log`. Early versions are only there if they were kept.

## Rules

- **Only true claims.** Check every line about how it was made against the scene code or `git log`, and write where in the brief. A sentence that is nearly true gets reworded.
- **A rebuilt build is an animation.** Showing the finished scene assembling itself is fine. Do not call it a recording of the work.
- **Few words.** One short line per beat, at least two seconds each. No captions explaining how it was made; the pictures do that.
- **Get close.** Watching things form near the lens is what people want. Keep one long flight past them, and save the whole world seen from outside for the start and the end of it.
- **Pick the backdrop at the look test.** Show the film's own sky beside a plain one.
- **Make the music while the picture renders,** from the film's own score, timed to the approved motion test.
- **Test the outside view first.** A scene is built for one camera, so gaps, missing backs and empty ground show from anywhere else. Make those storyboard frames before the rest, and time one of them: wide views can render slower.

## After approval

1. Publish as the main workflow says, and link the film and this video to each other on YouTube.
2. Fill in the log entry.
3. Move what held true into this page, and correct what did not.

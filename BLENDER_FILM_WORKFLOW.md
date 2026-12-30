# Blender film workflow

How to make an engineering film from real CAD, one approval at a time.

**The rule:** never render more than the next decision needs. Fixing a storyboard frame takes seconds. Fixing a finished render takes hours.

| Stage | You get | Quality | You decide |
|---|---|---|---|
| 1. Brief | Half a page | Text | Is this the right film? |
| 2. Source data | Clean CAD and board files | Checked | Is it accurate and current? |
| 3. Storyboard | 15 to 25 numbered frames | 960x540, about 25 samples | Order, framing, timing |
| 4. Look test | 5 frames in 2 or 3 styles | Same | Colours, background, titles |
| 5. Stills | One polished frame per shot | 1920x1080, 64+ samples | Lighting, materials, text |
| 6. Motion test | Whole film, rough | EEVEE, 640x360, 12 fps | Speed and camera moves |
| 7. Final render | Whole film | Cycles, 1080p, 30 fps | Final check |
| 8. Audio | Finished film | n/a | Sound and music |

Don't start a stage until the one before it is approved. If a later stage breaks something, go back to the cheapest stage that can fix it.

A video about how a finished film was made follows [the behind the scenes workflow](BEHIND_THE_SCENES_WORKFLOW.md).

## 1. Brief

Write down:

- **Story:** one sentence.
- **Length:** in seconds.
- **Reference:** a video or image, and what you like about it (camera, light, titles or pace).
- **Must show:** the parts or facts that have to appear.
- **Ending:** the last image and the feeling it leaves.

## 2. Source data

- Use real CAD and layouts. For Altium boards, the PcbDoc already holds the copper, parts and 3D bodies, so Gerbers aren't needed for animation.
- Check the revision, and that the board is actually routed.
- Test any converted file against one official export before trusting the rest.
- List what's missing (no harness, no layout) and decide: leave it out, show a blank, or infer it and say so.
- Take every number on screen from a paper, datasheet or schematic.

## 3. Storyboard

- Build the film as one function, `pose(t)`, that places every part, light and the camera for any second `t`. Any moment can then be a still, and the stills always match the final motion.
- Keep all timing in one table at the top of the script.
- Pick one or two frames per beat: one mid-action, one at rest.
- Number the frames and list the time, action and camera move under each.
- Look for bad framing, hidden subjects, dark shots and beats that are hard to follow.

## 4. Look test

- Choose about 5 frames that cover a close-up, a title, a wide shot and the hero shot.
- Change only the look. Keep the camera and timing the same so the comparison is fair.
- Put versions side by side.
- Use photos as colour references. Make your own version of the image unless you have the rights to it.

## 5. Stills

- Polish one shot at a time.
- Draw titles in 2D over the render, not inside Blender. Text changes then take seconds.
- Check title facts, and that the leader line points at the right part.

## 6. Motion test

- Use EEVEE. It is fast on an RTX card and good enough to judge motion.
- Watch once for story, once for speed, once for mistakes.
- Give titles about 2 to 3 seconds to read. Technical ones need longer.

## 7. Final render

- Choose where it runs by score, not by habit: [Where to render](guides/where-to-render.md).
- Use Cycles with OptiX. EEVEE and Cycles light scenes differently, so render 3 Cycles stills before the full run.
- Render numbered image files, never straight to video. A crash then costs one frame.
- Make the script skip finished frames, so it can stop and resume.
- Rerender only the shots that changed.

## 8. Audio

- Start only when the picture is locked.
- Start from the last film's sounds: "Sounds that worked" in [studio/SOUNDS.md](studio/SOUNDS.md) lists each one with the script that makes it. Reuse them first, improve what falls short, and write the improvement back.
- Export the time of every event (part lands, title types, cut to black) from the timing table, so sounds hit on the exact frame.
- Order: silence, then effects, then music.

## Giving feedback

Use the frame number, what is wrong, and what you want:

- "Frame 9: too high. Lower the camera and get closer."
- "Frame 3: more technical text, taken from the paper."
- "Between 12 and 13: too fast. Add a second."

Say what works too, so it doesn't get changed by accident.

## Files

```
film/
  scene/        film.py, board data, satellite.blend, sky.png
  storyboard/   numbered frames
  tools/        CAD and Altium converters
```

Commit after each approval, with a message like `storyboard approved`. You can then always return to a version you liked.

## Prompt to start the next film

```
Make a [length] second Blender film about [subject].
Story: [one sentence]
Reference: [link or file]. I like its [camera / light / titles / pace].
Source files: [folders or links]. Text facts come from: [paper or datasheet].
Follow BLENDER_FILM_WORKFLOW.md. Start with the brief and a numbered
storyboard from the real CAD. Stop for my approval at each stage.
Tell me what is missing or guessed.
```

## Lessons from SquidSat

- The chip first highlighted on the battery board was a level shifter, not the protection IC. Check every callout against the parts list.
- Underside parts were flipped the wrong way. Comparing with one official STEP file showed the fix.
- Payload boards hid the wiring shot. Changing the order fixed it, not the camera.
- Documents disagreed on where boards sit. Ask the team before polishing those shots.

## Improve this next time

Add a line after each film: what took longest, what was redone, and which stage should have caught it.

- Mahony short: on-screen words were cut after the final encode, and a callout sound went through three versions before the first one won. Approve every title at the stills stage, and pick sounds from two or three short clips, not from full films.
- Hinds' Feet on High Places: the first storyboard was made before asking what the painting was about, and all of it was redone when the verse arrived. Ask for a painting's meaning, scripture and title in the brief.
- SquidSat Mission (sound): the first score was all synthesiser and was rewritten on recorded instruments, and the effects were re-timed once the scene script's own list of part landings was found. Start from real instruments, and export every event time from the scene script before any sound is made.
- SquidSat Mission (sound, after Bjorn's review): traces sounded slimy because their pitch slid, big bass thuds were put on every light mechanism, and bells and shakers made the ending sound like Christmas. Electricity is a hard-edged buzz on one note; springs, hinges and panels click and never thud; a mission score is horns, low strings and timpani.
- SquidSat Mission (sound, second review): every effect had been synthesised from nothing although the Squid Debugger film already had latches, part landings and trace sounds Bjorn liked. They were swapped in afterwards. Open the last film's sound script before making a single sound.
- Hinds' Feet on High Places (render): moving the tail also dragged a hind leg, seen only after the final render, so 111 frames were redone. At the stills stage, look at one frame of every small move (tail, ear, blink) beside the same frame without it.
- Hinds' Feet on High Places (sound): the score swelled to a big finish and Bjorn wanted none; softening it was not enough and the last 7 seconds were rewritten. Before composing, ask where the music should peak, or whether it should. In this film the high point is the deer reaching the height, and the end is rest.
- Hinds' Feet on High Places, Behind the Scenes: the world growing was first shown from far away, and Bjorn wanted to be down in it, so three motion tests were made. The black backdrop became the film's sky after all of them. Show close shots and the backdrop at the look test. The score, built from the last film's and timed to the approved picture, passed first time.
- SquidSat bus short: the speed of the current was redone twice, and each time meant a new 25 minute motion pass. Settle speeds on a 3 second clip of one shot before the full motion test. Making the film an exact number of music bars let it loop and put the plugs on the beat.
- Paths of Righteousness: the mountain was built from the painted outline, but that was the fog's edge and not the ridge; Bjorn had to draw the real one. Before building a painting, ask what is hidden in it and what its shapes really are. The walk was also too fast in the first cut, which a 3 second clip would have shown.
- Hinds' Feet, The Print (product video): it grew from 24 to 43 seconds because the words, then the shots of Bjorn painting, went by too fast. Give words at least 3 seconds fully on screen and each close-up 3 seconds from the first cut. Ask for close-up photos and a phone clip of the artist at work in the brief; both arrived after the first cut and became the best part. Print the price only after opening the shop page the same day. The music was made three times: when a song is named as the feel, ask whether an old hymn on the same scripture would do, since its tune is free to use.
- There Is a River: the handoff worked and the picture and sound both passed first time. The one stop was in setup, the step marked as untested on Windows. Run a film's setup once on the PC, into an empty folder, before the night of the render.
- The LORD is my Shepherd: copying the painting's composition felt forced, and a sit-and-rise was built, simulated and then cut. Ask what the film should feel like before matching a picture, and approve the performance in clay before any cloth. The flock walked through him in a rough because sheep were spaced as points; give everything an outline before the first motion test.

# Where to render: the cloud or the PC

Bjorn often runs a film from his phone. The chat then works in a small cloud computer with two processor cores and no graphics card. His PC has an RTX card, but someone has to start a render there. Score the choice every time:

```bash
python projects/render.py decide --frames 600 --seconds 455 --stage final --locked --pc on
```

`--seconds` is one real frame, timed in the cloud at the settings to be used. Never guess it.

## The weights

Points toward the PC, out of 100. At 50 or more it goes to the PC.

| Question | Weight | Full points when |
|---|---|---|
| How long would the cloud take? | 40 | 2 hours or more. None at 15 minutes |
| What is it for? | 20 | The final film. Stills count a third, a rough pass nothing |
| Is the picture approved? | 15 | Yes. If it may still change, stay where changes are quick |
| Can the PC start now? | 15 | It is on with someone there. Half if it is on and he is away |
| Can Bjorn wait? | 10 | Yes. None if he wants to see it in this chat |

Two things skip the score and send it to the PC: it needs a graphics card or the desktop app (EEVEE, smoke, liquid), or the cloud would need more than 3 hours.

Within 5 points of 50 is a near tie: the PC if someone is there, otherwise the cloud. Say it was close.

Tell Bjorn the answer in one line with the reason, then go ahead. If he picks the other one, do that.

## Rendering in the cloud, from his phone

1. Send the first good frame early, so he can stop it.
2. Stay with the render until it ends. Work left running after a reply is stopped within minutes.
3. Send the finished file in the chat. Nothing in the cloud is kept.

## Handing it to the PC

1. **Test three stills in the cloud** at full size, and fix what they show. It is the last cheap moment.
2. `python projects/render.py handoff SLUG --frames N --size WxH --fps 30 --untested "..."`. It runs the film with only what Blender's own Python has, then writes `HANDOFF.md` and `RENDER.bat` and prints the rest. If the film draws something over the frames, such as a verse, put that step in `RENDER.bat`.
3. **Put it on its own branch**, named after the film. Add files by name, never `git add -A`, and read the list before committing. `main` and the portfolio page stay as they are until he approves the final film. Bjorn agreed to this on 28 December 2026, so pushing that branch needs no new yes. It is public: leave out anything private, export-controlled or not his, and in that case copy the files straight to the PC instead.
4. **Clone the branch into an empty folder and run `film.py check`** there. That shows nothing was left out.
5. If the PC is linked to the chat, copy the film to `D:\blender-portfolio\projects\SLUG\film` too, and list the folder afterwards: a copy can stop partway. Never copy over a film while it renders.
6. **Give him the message to paste** into Claude Code on the PC, and say `RENDER.bat` does the same with a double-click. Say plainly that nothing is rendering until he does one of them.
7. When it is going, look at the first frames if the folder can be reached.

After he approves the final film, follow "Finishing and publishing" in [CLAUDE.md](../CLAUDE.md) and merge the branch into `main`.

## Times so far

| Film | Frame | Cloud | PC, RTX 2070 SUPER |
|---|---|---|---|
| Isaiah 9:2 | 1920x1080 final | | 45 s |
| Hinds' Feet on High Places | 1080x1468, 40 samples | 455 to 649 s | not yet timed |
| Hinds' Feet on High Places | 288x392 rough pass | about 10 s | |
| Paths of Righteousness | 1080x1442, 40 samples | 8 to 14 min | not yet timed |
| Paths of Righteousness | 360x480 rough pass | about 12 s | |
| Paths of Righteousness | 720x962, 4 samples | 25 to 31 s | |
| Paths of Righteousness, Behind the Scenes | 1080x1920, 64 samples | 17 min | not yet timed |
| Paths of Righteousness, Behind the Scenes | 288x512, 3 samples | about 10 s | |

Add a row after each film.

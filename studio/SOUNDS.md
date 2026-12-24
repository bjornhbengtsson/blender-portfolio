# Sound log

Packs and single sounds for ambience and immersion. Working notes; the main page does not link here.

Audio files go in `studio/sounds/` on your own computer. Git ignores that folder, because most licences allow a sound inside a film but not sharing the file itself.

**Licence** says what is allowed, read from the pack's own licence. Until that is done, write `check` and keep the sound out of anything published.

## Packs

| Pack | Get it | Good for | Licence | Used in |
|---|---|---|---|---|
| SFX Kit by Wyzowl, 320 sounds | `npx sfx-brain-kit@1.0.1 add NAME --out FOLDER` ([site](https://sfx-brain.vercel.app)) | Latches, switches, impacts, whooshes, digital | CC0 | Mahony full film, an earlier soundtrack |
| Sonniss GDC Game Audio Bundle, a new one most years | sonniss.com; which year was used is not recorded | Field recordings, machines, ambience | [Free in films](https://sonniss.com/gdc-bundle-license), no credit needed. Never share the raw files or train AI on them | Mahony full film, `sound/fable_v14.py` |

## Electrical

| Sound | Pack or link | Sounds like, use for | Licence | Used in |
|---|---|---|---|---|
| `digital-static` | SFX Kit | Static burst | CC0 | Mahony full film |
| `data-tick` | SFX Kit | Tiny tick, text typing on | CC0 | Mahony full film |
| `digital-power-up`, `digital-power-down` | SFX Kit | Board waking or dying | CC0 | |

## Mechanical

| Sound | Pack or link | Sounds like, use for | Licence | Used in |
|---|---|---|---|---|
| `mechanical-switch-light`, `click-latch-soft` | SFX Kit | Small parts seating | CC0 | Mahony full film |
| `mechanical-latch-heavy`, `mechanical-lock-heavy` | SFX Kit | Connectors and big parts locking in | CC0 | Mahony full film |
| `mechanical-ratchet-light`, `mechanical-slider-heavy` | SFX Kit | Things sliding or tightening | CC0 | Mahony full film |

## Nature

| Sound | Pack or link | Sounds like, use for | Licence | Used in |
|---|---|---|---|---|
| `cinematic-thunder-big` | SFX Kit | Distant thunder | CC0 | |

## Space

| Sound | Pack or link | Sounds like, use for | Licence | Used in |
|---|---|---|---|---|

## Impacts and camera moves

| Sound | Pack or link | Sounds like, use for | Licence | Used in |
|---|---|---|---|---|
| `impact-deep-soft`, `boom-hit-soft` | SFX Kit | Low thump when something lands | CC0 | Mahony full film |
| `whoosh-slow-soft`, `reverse-whoosh-long-soft` | SFX Kit | Air under a slow camera move | CC0 | Mahony full film |

## Made or recorded by us

| Sound | Where | Used in |
|---|---|---|
| Real launch audio, onboard camera | `media/onboard_raw.mp4` in the Mahony repo | Mahony full film and Short |
| Synthesised score: drone, ticks, struck steel | `projects/mahony-short/film/scene/cold_music.py` | Mahony Short |

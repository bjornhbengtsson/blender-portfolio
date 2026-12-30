# Sound log

Packs and single sounds for ambience and immersion. Working notes; the main page does not link here.

Audio files go in `studio/sounds/` on your own computer. Git ignores that folder, because most licences allow a sound inside a film but not sharing the file itself.

**Licence** says what is allowed, read from the pack's own licence. Until that is done, write `check` and keep the sound out of anything published.

## Sounds that worked: start here

Every new film starts from these and improves on them. When a film makes one better, change the row. The CC0 recordings they use are in `studio/sound-kit/`.

| For | Sound | Recipe, and where it is |
|---|---|---|
| Small parts landing on a board | `click-latch-soft` or `mechanical-switch-light`, smaller parts pitched higher, each at its own place left to right. Play the recording whole: no filter, no air sound before it, louder for bigger parts, a large dark room behind | `smd` in `projects/squidsat-mission/sound/fx.py`; first made in `film/sound/score.py` of the squid-debugger repo |
| Connectors and large parts seating | `mechanical-latch-heavy` pitched up 15%, with `mechanical-switch-light` 10 ms later | `connector`, same file |
| The heaviest seat (processor, payload, stack locking, rails) | `mechanical-lock-heavy` slowed to 0.8, then `mechanical-latch-heavy` | `lock`, same file. No sub-bass under it: Bjorn hears that as a dull thud |
| A satellite being built: boards stacking, rails, payload seating, panels closing | Recordings of real latches, bolts, a lever, a press and clunks from Freesound (CC0), each cut to start on its own hit so it lands on the frame the part seats; dry, 12 dB or more under the music | `fs` and `assembly` in `projects/squidsat-mission/sound/fx.py`; files and sources in `studio/sound-kit/freesound/`. Bjorn approved these after rejecting synthesised and SFX Kit versions as watery or like a toy |
| Solar panels opening in orbit | An airy swell on the chord with a slowed slider and latch 9 dB under it. Not clicks (a toy), not a slap | `panels.py`, same folder |
| Latches, hinges, solar panels, antennas | `mechanical-latch-heavy` or `-light`; a short bright ring at most, never a boom | `latch`, same file |
| Current in the traces | Mains hum (73 Hz and harmonics 2, 3, 4, 6, 8) plus a fizz of 2.6 to 8 kHz noise gated at the mains rate, travelling with the light, swelling for 0.7 s and dying over 1.5 s on each wave | `power_up` in the same file; first made in the squid-debugger score. Bjorn's favourite. Pitch must not slide, or it sounds slimy |
| A board powering up, a title typing on | `digital-power-up`, `digital-power-down`, `data-tick` | `power_up` and `title_on`, same file |
| A board or camera swinging past | `reverse-whoosh-long-soft` into `whoosh-slow-soft`, quiet | `assembly`, same file |
| Mission score | French horns and violins on the theme, celli off the string in 3+3+2, timpani, piano. No glockenspiel, chimes, tambourine or shaker: they sound like Christmas | `projects/squidsat-mission/sound/music.py` |
| Reverent film: a painting, scripture, an animal | Harp plays one note on each footfall, soft low strings, one horn call at the high point, solo violin alone for the quiet moment. No climax at the end: the violin steps down and home, and the horn call returns on single harp strings | `projects/deer-at-first-light/film/sound/score.py` |
| The same music for a longer film, such as its behind the scenes | The same players and horn call, with the harp turning in threes while things grow, a different voice for each flower on the same rising notes, one gentle high point when the whole world is seen, and rest at the end. Bjorn: "perfect", first version | `projects/hinds-feet-on-high-places-behind-the-scenes/film/sound/score.py` |
| Scripture or painting video for a church audience: an old hymn tune | "Martyrdom" (Hugh Wilson, about 1800, public domain) on flute, then solo violin, then both, over a rolling harp and soft strings, ending on a quiet Amen. Bjorn liked it most of three soundtracks. Read the tune from an old printing, not from memory, and pick a bar length that lands the hymn's lines on the picture's parts | `projects/hinds-feet-on-high-places-the-print/film/sound/score_hymn.py` |
| Outdoors: wind, leaves, a far bird, hooves on leaves and granite | Wind and leaves follow the same gust as the plants in the picture; the chickadee sings notes of the chord; the first crack of each step is exactly on the landing | the same file |
| Dawn on a hillside: crickets fading, wind in grass, waking birds, sheep, steps in grass | All synthesised, no recordings and no music. Bjorn: "I like the sounds, it's good". Steps sit on the real footfall times, crickets fade as the light comes | `projects/the-lord-is-my-shepherd/film/morning/figure/sound.py` |
| Peaceful outdoors with no music: fog, a butterfly, a walk in soft soil, a valley | Recorded wind with the top rolled off and slow, small swells; steps with a slow start, nothing above 850 Hz, no echo, all equally gentle; a flutter with no low puff; a stream far below. Fades of 2.5 s | `projects/paths-of-righteousness/film/sound/nature.py` on the `paths-of-righteousness` branch. Bjorn approved the fourth mix; the first had floor footsteps, echo and a whistled bird, all of which he disliked |
| A stream: close at a fall, then drawing back to a still pool | Bands of noise that flicker apart left and right for the fall, short rising bubble notes for the ledges and the trickle, all on the camera's own curve. Leaves peak as the light passes. One low cello and bass D under the words, level with the trickle, no climax | `projects/there-is-a-river/film/sound/score.py`. Bjorn approved the first mix |
| Dark synth score, horn call A D E | Synthesised horn, pads and sub | `film/sound/score.py` in the squid-debugger repo; `projects/mahony-short/film/scene/cold_music.py` |

## Packs

| Pack | Get it | Good for | Licence | Used in |
|---|---|---|---|---|
| SFX Kit by Wyzowl, 320 sounds | `npx sfx-brain-kit@1.0.1 add NAME --out FOLDER` ([site](https://sfx-brain.vercel.app)) | Latches, switches, impacts, whooshes, digital | CC0 | Mahony full film, an earlier soundtrack; Squid Debugger Assembly; SquidSat Mission |
| Nature Sounds, 99Sounds, 83 recordings | [99sounds.org](https://99sounds.org/nature-sounds/), 24-bit WAV, 2.9 GB | Wind, rain, rivers, forest, insects, recorded in Taiwan | [Free in films](https://99sounds.org/license/), no credit needed. Never share the raw files |  |
| Drones, 99Sounds, 50 sounds | [99sounds.org](https://99sounds.org/drones/), 24-bit WAV, 757 MB | Beds under space and night shots | [Free in films](https://99sounds.org/license/), no credit needed. Never share the raw files |  |
| Sonniss GDC Game Audio Bundle, a new one most years | sonniss.com; which year was used is not recorded. [2026 bundle](https://gdc.sonniss.com/) | Field recordings, machines, ambience | [Free in films](https://sonniss.com/gdc-bundle-license), no credit needed. Never share the raw files or train AI on them | Mahony full film, `sound/fable_v14.py` |
| Versilian Community Sample Library (VCSL) | [github.com/sgossner/VCSL](https://github.com/sgossner/VCSL); `sampler.py` in the SquidSat project fetches only the files it needs | Marimba, piano, harp, glockenspiel, vibraphone, tubular bells, timpani, claps, shakers, frame drum, cajon, cymbals, wine glasses, woodblock, thumb pianos (up to 0.6 semitone off, so measure them) | CC0 | SquidSat Mission; SquidSat bus short; Hinds' Feet on High Places |
| VSCO 2 Community Edition | [github.com/sgossner/VSCO-2-CE](https://github.com/sgossner/VSCO-2-CE), fetched the same way | Violin, viola and cello sections, sustained, pizzicato and spiccato, French horn, solo bass, slit drums | CC0 | SquidSat Mission; SquidSat bus short; Hinds' Feet on High Places |

| Freesound, CC0 only | Search with the filter `license:"Creative Commons 0"`, confirm CC0 on each sound's own page, keep id, author and page in a `sources.json` | Real latches, bolts, levers, relays, clunks | CC0 | SquidSat Mission (`studio/sound-kit/freesound/`) |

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
| Rain and thunder, village in Thailand, 35 min | [Felix Blume](https://freesound.org/s/447510), 24-bit 48 kHz | Storm bed | CC0 |  |
| Summer storm, French countryside, 25 min | [Felix Blume](https://freesound.org/people/felix.blume/sounds/437133/), 24-bit 96 kHz | Open country storm, wind and rolling thunder | CC0 |  |
| Thunder, 4 channels, 2 min | [BlueDelta](https://freesound.org/s/367222), 24-bit 48 kHz | Low thunder with weight. Surround file: mix to stereo first | CC0 |  |
| Wind, 60 s | `studio/sound-kit/nature/139337-wind.ogg`, [Felix Blume](https://freesound.org/s/139337/) | Real stereo wind. Take out the rumble below 130 Hz; roll off the top to put it in fog | CC0, see `sources.json` | Paths of Righteousness |
| Small waterfall, 40 s | `studio/sound-kit/nature/155940-water.ogg`, [ali.k](https://freesound.org/people/ali-k/sounds/155940) | Kept between 260 and 1900 Hz with a hillside behind it: a stream far down a valley | CC0, see `sources.json` | Paths of Righteousness |
| Leaves, gravel | `studio/sound-kit/nature/` | Rustles layered into a bed. A butterfly is 40 to 60 ms of rustle above 2 kHz at each end of the stroke; any low puff of air makes it a bird. slowed to a third and kept below 600 Hz they are a step in soft soil. Not a recorded shoe on a floor, and no echo in fog: Bjorn heard that as hard ground. He also disliked the whistled chickadee here | CC0, see `sources.json` | Paths of Righteousness |
| Desert wind, 18 min | [Benbojangles](https://freesound.org/s/457159), 24-bit 96 kHz, binaural | Launch site, desert, open ground | CC0 |  |
| `cinematic-thunder-big` | SFX Kit | Distant thunder | CC0 | |

## Space

Real spacecraft recordings can be noisy and thin. Layer them over a clean drone.

| Sound | Pack or link | Sounds like, use for | Licence | Used in |
|---|---|---|---|---|
| Earth's plasma waves, Van Allen Probes | [University of Iowa](https://space.physics.uiowa.edu/plasma-wave/rbsp/audio/) | Chirps and whistles. Real for anything in Earth orbit | [CC BY 4.0](https://space-audio.org/citation.html). Credit: "Original space audio recordings provided courtesy of NASA and The University of Iowa" |  |
| Voyager 1 in interstellar space | [University of Iowa](https://space.physics.uiowa.edu/plasma-wave/voyager/v1pws_interstellar_2014.html) | Plasma tones, deep space | [CC BY 4.0](https://space-audio.org/citation.html). Credit: "Original space audio recordings provided courtesy of NASA and The University of Iowa" |  |
| Juno at Jupiter | [University of Iowa](https://space.physics.uiowa.edu/plasma-wave/juno/audio/) | Planet flyby | [CC BY 4.0](https://space-audio.org/citation.html). Credit: "Original space audio recordings provided courtesy of NASA and The University of Iowa" |  |
| Wind on Mars, Perseverance and Ingenuity | [NASA](https://www.nasa.gov/sounds-from-beyond/) | Low wind, rover and helicopter | [NASA media rules](https://www.nasa.gov/nasa-brand-center/images-and-media/): credit NASA, never suggest it endorses anything |  |
| Drones, atmospheric folder | 99Sounds Drones, above | Clean bed under the recordings | [Free in films](https://99sounds.org/license/), no credit needed. Never share the raw files |  |

Passed over: the National Park Service library is public domain, but its files are MP3.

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
| Synthesised nature and score: cave air, drips, wind, thunder, river, leaves, bulbuls, string pad, flute voice, harp | `projects/isaiah-9-2-a-great-light/film/scene/sound.py` | Isaiah 9:2, A Great Light |
| Score on sampled instruments, and every effect from a struck-object model: part landings, connectors, rails, relays, board power-ups, station air, deployment, radio calls, payloads | `projects/squidsat-mission/sound/` | SquidSat Mission |
| Synthesised stream, trickle, leaves, wind and one bird; one low note on recorded cello and bass | `projects/there-is-a-river/film/sound/` | There Is a River |
| Score on recorded harp, strings, horn, timpani and wine glasses; synthesised wind, leaves, chickadee and hoof falls | `projects/deer-at-first-light/film/sound/` | Hinds' Feet on High Places |
| Hymn "Martyrdom" on recorded flute, solo violin, harp, strings and horn, with the same wind, leaves and chickadee | `projects/hinds-feet-on-high-places-the-print/film/sound/score_hymn.py` | Hinds' Feet on High Places, The Print |

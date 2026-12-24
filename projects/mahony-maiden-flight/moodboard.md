# Mood board: Mahony Maiden Flight

[Case study](README.md) · [References](references.md) · [Inspirations](inspirations.md)

Written after the film, from its stills and code. It records the look as built, not a plan made beforehand.

## Palette

![Ten colour swatches sampled from the film stills](palette.svg)

Each value is the mean of a 3x3 pixel patch in a published still. They are display colours after AgX and JPEG, not material inputs.

| Hex | Role | Sampled from (x, y) |
|---|---|---|
| `#000000` | Void. The whole Blender half sits on black | [rocket](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/rocket.jpg) (100, 100) |
| `#4E4F51` | Board surface | [board](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/board_rev2.jpg) (345, 420) |
| `#B0B0B0` | Silkscreen and logo | [logo](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/logo.jpg) (640, 520) |
| `#B57609` | Current in the copper | [mag](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/sensor_mag.jpg) (1044, 458) |
| `#EEDFD1` | Outline of the active chip | [imu](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/sensor_imu.jpg) (863, 398) |
| `#FC9630` | Data on the overlay | [boost](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/hud_boost.jpg) (1111, 112) |
| `#B79355` | Gold plating, the one CAD hue kept | [board](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/board_rev2.jpg) (273, 504) |
| `#02386D` | Airframe blue | [rocket](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/rocket.jpg) (624, 446) |
| `#A8A69B` | Desert, from the real footage | [boost](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/hud_boost.jpg) (600, 180) |
| `#FFFFFF` | Titles | [imu](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/sensor_imu.jpg) (85, 290) |

Amber means "active or filter data" in the render, the labels and the overlay. It ties the two halves of the film together.

## Lighting

| Moment | Light |
|---|---|
| Logo | One narrow strip raking across the board, then a soft fill |
| Assembly | Large key, narrow rim, broad fill |
| Sensors | Key, rim and fill drop by 80%; the copper and one small amber point light take over |
| Rocket | Two 150 cm strips, one per side, drawing long highlights down the tube |
| Match | A large overhead light rises toward daylight before the cut |

The world is black throughout. View transform: AgX, Medium High Contrast.

## Motion

- One move, no cuts. Parts and airframe ease in and out.
- Parts land in a left-to-right wave, not all together.
- Each chip holds for 2.6 s while the camera creeps 10% closer.
- The rocket closes along one axis only.

## Framing

- Lens: 62 mm on the logo, 70 mm on chips, 38 mm on the rocket, 19 mm at the match.
- Shallow focus on chips (f/0.9 to f/2.2 at scene scale), none after 34.6 s.
- The camera aims left of each chip to leave room for its label.
- The rocket stands alone in the middle with wide black on both sides.

## Links to look at

- [Wright of Derby, *Orrery*](https://en.wikipedia.org/wiki/A_Philosopher_Lecturing_on_the_Orrery): one warm source inside a dark scene.
- [*Powers of Ten*](https://www.loc.gov/exhibits/eames/science.html): a move through scale without a cut.
- [*The Martian* screens](https://territorystudio.com/project/the-martian/): dense data with a clear order.

More, with notes, in [inspirations](inspirations.md).

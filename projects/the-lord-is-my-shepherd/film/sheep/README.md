# The sheep

Twelve Awassi, sculpted, woolled and posed by script. Research and design decisions are in [SHEEP.md](../SHEEP.md). Needs nothing outside this folder but `../clay/nz.py`.

| What | Command |
|---|---|
| One sheep, body and face | `python cast.py 10` |
| Poses, clay (`0`) or colour (`1`) | `python tpose.py 10 stand,asleep,awake,rising,walk,graze,adore 1` |

About 3 minutes to grow each sheep the first time; it is then kept in `cache/`. Pictures land in `/tmp`.

0 Matriarch, 1 Newborn, 2 Ram, 3 Sleeper, 4 Mop, 5 Curious, 6 Chubby, 7 Shy, 8 Cheeky, 9 Lost one, 10 John, 11 Peter. Shape, wool and coat are the `CAST` list in `rig.py`. Colour goes on after the wool has grown, so delete the cache only when shape or wool changes.

# SPDX-License-Identifier: BSD-3-Clause
# Copyright (c) 2025 Sun Devil Rocketry, 2026 Bjorn Bengtsson
"""Render quality tiers. Plain Python, no Blender needed."""
from typing import NamedTuple


class Tier(NamedTuple):
    width: int
    height: int
    samples: int
    clay: bool
    about: str


TIERS = {
    "grey": Tier(480, 270, 8, True, "Clay material: check motion and framing"),
    "play": Tier(640, 360, 12, False, "Real materials, noisy: check lit motion"),
    "look": Tier(960, 540, 48, False, "Check lighting on stills"),
    "final": Tier(1920, 1080, 192, False, "Finished frames"),
}

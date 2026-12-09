# @Author: Ibrahim Bashir
# @Date: 9 December 2026
# @Version: 1.0.0

# This file builds "probe" trips: invented walks designed so that, the speed rule and the 2 km rule can be told apart.

# In the paper's run, both rules read the same stored length, so they fire on the same trips and their effects cannot be separated. 
# Here we choose trips on purpose, so that each rule fires alone in some of them.

import random

# Each cell is one kind of trip. "km" is the range of lengths, and "speed" is the
# range of true walking speeds in metres per second. The speed limit for a walk is 1.8.
#
#   cell         length   speed     speed rule   2 km rule
#   long_slow    > 2 km   slow      no           yes
#   long_fast    > 2 km   too fast  yes          yes
#   short_fast   < 2 km   too fast  yes          no
#   short_slow   < 2 km   slow      no           no
CELLS = {
    "long_slow": {"km": (2.5, 4.0), "speed": (1.0, 1.4)},
    "long_fast": {"km": (2.5, 4.0), "speed": (2.0, 3.0)},
    "short_fast": {"km": (0.5, 1.5), "speed": (2.2, 3.5)},
    "short_slow": {"km": (0.5, 1.5), "speed": (1.0, 1.4)},
}

ZONES = ["Z1", "Z2", "Z3", "Z4", "Z5"]


def make_probe_trips(per_cell, seed):
    # Return per_cell invented walks for each cell, as a list of trip dictionaries.
    # A fixed seed makes the "random" trips identical on every run.
    rng = random.Random(seed)
    trips = []
    next_id = 1

    for cell_name, cell in CELLS.items():
        for _ in range(per_cell):
            distance_km = rng.uniform(*cell["km"])
            speed = rng.uniform(*cell["speed"])

            # Same arithmetic as trips.py: time = distance / speed, in whole minutes.
            minutes = (distance_km * 1000 / speed) / 60
            duration_min = max(1, round(minutes))

            trips.append({
                "id": next_id,
                "origin_zone": rng.choice(ZONES),
                "mode": "walk",
                "distance_km": round(distance_km, 2),
                "duration_min": duration_min,
                "cell": cell_name,
            })
            next_id += 1

    return trips
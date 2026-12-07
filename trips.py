# @Author: Ibrahim Bashir
# @Date: 7 December 2026
# @Version: 1.0.0
# This script makes invented trip records and the bug that breaks their distance column.

import random

# The perimeter (distance around the edge) of each zone, in kilometres.
# Think of it as a map reference table: it is correct, but it is NOT a trip distance.
ZONE_PERIMETER_KM = {
    "Z1": 21.7,
    "Z2": 14.2,
    "Z3": 9.8,
    "Z4": 17.5,
    "Z5": 12.3,
}


def make_trips(count, seed):
    """Return a list of invented trips with sensible distances and times."""
    # A fixed seed means the "random" trips come out the same every run,
    # so your results can be repeated and compared.
    rng = random.Random(seed)
    trips = []

    for number in range(1, count + 1):
        # Pick a starting zone and a travel mode. About 7 in 10 trips are walks.
        zone = rng.choice(list(ZONE_PERIMETER_KM))
        if rng.random() < 0.7:
            mode = "walk"
            distance_km = rng.uniform(0.3, 2.0)
            speed_m_per_s = rng.uniform(1.0, 1.5)
        else:
            mode = "car"
            distance_km = rng.uniform(2.0, 25.0)
            speed_m_per_s = rng.uniform(8.0, 20.0)

        # Time taken = distance / speed. We convert km to metres and
        # seconds to minutes, and never allow a trip shorter than 1 minute.
        minutes = (distance_km * 1000 / speed_m_per_s) / 60
        duration_min = max(1, round(minutes))

        # Each trip is a dictionary: a set of named values, like one row of a spreadsheet.
        trips.append({
            "id": number,
            "origin_zone": zone,
            "mode": mode,
            "distance_km": round(distance_km, 2),
            "duration_min": duration_min,
        })

    return trips



def apply_zone_bug(trips):
    """Return copies of the trips whose distance is replaced by the zone perimeter.

    This copies the defect described in the paper: the column the checker
    reads as "distance" really holds the size of the starting zone.
    """
    broken = []
    for trip in trips:
        # dict(trip) makes a copy, so the original clean trips stay untouched.
        copy = dict(trip)
        copy["distance_km"] = ZONE_PERIMETER_KM[trip["origin_zone"]]
        broken.append(copy)
    return broken
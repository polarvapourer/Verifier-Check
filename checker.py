# @Author: Ibrahim Bashir
# @Date: 7 December 2026
# @Version: 1.0.0
# This script implements the rule-based checker (the "verifier") and the input check that guards it.

from trips import ZONE_PERIMETER_KM

# Speed limits from the paper: walking above 1.8 metres per second, or any
# motor trip above 60 metres per second, counts as impossible.
SPEED_LIMIT_M_PER_S = {
    "walk": 1.8,
    "car": 60.0,
}


def speed_m_per_s(trip):
    """Work out a trip's average speed in metres per second."""
    metres = trip["distance_km"] * 1000
    seconds = trip["duration_min"] * 60
    return metres / seconds


def find_alerts(trips):
    """Return the trips whose speed breaks the limit for their mode.

    The checker trusts the distance column completely. That trust is
    exactly what goes wrong when the column holds the wrong thing.
    """
    alerts = []
    for trip in trips:
        limit = SPEED_LIMIT_M_PER_S[trip["mode"]]
        if speed_m_per_s(trip) > limit:
            alerts.append(trip)
    return alerts



def distance_column_looks_wrong(trips, max_share=0.2):
    """Check the checker's input before trusting it.

    Count how many trips have a distance exactly equal to their starting
    zone's perimeter. A few could be coincidence; a large share means the
    column probably holds zone sizes rather than trip distances.
    Returns (True or False, the share that matched).
    """
    # An empty list cannot look wrong, and dividing by zero would crash.
    if not trips:
        return False, 0.0

    matches = 0
    for trip in trips:
        perimeter = ZONE_PERIMETER_KM[trip["origin_zone"]]
        if trip["distance_km"] == perimeter:
            matches += 1

    share = matches / len(trips)
    return share > max_share, share
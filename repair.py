# @Author: Ibrahim Bashir
# @Date: 7 December 2026
# @Version: 1.0.0
# This script implements a repair loop that must clear every alert, the way the paper's models were told to.

from checker import find_alerts


def repair_until_clear(trips, max_rounds=10):
    """Keep "fixing" flagged trips until the checker reports no alerts.

    The rule is simple and blind, like a repairer that never doubts the data:
    - a flagged walk becomes a car trip (cars are allowed to go faster);
    - a flagged car trip is deleted, because nothing else can clear it.
    Returns (repaired trips, number of trips changed, number deleted).
    """
    # Work on copies so the caller's list is not changed behind its back.
    current = [dict(trip) for trip in trips]
    changed_ids = set()
    deleted = 0

    # Each round: ask the checker, fix what it flags, then ask again.
    # The round limit stops the loop from running forever if a rule never clears.
    for _ in range(max_rounds):
        flagged_ids = {trip["id"] for trip in find_alerts(current)}
        if not flagged_ids:
            break

        # Rebuild the list: keep unflagged trips, relabel flagged walks,
        # and leave flagged car trips out (that is the deletion).
        kept = []
        for trip in current:
            if trip["id"] not in flagged_ids:
                kept.append(trip)
            elif trip["mode"] == "walk":
                trip["mode"] = "car"
                changed_ids.add(trip["id"])
                kept.append(trip)
            else:
                deleted += 1
                changed_ids.add(trip["id"])
        current = kept

    return current, len(changed_ids), deleted


def walking_share(trips):
    """Return the fraction of trips that are walks (0.0 to 1.0)."""
    if not trips:
        return 0.0
    walks = sum(1 for trip in trips if trip["mode"] == "walk")
    return walks / len(trips)
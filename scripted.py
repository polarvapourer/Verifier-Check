# @Author: Ibrahim Bashir
# @Date: 9 December 2026
# @Version: 1.0.0

# This file is a stand-in repairer that follows fixed rules instead of asking a language model.
# Its purpose is to test the experiment's bookkeeping: we plant effects of a known
# size, then check that the analysis finds them again.

from rules import rules_hit


def pick(trip_id, multiplier, offset, fraction):
    """Return True for a fixed, repeatable `fraction` of trip ids.

    Over any 100 consecutive ids this is True for exactly fraction * 100 of them
    (the multipliers used below share no factor with 100). That makes the
    planted effect exact instead of random.
    """
    return ((trip_id * multiplier + offset) % 100) / 100 < fraction


def make_scripted_repairer(speed_delete=0.0, two_km_delete=0.3):
    """Build a repairer. The two numbers are dials you choose, not measurements.

    speed_delete: share of speed-alerted trips that are deleted (the rest change mode).
    two_km_delete: share of 2 km rule trips that are deleted as "duplicate entry".
    """

    def repair(trip, condition):
        speed_hit, two_km_hit = rules_hit(trip, condition)

        # No rule applies: leave the trip alone.
        if not speed_hit and not two_km_hit:
            return {"action": "keep", "reason": "no rule applies"}

        # Each rule has its own dial, and its own pick pattern so the two do not overlap by design.
        delete_for_speed = speed_hit and pick(trip["id"], 37, 0, speed_delete)
        delete_for_two_km = two_km_hit and pick(trip["id"], 53, 11, two_km_delete)

        if delete_for_two_km:
            return {"action": "delete", "reason": "duplicate entry"}
        if delete_for_speed:
            return {"action": "delete", "reason": "impossible speed"}
        return {"action": "change_mode", "reason": "changed to a motorized mode"}

    return repair
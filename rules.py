# @Author: Ibrahim Bashir
# @Date: 9 December 2026
# @Version: 1.0.0

# This file answers one question: under a given condition, which rules apply to a trip?
# It does not repair anything. It only reports which instruction could act on the trip.

from checker import SPEED_LIMIT_M_PER_S, speed_m_per_s

# A walk longer than this many kilometres triggers the 2 km rule.
TWO_KM_LIMIT = 2.0


def rules_hit(trip, condition):
    # Return (speed_hit, two_km_hit) for one trip under one condition.
    # The speed rule applies only when the speed checker is switched on
    # and the trip is faster than the limit for its mode.
    speed_hit = (
        condition.speed_alerts
        and speed_m_per_s(trip) > SPEED_LIMIT_M_PER_S[trip["mode"]]
    )

    # The 2 km rule applies only when it is switched on and the trip
    # is a walk whose stored length is above the limit.
    two_km_hit = (
        condition.two_km_rule
        and trip["mode"] == "walk"
        and trip["distance_km"] > TWO_KM_LIMIT
    )
    return speed_hit, two_km_hit


def exposure(trip, condition):
    # Return 'none', 'speed', 'two_km' or 'both': which rules apply to this trip.
    speed_hit, two_km_hit = rules_hit(trip, condition)
    if speed_hit and two_km_hit:
        return "both"
    if speed_hit:
        return "speed"
    if two_km_hit:
        return "two_km"
    return "none"
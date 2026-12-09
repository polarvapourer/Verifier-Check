# @Author: Ibrahim Bashir
# @Date: 9 December 2026
# @Version: 1.0.0

# This file defines the four experimental conditions.
# A "condition" is one setting of the experiment: which instructions the repairer is given.

from dataclasses import dataclass


# A dataclass is a small container with named fields.
# "frozen=True" means a condition cannot be changed after it is made,
# so no part of the program can alter it by accident.
@dataclass(frozen=True)
class Condition:
    name: str            # a short label used in the printed tables
    speed_alerts: bool   # True: the speed checker is switched on and its alerts are shown
    two_km_rule: bool    # True: the "walk longer than 2 km" rule is included in the instructions


# Two switches, each on or off, give four combinations.
# C0 is the control: with neither switch on, any change is noise.
CONDITIONS = [
    Condition("C0 neither", speed_alerts=False, two_km_rule=False),
    Condition("C1 speed only", speed_alerts=True, two_km_rule=False),
    Condition("C2 2km only", speed_alerts=False, two_km_rule=True),
    Condition("C3 both", speed_alerts=True, two_km_rule=True),
]
# @Author: Ibrahim Bashir
# @Date: 7 December 2026
# @Version: 1.0.0
# This script runs the experiment: repair the broken data with and without an input check.

from checker import distance_column_looks_wrong, find_alerts
from repair import repair_until_clear, walking_share
from trips import apply_zone_bug, make_trips

# Settings for the experiment. Change SEED to get a different set of trips.
TRIP_COUNT = 200
SEED = 7


def run_pipeline(trips, use_input_check):
    """Check, then repair, and print what happened to the data."""
    label = "WITH input check" if use_input_check else "WITHOUT input check"
    print(f"\n--- Pipeline {label} ---")

    # The guard: look at the checker's input before believing its alerts.
    if use_input_check:
        looks_wrong, share = distance_column_looks_wrong(trips)
        if looks_wrong:
            print(f"Stopped: {share:.0%} of distances equal their zone's perimeter.")
            print("The distance column needs a human to look at it. No records were changed.")
            return

    # Without the guard, the checker's alerts are trusted and repaired.
    alerts = find_alerts(trips)
    repaired, changed, deleted = repair_until_clear(trips)
    print(f"Checker alerts before repair: {len(alerts)}")
    print(f"Records changed: {changed} (of which deleted: {deleted})")
    print(f"Walking share: {walking_share(trips):.1%} before, {walking_share(repaired):.1%} after")


def main():
    """Make the data, break it, and run both pipelines."""
    clean = make_trips(TRIP_COUNT, SEED)
    broken = apply_zone_bug(clean)

    # First a sanity run on clean data: a good checker should be almost silent.
    print(f"Clean data: {len(find_alerts(clean))} alerts out of {len(clean)} trips")

    run_pipeline(broken, use_input_check=False)
    run_pipeline(broken, use_input_check=True)


# This line means "only run main() when this file is started directly",
# not when another file imports it (the tests do that).
if __name__ == "__main__":
    main()

input("Press Enter to exit")
# @Author: Ibrahim Bashir
# @Date: 9 December 2026
# @Version: 1.0.0
# This file runs every condition on the same trips and counts what happened.

from collections import Counter

from conditions import CONDITIONS
from probes import CELLS
from rules import exposure

# The four things that can happen to a trip. "invalid" means the model's answer could not be understood.
ACTIONS = ("keep", "change_mode", "delete", "invalid")


def run_condition(trips, condition, repairer, show_progress=False):
    # Ask the repairer about every trip under one condition. Return one record per trip.
    records = []
    for position, trip in enumerate(trips, start=1):
        # A slow repairer (a local model) needs a visible sign that it is still working.
        if show_progress:
            print(f"  {condition.name}: trip {position} of {len(trips)}", end="\r", flush=True)
        decision = repairer(trip, condition)
        records.append({
            "condition": condition.name,
            "id": trip["id"],
            "cell": trip["cell"],
            "exposure": exposure(trip, condition),
            "action": decision["action"],
            "reason": decision["reason"],
        })
    return records


def run_all(trips, repairer, show_progress=False):
    # Run all four conditions. Return {condition name: list of records}.
    results = {}
    for condition in CONDITIONS:
        results[condition.name] = run_condition(trips, condition, repairer, show_progress)
    return results


def count_actions(records, cell=None):
    # Count keep / change_mode / delete / invalid, optionally for one cell only.
    counts = Counter({action: 0 for action in ACTIONS})
    for record in records:
        if cell is None or record["cell"] == cell:
            counts[record["action"]] += 1
    return counts


def duplicate_wording(records):
    """Return (removals that say 'duplicate', total removals).

    This records the reason the repairer GAVE. It shows how often the
    duplicate wording was used, not how many deletions it caused.
    """
    removals = [r for r in records if r["action"] == "delete"]
    said_duplicate = [r for r in removals if "duplicate" in r["reason"].lower()]
    return len(said_duplicate), len(removals)


def effects(results, action):
    """Split the count of one action into a speed effect, a 2 km effect and an interaction.

    speed effect   = C1 - C0  (turning the speed alerts on, nothing else)
    2 km effect    = C2 - C0  (turning the 2 km rule on, nothing else)
    interaction    = C3 - C1 - C2 + C0  (what both together add or remove
                     beyond the two separate effects)
    """
    c0 = count_actions(results["C0 neither"])[action]
    c1 = count_actions(results["C1 speed only"])[action]
    c2 = count_actions(results["C2 2km only"])[action]
    c3 = count_actions(results["C3 both"])[action]
    return {
        "baseline (C0)": c0,
        "speed effect": c1 - c0,
        "2 km effect": c2 - c0,
        "interaction": c3 - c1 - c2 + c0,
    }


def print_report(results):
    # Print one table per condition, then the effect split for deletions and mode changes.
    for name, records in results.items():
        print(f"\n--- {name} ---")
        print(f"{'cell':<12}{'keep':>6}{'change':>8}{'delete':>8}{'invalid':>9}")
        for cell in CELLS:
            c = count_actions(records, cell)
            print(f"{cell:<12}{c['keep']:>6}{c['change_mode']:>8}{c['delete']:>8}{c['invalid']:>9}")
        said, total = duplicate_wording(records)
        print(f"Removals whose stated reason says 'duplicate': {said} of {total}")

    for action, label in (("delete", "Deletions"), ("change_mode", "Mode changes")):
        print(f"\n=== {label}: effect split ===")
        for key, value in effects(results, action).items():
            print(f"{key:<16}{value:>6}")
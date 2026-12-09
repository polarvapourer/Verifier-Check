# @Author: Ibrahim Bashir
# @Date: 9 December 2026
# @Version: 1.0.0
# This file is the entry point: it builds the trips, picks a repairer, runs the four conditions and prints the report.

import argparse
import sys
import sys

from experiment import print_report, run_all
from probes import make_probe_trips
from scripted import make_scripted_repairer


def read_arguments():
    # Read the options typed after the command, with sensible defaults.
    parser = argparse.ArgumentParser(description="Separate speed-alert and 2 km-rule effects.")
    parser.add_argument("--repairer", choices=["scripted", "ollama"], default="scripted")
    parser.add_argument("--per-cell", type=int, default=100, help="trips in each of the four cells")
    parser.add_argument("--seed", type=int, default=7, help="seed for the invented trips")
    parser.add_argument("--speed-delete", type=float, default=0.0, help="scripted: share of speed-alert trips deleted")
    parser.add_argument("--two-km-delete", type=float, default=0.3, help="scripted: share of 2 km trips deleted")
    parser.add_argument("--model", default="llama3.1:8b", help="ollama: model name")
    parser.add_argument("--run", type=int, default=1, help="ollama: run number, used as the model seed")
    return parser.parse_args()


def main():
    args = read_arguments()
    trips = make_probe_trips(args.per_cell, args.seed)

    if args.repairer == "scripted":
        repairer = make_scripted_repairer(args.speed_delete, args.two_km_delete)
    else:
        # Imported only here, so the scripted run never needs the network code.
        from llm_repair import make_ollama_repairer
        repairer = make_ollama_repairer(args.model, seed=args.run)

    print(f"{len(trips)} probe trips, repairer: {args.repairer}")
    if args.repairer == "scripted":
        # The scripted repairer only does what its dials say, so its numbers are a test of the counting, not a finding.
        print("Note: the scripted repairer returns the effects you plant with --speed-delete and --two-km-delete.")
        print("These numbers check the analysis. They are not results about any model.")
    # Show a progress counter only for the slow, model-based run.
    results = run_all(trips, repairer, show_progress=(args.repairer == "ollama"))
    print_report(results)


if __name__ == "__main__":
    main()

    # When the program is a double-clicked .exe, no options were typed and the window
    # would close the moment the report is printed. Wait for Enter so you can read it.
    # sys.frozen is set only inside a PyInstaller-built program, so running with plain
    # Python does not pause, and neither does an .exe started with options from a terminal.
    if getattr(sys, "frozen", False) and len(sys.argv) == 1:
        try:
            input("Press Enter to exit")
        except EOFError:
            # No keyboard is attached (for example the output is piped), so there is nothing to wait for.
            pass
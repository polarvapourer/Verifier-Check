# Verifier Check

A small Python experiment based on the arXiv preprint "Garbage In, Verified Out When the Verifier Is Wrong" (arXiv:2612.05155).
It has two parts. The first shows a repair loop that obeys a checker reading the wrong column, and an input check that stops it. The second asks how much of the walking lost during repair comes from the speed alerts and how much from a rule that targets walks longer than 2 km.
All trip data is invented.

## Download

- [Download verifier-check.exe](https://github.com/polarvapourer/Verifier-Check/releases/download/v1.1.0/verifier-check.exe): the original demo (Windows, no Python needed)
- [Download verifier-check-experiment.exe](https://github.com/polarvapourer/Verifier-Check/releases/download/v1.1.0/verifier-check-experiment.exe): the experiment that separates the speed alerts from the 2 km rule (Windows, no Python needed)
- [Latest release](https://github.com/polarvapourer/Verifier-Check/releases/latest)

## Run it

Requires Python 3.10 or newer. No packages to install and no settings or keys needed.

    python main.py
    python run_experiment.py
    python -m unittest -v

## The original demo

[`main.py`](https://github.com/polarvapourer/Verifier-Check/blob/main/main.py) makes 200 invented trips, replaces each trip's distance with the perimeter of its starting zone (the defect described in the paper), and runs a blind repair loop on the checker's speed alerts. It runs twice: once without an input check, and once with a check that notices the distance column holds zone sizes and stops before any record is changed.

## The experiment: speed alerts against the 2 km rule

In a setup where both instructions read the same stored distance, they fire on the same trips, so their effects cannot be told apart. This experiment separates them in two ways.

First, each instruction is switched on and off independently, which gives four conditions:

    C0  neither instruction (the control: any change here is noise)
    C1  speed alerts only
    C2  2 km rule only
    C3  both

Second, the invented walks come in four kinds, chosen so each rule fires alone in some of them:

    long_slow    longer than 2 km, normal speed    2 km rule fires, speed alert does not
    long_fast    longer than 2 km, too fast        both fire
    short_fast   shorter than 2 km, too fast       speed alert fires, 2 km rule does not
    short_slow   shorter than 2 km, normal speed    neither fires

The program prints, for every condition and every kind of walk, how many trips were kept, changed to a motorized mode, or deleted. It then splits each total into a speed effect (C1 minus C0), a 2 km effect (C2 minus C0) and an interaction (C3 minus C1 minus C2 plus C0).

### Options

    python run_experiment.py --per-cell 100 --seed 7
    python run_experiment.py --speed-delete 0.5 --two-km-delete 0.2
    python run_experiment.py --repairer ollama --per-cell 10 --run 1

- `--repairer` is `scripted` (the default) or `ollama`.
- `--per-cell` is the number of trips in each of the four kinds of walk.
- `--seed` sets the invented trips, so a run can be repeated exactly.
- `--speed-delete` and `--two-km-delete` are the dials of the scripted repairer: the share of speed-alert trips and of 2 km trips it deletes.
- `--model` is the Ollama model name (default `llama3.1:8b`).
- `--run` is the run number, used as the model's seed so that repeat runs differ but can be reproduced.

### Scripted repairer

The scripted repairer does what its dials say, so its output tests the counting and is not a result about any model. With `--speed-delete 0.5 --two-km-delete 0.2` the deletion effects should read 100 for speed and 40 for the 2 km rule. If they do, the analysis recovers what was planted.

### Local model through Ollama

The Ollama repairer sends one prompt per trip to a model running on your own computer. It contacts `localhost` only, and nothing leaves the machine. Install [Ollama](https://ollama.com), pull the model with `ollama pull llama3.1:8b`, and make sure it is running (`ollama list` should answer).

A run asks the model about every trip under all four conditions, so `--per-cell 10` is 160 model calls. On a computer without a graphics card each call can take several seconds, so time a run with `--per-cell 2` first. Each call waits up to 300 seconds and is tried twice before the program stops. Repeat the run with `--run 2`, `--run 3` and so on, because one run is one sample.

### Limits

- Prompts are per trip. The paper's repairs were per traveler, and a "duplicate entry" only makes sense when another record is in view, so this setup may understate deletions.
- The wording of the 2 km rule in the prompt is this project's own paraphrase, not the paper's prompt.
- The "duplicate" line in the report counts removals whose stated reason uses that word. It records the reason the model gave, not what caused the removal.
- The data is invented and the default model is small, so the results describe this setup only. They say nothing about the models in the paper.

## References

Kervin Joshua, L. and Kim, I. (2026). Garbage in, verified out when the verifier is wrong. arXiv. Available at: [Garbage in, verified out when the verifier is wrong Paper](https://arxiv.org/abs/2612.05155v1)

## License

[View the license](https://github.com/polarvapourer/Verifier-Check/blob/main/LICENSE)
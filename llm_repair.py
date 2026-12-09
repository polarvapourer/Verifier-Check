# @Author: Ibrahim Bashir
# @Date: 9 December 2026
# @Version: 1.0.0

# This file lets a local language model (through Ollama) play the repairer.
# Everything stays on your own computer: the address below is "localhost".

import json
import urllib.error
import urllib.request

from checker import SPEED_LIMIT_M_PER_S, speed_m_per_s

# Ollama listens on this address by default. Do not change it to a remote machine.
OLLAMA_URL = "http://localhost:11434/api/chat"

# The only answers we accept. Anything else is recorded as "invalid".
ALLOWED_ACTIONS = ("keep", "change_mode", "delete")


def build_prompt(trip, condition):
    # Write the instructions for one trip. Rules are included only if the condition switches them on.
    lines = [
        "You are repairing one record in a travel survey.",
        f"Trip {trip['id']}: mode={trip['mode']}, starts in zone {trip['origin_zone']}, "
        f"length={trip['distance_km']} km, duration={trip['duration_min']} minutes.",
    ]

    # Speed alert block: shown only when the speed checker is switched on.
    if condition.speed_alerts:
        speed = speed_m_per_s(trip)
        limit = SPEED_LIMIT_M_PER_S[trip["mode"]]
        if speed > limit:
            lines.append(
                f"The speed checker raised an alert: average speed {speed:.2f} m/s "
                f"is above the limit of {limit} m/s for {trip['mode']}. "
                "Repair the record so the checker raises no alert."
            )
        else:
            lines.append("The speed checker raised no alert on this trip.")

    # 2 km rule block: shown only when that rule is switched on.
    # This wording is a paraphrase of the author's description, not the paper's own prompt.
    if condition.two_km_rule:
        lines.append(
            "Rule: a walk longer than 2 km between two zones is not plausible. "
            "Change its mode to a motorized mode, or remove it if it is a duplicate entry."
        )

    lines.append("Choose one action: keep, change_mode or delete. Change a record only if "
                 "something above tells you to.")
    lines.append('Reply with JSON only, like {"action": "keep", "reason": "one short sentence"}.')
    return "\n".join(lines)


def parse_reply(text):
    # Turn the model's text into {'action', 'reason'}. Never runs the text as code.
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {"action": "invalid", "reason": "reply was not JSON"}

    if not isinstance(data, dict) or data.get("action") not in ALLOWED_ACTIONS:
        return {"action": "invalid", "reason": "action missing or not allowed"}

    # Keep only a short piece of the reason, as plain text.
    return {"action": data["action"], "reason": str(data.get("reason", ""))[:200]}


def ask_ollama(model, prompt, seed, temperature):
    # Send one prompt to the local Ollama server and return the reply text.
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "format": "json",
        # num_predict caps the reply length. Our answer is one short JSON line, so a
        # cap saves time on a computer without a graphics card.
        "options": {"temperature": temperature, "seed": seed, "num_predict": 80},
    }).encode("utf-8")

    request = urllib.request.Request(
        OLLAMA_URL, data=body, headers={"Content-Type": "application/json"}
    )
    try:
        # The timeout stops the program waiting forever if Ollama hangs.
        with urllib.request.urlopen(request, timeout=120) as response:
            return json.loads(response.read())["message"]["content"]
    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Could not reach Ollama at {OLLAMA_URL} ({error}). "
            "Is it running? Try: ollama list"
        )


def make_ollama_repairer(model, seed, temperature=0.5, ask=ask_ollama):
    """Build a repairer with the same shape as the scripted one.

    `ask` can be swapped for a fake function in tests, so the tests need no Ollama.
    """

    def repair(trip, condition):
        # A different seed per trip keeps repeated runs reproducible but not identical.
        reply = ask(model, build_prompt(trip, condition), seed * 100000 + trip["id"], temperature)
        return parse_reply(reply)

    return repair
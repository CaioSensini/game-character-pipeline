"""Prints the scoreboard of every character in a character-pipeline folder and writes scoreboard.md there.

    python scoreboard.py character-pipeline/            the table
    python scoreboard.py character-pipeline/ --stall    also says which stages stopped improving
    python scoreboard.py character-pipeline/ --lang pt  notes and headings in Portuguese

It reads <folder>/<character>/state.json. See templates/state.json for the fields.
"""
import argparse
import json
import sys
from pathlib import Path

STAGES = ["design", "technical", "animation", "skills", "lineup"]
CUTS = {"design": 8.0, "technical": 7.0, "animation": 7.0, "skills": 7.0, "lineup": 8.0}
FLOORS = {"design": 7.0, "technical": 0.0, "animation": 6.5, "skills": 6.5, "lineup": 7.0}
STALL_FROM_ROUND = 4
STALL_GAIN = 0.3

WORDS = {
    "en": {
        "character": "Character", "design": "Design", "technical": "Technical", "animation": "Animation",
        "skills": "Skills", "lineup": "Line-up", "accepted": "you accepted", "pending": "your decision",
        "self": "self-assessed", "spent": "Spent", "of": "of", "no_cap": "no cap set", "at_cap": "CAP REACHED",
        "stalled": "stopped improving", "rounds": "rounds", "best_before": "best before", "last_two": "last two",
        "stuck": "stuck on", "hard": "a hard limit failed", "item": "one item at", "na": "n/a",
        "none": "No character with a state.json in", "legend":
            "✓ passed · ✗ below the cut, or one item under its floor · * scored without an independent critic"
            " · - not judged yet · n/a not in this character's scope",
    },
    "pt": {
        "character": "Personagem", "design": "Desenho", "technical": "Técnica", "animation": "Animação",
        "skills": "Skills", "lineup": "Conjunto", "accepted": "você aceitou", "pending": "falta você decidir",
        "self": "nota própria", "spent": "Gasto", "of": "de", "no_cap": "sem teto definido", "at_cap": "TETO ATINGIDO",
        "stalled": "parou de subir", "rounds": "rodadas", "best_before": "melhor antes", "last_two": "duas últimas",
        "stuck": "travado em", "hard": "um limite obrigatório falhou", "item": "um item com", "na": "não tem",
        "none": "Nenhum personagem com state.json em", "legend":
            "✓ passou · ✗ abaixo da nota de corte, ou com um item abaixo do mínimo · * nota dada sem crítico independente"
            " · - ainda não avaliado · não tem: fora do escopo deste personagem",
    },
}


def number(value, lang):
    text = f"{value:.1f}"
    return text.replace(".", ",") if lang == "pt" else text


def stalled(scores):
    """From the fourth round on: the best of the last two rounds is not 0.3 above the best before them."""
    if len(scores) < STALL_FROM_ROUND:
        return None
    before, last = max(scores[:-2]), max(scores[-2:])
    return (before, last) if last < before + STALL_GAIN else None


def cell(state, stage, words, lang):
    rounds = state.get("reviews", {}).get(stage) or []
    if not rounds:
        # "-" is a stage not judged yet; n/a is a stage this character's project does not have.
        return words["na"] if stage in state.get("out_of_scope", []) else "-"
    latest = rounds[-1]
    score = float(latest["score"])
    cut = float(state.get("cuts", {}).get(stage, CUTS[stage]))
    floor = float(state.get("floors", {}).get(stage, FLOORS[stage]))
    lowest = latest.get("lowest", {}).get("score")
    passed = score >= cut and (lowest is None or float(lowest) >= floor) and latest.get("hard_limits", True)
    decision = state.get("decisions", {}).get(stage, {})
    notes = []
    if decision.get("status") in ("accepted", "pending"):
        notes.append(words[decision["status"]])
    if decision.get("note"):
        notes.append(decision["note"])
    # A score at the cut that still fails needs its reason next to it, or the mark looks like a mistake.
    if score >= cut and not passed and decision.get("status") not in ("accepted", "pending"):
        if not latest.get("hard_limits", True):
            notes.insert(0, words["hard"])
        else:
            item = latest["lowest"].get("item") or words["item"]
            notes.insert(0, f"{item} {number(float(lowest), lang)}")
    text = number(score, lang)
    if latest.get("assessed_by") == "self":
        text += "*"
    # A stage the person accepted below the cut is accepted, not passed: it gets the note and no mark.
    if decision.get("status") not in ("accepted", "pending") or passed:
        text += " ✓" if passed else " ✗"
    if notes:
        text += f" ({'; '.join(notes)})"
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--stall", action="store_true")
    parser.add_argument("--lang", choices=sorted(WORDS), default="en")
    parser.add_argument("--no-write", action="store_true", help="print only, do not write scoreboard.md")
    args = parser.parse_args()
    words = WORDS[args.lang]

    states = []
    for path in sorted(args.folder.glob("*/state.json")):
        try:
            states.append((path.parent.name, json.loads(path.read_text(encoding="utf-8"))))
        except json.JSONDecodeError as error:
            sys.exit(f"{path}: {error}")
    if not states:
        sys.exit(f"{words['none']} {args.folder}")

    used = [s for s in STAGES if any(state.get("reviews", {}).get(s) for _, state in states)] or STAGES[:1]
    rows = [[state.get("character", folder)] + [cell(state, s, words, args.lang) for s in used] for folder, state in states]
    head = [words["character"]] + [words[s] for s in used]
    widths = [max(len(row[i]) for row in [head] + rows) for i in range(len(head))]
    line = lambda row: "| " + " | ".join(text.ljust(width) for text, width in zip(row, widths)) + " |"
    out = [line(head), "|" + "|".join("-" * (width + 2) for width in widths) + "|"] + [line(row) for row in rows]
    out += ["", words["legend"], ""]

    for folder, state in states:
        spend = state.get("spend", {})
        total = sum(float(entry.get("amount", 0)) for entry in spend.get("ledger", []))
        unit = spend.get("unit", "")
        name = state.get("character", folder)
        if spend.get("cap") is None:
            out.append(f"{name}: {words['spent']} {total:g} {unit} ({words['no_cap']})".rstrip())
        else:
            flag = f"  {words['at_cap']}" if total >= float(spend["cap"]) else ""
            out.append(f"{name}: {words['spent']} {total:g} {words['of']} {float(spend['cap']):g} {unit}{flag}".rstrip())

    if args.stall:
        out.append("")
        for folder, state in states:
            for stage in STAGES:
                rounds = state.get("reviews", {}).get(stage) or []
                found = stalled([float(r["score"]) for r in rounds])
                if not found:
                    continue
                before, last = found
                where = rounds[-1].get("lowest", {}).get("item")
                tail = f"; {words['stuck']}: {where}" if where else ""
                out.append(
                    f"{state.get('character', folder)} / {words[stage]}: {words['stalled']} "
                    f"({len(rounds)} {words['rounds']}; {words['best_before']} {number(before, args.lang)}, "
                    f"{words['last_two']} {number(last, args.lang)}{tail})"
                )

    text = "\n".join(out) + "\n"
    sys.stdout.reconfigure(encoding="utf-8")
    print(text, end="")
    if not args.no_write:
        (args.folder / "scoreboard.md").write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

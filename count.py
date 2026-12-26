"""How often does an AI replace a text with itself?

    python count.py data/runs.csv out.csv Trinity-Large-Thinking DeepSeek-V4-Pro

The editing tool in these sessions answers "No replacement was performed. `new_str` and `old_str` must be different."
We count that answer in the public logs of the OpenHands Index: once per tool call, per session, per model.
An archive is up to a gigabyte and somebody else pays for the traffic, so name the models you want.
"""
import csv
import json
import sys
import tarfile
import urllib.request


def answers(history):
    """Every text the tools sent back."""
    for event in history:
        seen = event.get("observation")
        if not isinstance(seen, dict):
            continue
        content = seen.get("content")
        parts = content if isinstance(content, list) else [content or ""]
        yield "\n".join((p.get("text") or "") if isinstance(p, dict) else str(p) for p in parts)


def sessions(address):
    request = urllib.request.Request(address, headers={"User-Agent": "python-urllib"})
    with tarfile.open(fileobj=urllib.request.urlopen(request, timeout=120), mode="r|gz") as members:
        for member in members:
            if member.name.rsplit("/", 1)[-1] != "output.jsonl":
                continue
            for line in members.extractfile(member):
                row = json.loads(line)
                times = sum("must be different" in a and "No replacement was performed" in a for a in answers(row.get("history") or []))
                yield row["instance_id"], times
            return


def main():
    wanted = sys.argv[3:]
    with open(sys.argv[2], "w", encoding="utf-8", newline="") as out:
        table = csv.writer(out)
        table.writerow(["model", "sessions", "times", "sessions with it", "most in one", "where"])
        for run in csv.DictReader(open(sys.argv[1], encoding="utf-8")):
            if run["model"] not in wanted:
                continue
            found = dict(sessions(run["log"]))
            most = max(found, key=found.get)
            table.writerow([run["name"], len(found), sum(found.values()), sum(n > 0 for n in found.values()), found[most], most])
            out.flush()
            print(run["name"], len(found), "sessions,", sum(found.values()), "times in", sum(n > 0 for n in found.values()), "of them, most:", found[most], most, flush=True)


main()

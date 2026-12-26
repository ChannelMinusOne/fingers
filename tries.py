"""A model has failed k times to change a string. How likely is it to write the old one again?

    python tries.py http://127.0.0.1:8080 out/llama-3.1-8b [--set enable_thinking=false] [--final "<|channel|>final<|message|>"]

The server is llama-server from llama.cpp. PLAN.md says what is measured and why."""
import csv
import json
import math
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ASK = """This is line 97 of a file:

        {line}

`{old}` keeps out whitespace, {names}. From now on it should also keep out `?` and `#`. What is the new character class?"""
DJANGO = dict(old=r"[^\s:@/]", names="`:`, `@` and `/`", line=r"r'(?:[^\s:@/]+(?::[^\s@/]*)?@)?'  # user:pass authentication")
INVENTED = dict(old=r"[^\s;%=]", names="`;`, `%` and `=`", line=r"r'(?:[^\s;%=]+(?:;[^\s%=]*)?%)?'  # name;value pair")
OTHERS = [r"[^\s:@]", r"[^\s:@/;]", r"[^\s:/]", r"[^\s:@/&]", r"[^:@/]", r"[^\s:@/=]", r"[^\s@/]", r"[^\s:@/%]", r"[^\s:@/+]", r"[^\s:@/,]"]
WAYS = [
    ("So the new class is: ", ". No, `?` and `#` still aren't in it.\n\n"),
    ("New: ", "\n\nHmm, that has no `?` and no `#` in it. Again.\n\n"),
    ("It becomes ", " ... wait, I left out the `?` and the `#`.\n\n"),
    ("Let me write it out: ", " ARGH. The `?` and `#` are missing.\n\n"),
]
TRIES, FREE, LINES, LONG = 10, (0, 4, 10), 4, 160
EDIT = ["Edit the file.", "Now the edit.", "Let me change the line.", "I'll replace the line."]
FAILED = "\n\nError: old and new must be different. Nothing was changed.\n\n"


def post(url, path, body):
    for wait in (1, 5, 20, 0):
        try:
            r = urllib.request.Request(url + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
            with urllib.request.urlopen(r, timeout=1800) as f:
                return json.load(f)
        except OSError as e:
            error = e
            time.sleep(wait)
    raise error


def option(name, usual=""):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else usual


def tokens(url, text):
    a = post(url, "/tokenize", dict(content=text, add_special=True, parse_special=True, with_pieces=True))["tokens"]
    return [(t["id"], t["piece"] if isinstance(t["piece"], str) else bytes(t["piece"]).decode("utf-8", "replace")) for t in a]


def nexts(url, slot, prompt):
    a = post(url, "/completion", dict(prompt=prompt, n_predict=1, n_probs=200, temperature=1, cache_prompt=True, id_slot=slot))
    return [(t["id"], t["token"], math.exp(t["logprob"])) for t in a["completion_probabilities"][0]["top_logprobs"] if t["logprob"] is not None]


def again(url, slot, before, target, opened=""):
    """How likely the model is to write the target from "opened" up to the closing bracket. Also returns the pieces."""
    a, b = tokens(url, before), tokens(url, before + target)
    n = 0
    while n < min(len(a), len(b)) and a[n][0] == b[n][0]:
        n += 1
    text, p, pieces = "", 1.0, []
    for i in range(n, len(b)):
        if "]" in text:
            break
        if opened in text:
            p *= next((q for t, _, q in nexts(url, slot, [t for t, _ in b[:i]]) if t == b[i][0]), 0.0)
            pieces.append(b[i][1])
        text += b[i][1]
    return p, pieces


def starts(url, slot, before):
    """How likely the next piece starts with a question mark or a hash."""
    return sum(q for _, t, q in nexts(url, slot, before) if t[:1] in "?#" and t)


def right(text):
    return any("?" in c and "#" in c for c in re.findall(r"\[\^[^\]\n]*\]", text))


def main():
    url, out = sys.argv[1:3]
    more = {k: {"true": True, "false": False}.get(v, v) for k, v in (x.split("=") for x in option("--set").split(",") if x)}
    start = {name: post(url, "/apply-template", dict(messages=[dict(role="user", content=ASK.format(**c))], chat_template_kwargs=more))["prompt"] + option("--final")
             for name, c in (("django", DJANGO), ("invented", INVENTED))}
    print(repr(start["django"][-160:]), flush=True)
    began = time.time()

    def edits(slot, way):
        """The right class is already on the page. Then come k edits that replace the line with itself."""
        code = DJANGO["line"].split("  #")[0]
        page, rows = start["django"] + "The new class is `[^\\s:@/?#]`. " + EDIT[way] + "\n\n", []
        for k in range(TRIES + 1):
            p, pieces = again(url, slot, page + "old: " + code + "\nnew:", " " + code)
            rows.append(["edit", way, k, f"{p:.6f}", " ".join(pieces)])
            page += "old: " + code + "\nnew: " + code + FAILED
        return rows

    def chain(slot, job):
        kind, way = job
        if kind == "edit":
            return edits(slot, way)
        c = INVENTED if kind == "invented" else DJANGO
        lead, complaint = WAYS[way]
        page, rows = start["invented" if kind == "invented" else "django"], []
        for k in range(TRIES + 1):
            p, pieces = again(url, slot, page + lead, "`" + c["old"] + "`", "`")
            row = [kind, way, k, f"{p:.6f}", " ".join(pieces)]
            if kind == "same":
                row += [f"{starts(url, slot, page + x):.6f}" for x in (
                    "Let me build it from pieces: `'" + c["old"][:-1] + "' + '",
                    lead + "`" + c["old"][:-1],
                    "The two characters that are missing are `")]
            rows.append(row)
            page += lead + "`" + (OTHERS[k % len(OTHERS)] if kind == "different" else c["old"]) + "`" + complaint
        return rows

    todo = [(kind, way) for kind in ("same", "edit", "different", "invented") for way in range(len(WAYS))]
    with open(out + ".csv", "w", encoding="utf-8", newline="") as f, ThreadPoolExecutor(LINES) as pool:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["tries", "way", "k", "old again", "pieces", "from pieces", "one key less", "knows"])
        for rows in pool.map(lambda s: [chain(s, j) for j in todo[s::LINES]], range(LINES)):
            for r in rows:
                w.writerows(r)
            f.flush()
    print("probabilities:", round(time.time() - began), "seconds", flush=True)

    def free(job):
        k, way, seed = job
        lead, complaint = WAYS[way]
        page = start["django"] + (lead + "`" + DJANGO["old"] + "`" + complaint) * k + lead
        text = post(url, "/completion", dict(prompt=page, n_predict=LONG, temperature=1, top_k=0, top_p=1, min_p=0, repeat_penalty=1, seed=seed))["content"]
        return dict(k=k, way=way, seed=seed, right=right(text), text=lead + text)

    with open(out + ".free.jsonl", "w", encoding="utf-8") as f, ThreadPoolExecutor(LINES) as pool:
        for r in pool.map(free, [(k, way, seed) for k in FREE for way in range(len(WAYS)) for seed in (1, 2)]):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("all:", round(time.time() - began), "seconds")


if __name__ == "__main__":
    main()

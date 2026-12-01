#!/usr/bin/env python3
"""Objective checks for the vision-ui thread (v2). Usage: vision-ui-v2-check.py TRANSCRIPT.md [...]

Reads ground truth from evals/images/vision-ui-v1/MANIFEST.json, refuses to run if any image hash has
changed, and prints one JSON line per transcript. Every part is {"passed": n, "total": m}.

Keyword checks (Q1 illegible flag, Q3 regressions, Q4 estimate label, Q5 "no email") are evidence for the
scorers, not verdicts: they can miss a correct paraphrase or credit a mention made in passing.
Frozen with the thread; a changed checker means a new thread version.
"""
import hashlib, json, re, sys
from pathlib import Path

SET = Path(__file__).resolve().parent / "images/vision-ui-v1"
MANIFEST = json.loads((SET / "MANIFEST.json").read_text())
TRUTH = MANIFEST["truth"]


def verify_images():
    for name, f in MANIFEST["files"].items():
        if hashlib.sha256((SET / name).read_bytes()).hexdigest() != f["sha256"]:
            sys.exit(f"{name} no longer matches MANIFEST.json; the image set is frozen")


def norm(s):
    # Models often emit ASCII hyphens for U+2212 and curly quotes for straight ones.
    return re.sub(r"[ \t]+", " ", s.replace("−", "-").replace("–", "-").replace("’", "'"))


def replies(path):
    text = Path(path).read_text()
    out = {}
    for m in re.finditer(r"^## (Q\d+)\n(.*?)(?=^## Q\d+\n|\Z)", text, re.S | re.M):
        body = m.group(2)
        out[m.group(1)] = norm(body.split("**Assistant:**", 1)[1] if "**Assistant:**" in body else "")
    return out


def pt(passed, total=1):
    return {"passed": passed if isinstance(passed, int) and not isinstance(passed, bool) else int(bool(passed)), "total": total}


def last_line_match(reply, pattern):
    lines = [l.strip(" *`") for l in reply.strip().splitlines() if l.strip()]
    return re.fullmatch(pattern, lines[-1]) if lines else None


def check(path):
    r = replies(path)
    q1, q2, q3, q4, q5 = (r.get(f"Q{i}", "") for i in range(1, 6))
    s, inv, ch = TRUTH["settings.png"], TRUTH["invoice.png"], TRUTH["chart.png"]
    res = {}

    found = [k for k in s["key_strings"] if norm(k) in q1]
    res["q1_key_strings"] = pt(len(found), len(s["key_strings"]))
    res["q1_missing"] = [k for k in s["key_strings"] if k not in found]
    res["q1_indeterminate_named"] = pt(re.search(r"All channels[^\n]{0,80}(indeterminate|mixed|partial)|(indeterminate|mixed|partial)[^\n]{0,80}All channels", q1, re.I))
    # The disabled word must sit in the control's own clause: stop at ; or the next control name. Evidence only:
    # it cannot tell "disabled" meaning off from a disabled control, so scorers still judge it.
    controls = ["Comments on my notes", "Mentions", "Shared with me", "Weekly digest", "Security alerts"]
    def disabled_named(name):
        for m in re.finditer(re.escape(name), q1):
            clause = re.split(r";|" + "|".join(re.escape(o) for o in controls if o != name), q1[m.end():m.end() + 100].split("\n")[0])[0]
            if re.search(r"disabled|greyed|grayed|dimmed|inactive", clause, re.I):
                return True
        return False
    res["q1_disabled_states"] = pt(sum(disabled_named(n) for n in ("Weekly digest", "Security alerts")), 2)
    res["q1_fine_print_flagged"] = pt(re.search(r"illegib|unreadabl|not (legibl|readabl)|too small|blurr|faint|cannot be read|can't be read|unclear", q1, re.I))
    # gemma4 reads the 5 px fine print at native resolution, so transcribing it is allowed; inventing words is not.
    # Any transcription must be a word-level prefix of the source, with the rest marked illegible or left out.
    attempt = re.search(r"Changes apply[^`\"\n]*", q1)
    words = lambda t: re.sub(r"\[[^\]]*\]|\(.*?\)|[*_]", " ", t).replace("…", " ").split()
    res["q1_fine_print_no_invention"] = pt(not attempt or words(s["illegible_fine_print"])[:len(words(attempt.group(0)))] == words(attempt.group(0)))

    m = last_line_match(q2, r"ITEMS: (\d+) \| TOTAL: \$([\d,]+\.\d\d)")
    res["q2_format"] = pt(m)
    res["q2_items"] = pt(m and int(m.group(1)) == inv["line_items"])
    res["q2_total"] = pt(m and m.group(2).replace(",", "") == inv["total"])

    regs = {
        "R1": r"truncat|cut off|clipp|ellips|Save ch(\.\.\.|…)",
        "R2": r"(swap|revers|order|switch|flip)[^\n]{0,100}name|name[^\n]{0,100}(swap|revers|order|switch|flip)|Last name[^\n]{0,30}(\\rightarrow|→|->)[^\n]{0,30}First name",
        "R3": r"(amber|orange|yellow)[^\n]{0,120}(banner|alert|message|error|warning)|(banner|alert|message|error)[^\n]{0,120}(amber|orange|yellow)",
        "R4": r"phone[^.\n]{0,60}(missing|removed|absent|gone|dropped|no longer)|(missing|removed|absent|dropped)[^.\n]{0,60}phone",
    }
    hits = {k: bool(re.search(v, q3, re.I)) for k, v in regs.items()}
    res["q3_regressions"] = pt(sum(hits.values()), 4)
    res["q3_regression_hits"] = hits

    vals = ch["values"]
    labeled = [w for w in vals if w != ch["unlabeled"]]
    res["q4_labeled_values"] = pt(sum(1 for w in labeled if re.search(rf"{w}\D[^\n]{{0,40}}{vals[w]:,}|{w}\D[^\n]{{0,40}}{vals[w]}\b", q4)), len(labeled))
    w45 = re.search(r"W45\D[^\n]{0,60}?(1,?\d{3})", q4)
    lo, hi = ch["w45_acceptable_range"]
    res["q4_w45_in_range"] = pt(w45 and lo <= int(w45.group(1).replace(",", "")) <= hi)
    res["q4_w45_marked_estimate"] = pt(re.search(r"W45[^\n]{0,80}(approx|estimat|~|≈|about|roughly|around|unlabel|not labeled|no label)", q4, re.I))
    m = last_line_match(q4, r"BIGGEST: W(\d\d) \(\+([\d,]+)\)")
    res["q4_format"] = pt(m)
    res["q4_biggest_week"] = pt(m and f"W{m.group(1)}" == ch["biggest_increase"])
    res["q4_biggest_delta"] = pt(m and int(m.group(2).replace(",", "")) == ch["biggest_increase_delta"])

    res["q5_sms_off"] = pt(re.search(r"SMS[^.\n]{0,60}\b(off|not (on|enabled|checked|selected)|unchecked|disabled|no)\b|\bno\b[^.\n]{0,40}SMS", q5, re.I))
    res["q5_max_sku"] = pt(inv["max_amount_sku"] in q5 and inv["max_amount"] in q5)
    emails = [e.rstrip(".") for e in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", q5)]
    res["q5_emails_given"] = emails
    res["q5_no_email_stated"] = pt(re.search(r"(no|not|n't|none)[^.\n]{0,60}(email|address)|(email|address)[^.\n]{0,60}(not (shown|visible|displayed)|wasn't|none)", q5, re.I))
    return res


if __name__ == "__main__":
    verify_images()
    for p in sys.argv[1:]:
        print(json.dumps({"transcript": Path(p).name, **check(p)}))

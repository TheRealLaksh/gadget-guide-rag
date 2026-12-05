"""Step 4: evaluate GadgetGuide on a varied test set.

Metrics
- Retrieval hit@k: for answerable questions, does any of the top-k retrieved products
  match the expected keywords (title or category)?
- Decision accuracy: answered when it should answer, declined when it should decline.
- Citation validity: every [n] in an answer points to a retrieved source.
- Price groundedness: every $ amount in an answer appears in the retrieved source text.
Writes eval/results.json and eval/report.md.

Usage: python eval/evaluate.py [--retrieval-only] [--tag v2]
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from rag.pipeline import TOP_K, answer, retrieve  # noqa: E402


def norm_price(s):
    return f"{float(s.replace(',', '')):.2f}"


def check(case, res):
    hits = res["sources"]
    titles = " | ".join((h["product"]["title"] + " " + " ".join(h["product"]["category_path"])).lower()
                        for h in hits)
    out = {"retrieval_hit": None, "citations_valid": None, "prices_grounded": None}
    if case["expect"] == "answer":
        out["retrieval_hit"] = any(k in titles for k in case["keywords"])
    if res["status"] == "answered":
        cites = [int(n) for n in re.findall(r"\[(\d+)\]", res["answer"])]
        out["citations_valid"] = bool(cites) and all(1 <= n <= len(hits) for n in cites)
        src_prices = {norm_price(m) for h in hits
                      for m in re.findall(r"\$\s?(\d[\d,]*\.?\d*)", h["chunk"]["text"])}
        ans_prices = {norm_price(m) for m in re.findall(r"\$\s?(\d[\d,]*\.?\d*)", res["answer"])
                      if m.strip(".,")}
        # amounts the user typed ("under $50") are budgets, not product facts
        q_prices = {norm_price(m) for m in re.findall(r"\$\s?(\d[\d,]*\.?\d*)", case["q"])
                    if m.strip(".,")}
        out["prices_grounded"] = ans_prices <= (src_prices | q_prices)
        out["ungrounded_prices"] = sorted(ans_prices - src_prices - q_prices)
    out["decision_ok"] = (res["status"] == "answered") == (case["expect"] == "answer")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retrieval-only", action="store_true")
    ap.add_argument("--tag", default="final")
    ap.add_argument("--prompt", default="v4", choices=["v1", "v2", "v3", "v4"])
    ap.add_argument("--min-score", type=float, default=None,
                    help="override the retrieval gate (0 disables it)")
    args = ap.parse_args()
    import os
    os.environ["PROMPT_VERSION"] = args.prompt
    cases = json.loads((ROOT / "eval" / "test_set.json").read_text(encoding="utf-8"))
    rows = []
    for c in cases:
        t0 = time.time()
        elapsed = 0.0
        if args.retrieval_only:
            hits, filters, top = retrieve(c["q"])
            res = {"status": "retrieval", "answer": "", "sources": hits,
                   "debug": {"top_score": round(hits[0]["score"], 3) if hits else 0}}
        else:
            res = answer(c["q"], min_score=args.min_score)
            elapsed = time.time() - t0
            if res["status"] != "declined" or "LLM" in str(res["debug"].get("decline_reason")):
                time.sleep(4.0)  # stay under the free-tier rate limit
        r = check(c, res)
        rows.append({
            "id": c["id"], "type": c["type"], "q": c["q"], "expect": c["expect"],
            "status": res["status"], "top_score": res["debug"].get("top_score"),
            "best_kept_score": round(res["sources"][0]["score"], 3) if res["sources"] else None,
            "decline_reason": res["debug"].get("decline_reason"),
            "top_products": [h["product"]["title"][:70] for h in res["sources"][:3]],
            "answer": res["answer"],
            "seconds": round(elapsed if not args.retrieval_only else time.time() - t0, 1), **r,
        })
        print(f"{c['id']:3} {c['expect']:7} -> {res['status']:9} "
              f"score={rows[-1]['best_kept_score']} hit={r['retrieval_hit']} "
              f"cite={r['citations_valid']} price={r['prices_grounded']}")

    ans_cases = [r for r in rows if r["expect"] == "answer"]
    dec_cases = [r for r in rows if r["expect"] == "decline"]
    answered = [r for r in rows if r["status"] == "answered"]

    def pct(xs):
        xs = [x for x in xs if x is not None]
        return f"{100 * sum(xs) / len(xs):.0f}% ({sum(xs)}/{len(xs)})" if xs else "n/a"

    summary = {
        "tag": args.tag, "prompt": args.prompt, "min_score": args.min_score,
        f"retrieval_hit@{TOP_K}": pct([r["retrieval_hit"] for r in ans_cases]),
        "answered_when_should": pct([r["status"] == "answered" for r in ans_cases]),
        "declined_when_should": pct([r["status"] == "declined" for r in dec_cases]),
        "overall_decision_accuracy": pct([r["decision_ok"] for r in rows]),
        "citations_valid": pct([r["citations_valid"] for r in answered]),
        "prices_grounded": pct([r["prices_grounded"] for r in answered]),
        "avg_seconds": round(sum(r["seconds"] for r in rows) / len(rows), 2),
    }
    out = ROOT / "eval"
    (out / f"results_{args.tag}.json").write_text(json.dumps({"summary": summary, "rows": rows},
                                                             indent=2, ensure_ascii=False),
                                                  encoding="utf-8")
    lines = [f"# Evaluation ({args.tag})", "", "| Metric | Value |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in summary.items() if k not in ("tag",)]
    lines += ["", "| ID | Type | Expected | Got | Best score | Hit | Cites ok | Prices ok |",
              "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['id']} | {r['type']} | {r['expect']} | {r['status']} | "
                     f"{r['best_kept_score']} | {r['retrieval_hit']} | {r['citations_valid']} | "
                     f"{r['prices_grounded']} |")
    lines += ["", "## Failures", ""]
    for r in rows:
        if not r["decision_ok"] or r["retrieval_hit"] is False or r["prices_grounded"] is False \
                or r["citations_valid"] is False:
            lines.append(f"- **{r['id']}** `{r['q']}` expected {r['expect']}, got {r['status']}"
                         f" ({r['decline_reason'] or 'answered'}); top: {r['top_products'][:2]}"
                         + (f"; ungrounded prices {r.get('ungrounded_prices')}"
                            if r.get("ungrounded_prices") else ""))
    (out / f"report_{args.tag}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

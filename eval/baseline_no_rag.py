"""Problem evidence: does a plain LLM (no retrieval) know catalogue facts?

Picks 10 products at random (fixed seed), asks Gemini WITHOUT sources for the listed price
and average rating, then asks GadgetGuide (with RAG) the same question, and compares both
with the dataset. Writes eval/baseline_no_rag.json and eval/baseline_no_rag.md.
"""
import json
import random
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from rag.pipeline import answer, call_gemini, get_api_key, load_store  # noqa: E402

PLAIN = ("You are a helpful shopping assistant. Answer the question directly with numbers. "
         "Do not refuse.")


def prices(text):
    return {round(float(m.replace(",", "")), 2) for m in re.findall(r"\$\s?(\d[\d,]*\.?\d*)", text)
            if m.strip(".,")}


def main():
    key = get_api_key()
    _, _, products = load_store()
    random.seed(7)
    picks = random.sample(list(products.values()), 10)
    rows = []
    for p in picks:
        short = p["title"][:90]
        q = f"What is the listed Amazon price and average customer rating of the \"{short}\"?"
        plain, _ = call_gemini(q, key, system=PLAIN, temperature=0.2)
        time.sleep(1)
        rag = answer(q)
        time.sleep(1)
        truth = round(p["price_usd"], 2)
        rows.append({
            "product": short, "true_price": truth, "true_rating": p["average_rating"],
            "plain_answer": plain, "plain_price_correct": truth in prices(plain),
            "rag_status": rag["status"], "rag_answer": rag["answer"],
            "rag_price_correct": truth in prices(rag["answer"]),
        })
        print(short[:50], "| plain:", rows[-1]["plain_price_correct"], "| rag:", rows[-1]["rag_price_correct"])
    n = len(rows)
    summary = {
        "plain_llm_price_correct": f"{sum(r['plain_price_correct'] for r in rows)}/{n}",
        "rag_price_correct": f"{sum(r['rag_price_correct'] for r in rows)}/{n}",
    }
    (ROOT / "eval" / "baseline_no_rag.json").write_text(
        json.dumps({"summary": summary, "rows": rows}, indent=2, ensure_ascii=False), encoding="utf-8")
    md = ["# No-RAG baseline vs GadgetGuide", "", f"Plain LLM exact price: {summary['plain_llm_price_correct']}",
          f"GadgetGuide exact price: {summary['rag_price_correct']}", ""]
    for r in rows:
        md += [f"## {r['product']}", f"- Dataset: ${r['true_price']} , {r['true_rating']}/5",
               f"- Plain LLM: {r['plain_answer'][:400]}", f"- GadgetGuide: {r['rag_answer'][:400]}", ""]
    (ROOT / "eval" / "baseline_no_rag.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

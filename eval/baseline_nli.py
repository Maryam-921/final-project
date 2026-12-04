import sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
from nli import NLI

df = pd.read_csv(ROOT / "data" / "pairs.csv")
nli = NLI()

rows = []
for r in df.itertuples():
    t = time.time()
    s = nli.score(r.source, r.candidate)
    s["latency"] = time.time() - t
    rows.append(s)

out = pd.concat([df, pd.DataFrame(rows)], axis=1)
# baseline rule: flag anything NLI does not call "entailment"
out["pred_flag"] = out[["contradiction", "entailment", "neutral"]].idxmax(axis=1) != "entailment"

results_dir = ROOT / "eval" / "results"
results_dir.mkdir(parents=True, exist_ok=True)
out.to_csv(results_dir / "nli_baseline.csv", index=False)

print("Flag rate by error type (faithful rows = false-alarm rate, others = recall):")
print(out.groupby("error_type")["pred_flag"].agg(["mean", "count"]).round(2))
print("mean latency per pair:", round(out["latency"].mean(), 3), "s")


# What the NLI baseline shows:
# Strong on contradictions: it caught 75% of wrong numbers, and "30 days" scored 0.99 contradiction.
# False alarms: 1 in 10 faithful rewrites was flagged, which is acceptable.
# Blind spots: omissions (20%), wrong order (0%) and dropped conditions (50%) are where it fails, because a shortened sentence is still "entailed" by the original. This supports your design of putting rules and an omission check around the NLI model.
# Not yet a number-checker: it still missed 3 of 12 wrong numbers, and "two weeks" scored 0.78 entailment here but was near 50/50 in your earlier test. So NLI alone can't be trusted for numbers.
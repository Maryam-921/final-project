import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
from facts import check

pd.set_option("display.max_colwidth", 70, "display.width", 200)
df = pd.read_csv(ROOT / "data/pairs.csv")

rows = []
for r in df.itertuples():
    iss = check(r.source, r.candidate)
    rows.append({"rules_flag": any(i["level"] == "critical" for i in iss),
                "issue_types": ",".join(sorted({i["type"] for i in iss})),
                "reasons": " | ".join(i["reason"] for i in iss)})
out = pd.concat([df, pd.DataFrame(rows)], axis=1)

nli = pd.read_csv(ROOT / "eval/results/nli_baseline.csv")[["id", "pred_flag"]]
out = out.merge(nli.rename(columns={"pred_flag": "nli_flag"}), on="id")
out["either_flag"] = out.rules_flag | out.nli_flag
out.to_csv(ROOT / "eval/results/rules_baseline.csv", index=False)

summary = out.groupby("error_type")[["rules_flag", "nli_flag", "either_flag"]].mean().round(2)
summary["n"] = out.groupby("error_type").size()
print("Flag rate (error_type 'none' = false-alarm rate, others = recall):")
print(summary)

print("\nRULES MISSED:")
print(out[(out.is_faithful == 0) & ~out.rules_flag][["id", "error_type", "candidate"]])
print("\nRULES FALSE ALARMS:")
print(out[(out.is_faithful == 1) & out.rules_flag][["id", "candidate", "reasons"]])
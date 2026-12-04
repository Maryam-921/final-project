import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
d = pd.read_csv(ROOT / "eval/results/nli_baseline.csv")
pd.set_option("display.max_colwidth", 80, "display.width", 200)

bad = d[d.is_faithful == 0]
print("overall recall:", round(bad.pred_flag.mean(), 2),
     "| severity-3 recall:", round(d[d.severity == 3].pred_flag.mean(), 2))
print("\nMISSED (unfaithful but not flagged):")
print(bad[~bad.pred_flag][["id", "error_type", "candidate", "contradiction", "entailment"]])
print("\nFALSE ALARMS (faithful but flagged):")
good = d[d.is_faithful == 1]
print(good[good.pred_flag][["id", "candidate", "contradiction", "entailment"]])

# ------------ Output ---------------
# overall recall: 0.59 | severity-3 recall: 0.71

# MISSED (unfaithful but not flagged):
#     id         error_type  ... contradiction  entailment
# 4    5  dropped_condition  ...      0.000156    0.997345
# 9   10           omission  ...      0.000394    0.994753
# 12  13        wrong_order  ...      0.001121    0.997197
# 13  14           omission  ...      0.001466    0.994790
# 16  17       wrong_number  ...      0.004739    0.941637
# 17  18       wrong_number  ...      0.000241    0.973877
# 23  24   flipped_negation  ...      0.028354    0.964679
# 24  25        wrong_order  ...      0.011307    0.940251
# 25  26           omission  ...      0.000969    0.985994
# 29  30       wrong_number  ...      0.005351    0.982549
# 30  31           omission  ...      0.001479    0.987017

# [11 rows x 5 columns]

# FALSE ALARMS (faithful but flagged):
#     id  ... entailment
# 27  28  ...   0.264065
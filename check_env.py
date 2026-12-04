import time

t = time.time()
import torch, transformers, numpy, pandas, rapidfuzz, textstat
from sentence_transformers import SentenceTransformer

print("torch", torch.__version__, "| transformers", transformers.__version__, "| numpy", numpy.__version__)
print("imports took", round(time.time() - t, 1), "s")

# textstat needs the NLTK cmudict data
print("Flesch:", textstat.flesch_reading_ease("Pay the money within two weeks."))

# sentence-transformers + pinned transformers compatibility
t = time.time()
m = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
v = m.encode(["pay within 14 days", "pay within two weeks"])
print("MiniLM ok, shape", v.shape, "| load+encode", round(time.time() - t, 1), "s")
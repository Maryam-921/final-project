import time
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL = "cross-encoder/nli-deberta-v3-small"

class NLI:
    def __init__(self):
        t = time.time()
        self.tok = AutoTokenizer.from_pretrained(MODEL)
        self.model = AutoModelForSequenceClassification.from_pretrained(MODEL).eval()
        cfg = self.model.config
        self.labels = [cfg.id2label[i].lower() for i in range(cfg.num_labels)]
        self.load_time = time.time() - t

    @torch.no_grad()
    def score(self, premise, hypothesis):
        """Does the source (premise) support the candidate (hypothesis)?"""
        enc = self.tok(premise, hypothesis, return_tensors="pt", truncation=True)
        probs = torch.softmax(self.model(**enc).logits, dim=-1)[0].tolist()
        return dict(zip(self.labels, probs))


if __name__ == "__main__":
    nli = NLI()
    print("labels:", nli.labels, "| load", round(nli.load_time, 1), "s")
    src = "You must pay within 14 days or a late fee applies."
    for cand in ["Pay within 30 days or a late fee applies.",
                "Pay within two weeks or a late fee applies."]:
        print(cand, nli.score(src, cand))
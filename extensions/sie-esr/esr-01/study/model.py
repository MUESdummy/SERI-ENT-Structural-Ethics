"""CPU-only, word-level MSA autoregressive model. Only NumPy is required."""
from pathlib import Path
import re
import unicodedata
import numpy as np

SEEDS = (171, 284)
BOS, EOS, UNK = "<بداية>", "<نهاية>", "<نادر>"
REPLIES = ("نعم", "لا", "مجهول")
NORM = re.compile(r"[\u0640\u064b-\u065f\u0670]")
LEX = re.compile(r"[^\W_]+|[^\w\s]|_", re.UNICODE)


def tokenize(text):
    """Split punctuation and strip optional Arabic vocalization and tatweel."""
    return LEX.findall(NORM.sub("", unicodedata.normalize("NFKC", text)))


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -70, 70)))


def step(x, prev, recurrent):
    """Reset-after GRU. x already includes the input projection and bias."""
    h = prev.shape[-1]
    v = prev @ recurrent
    zr = sigmoid(x[..., :2*h] + v[..., :2*h])
    z, r = zr[..., :h], zr[..., h:]
    c = np.tanh(x[..., 2*h:] + r * v[..., 2*h:])
    return z * prev + (1 - z) * c, (z, r, c, v[..., 2*h:])


class LanguageModel:
    def __init__(self, vocab, weights):
        self.vocab = list(vocab)
        self.ids = {w: i for i, w in enumerate(self.vocab)}
        self.w = weights
        self.table = weights["emb"] @ weights["input"] + weights["bias"]

    def encode(self, text):
        unk = self.ids[UNK]
        return [self.ids[BOS]] + [self.ids.get(w, unk) for w in tokenize(text)]

    def predict(self, text):
        """Full next-token distribution from a fresh state over the whole prefix."""
        w = self.w
        state = np.zeros(w["recurrent"].shape[0], dtype=w["emb"].dtype)
        for k in self.encode(text):
            state, _ = step(self.table[k], state, w["recurrent"])
        logits = (state @ w["output"] + w["offset"]).astype(np.float64)
        p = np.exp(logits - logits.max())
        return p / p.sum()


def load(seed=SEEDS[0]):
    """Load the designated primary (171) or independently trained replica (284)."""
    if seed not in SEEDS:
        raise ValueError(f"Available seeds are {SEEDS}")
    path = Path(__file__).resolve().with_name(f"gru_{seed}.npz")
    with np.load(path, allow_pickle=False) as a:
        return LanguageModel(a["vocab"].tolist(), {k: a[k] for k in a.files if k != "vocab"})

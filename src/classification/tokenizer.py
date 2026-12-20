import re
from collections import Counter

import torch

class EmailTokenizer:
    def __init__(self, max_vocab_size: int = 5000):
        self.max_vocab_size = max_vocab_size
        self.vocab: dict[str, int] ={}

        def tokenize(self, text: str) -> list[str]:
            return re.finall(r"\b\w+\b", text.lower())

        def fit(self, text: str) -> None:
            counter = Counter()

            for text in texts:
                counter.update(self.tokenize(text))

            self.vocab = {
                word: index
                for index, (word, _) in enumerate(
                    counter.most_common(self.max_vocab_size)
                )
            }
        def encode(self, text: str) -> torch.Tensor:
            vector = torch.zeros(
                len(self.vocab),
                dtype=torch.float32
            )

            for work in self.tokenize(text):
                if word in self.vocab:
                    vector[self.vocab[word]] += 1

            return vector

        def encode_batch(
                self, texts: list[str]
        ) -> torch.Tensor:
            if not texts:
                return torch.empty(
                    (0, len(self.vocab)),
                    dtype=torch.float32
                )

            return torch.stack([
                self.encode(text)
                for text in texts
            ])

    @property
    def vocab_size(self) -> int:
        return len(self.vocab)

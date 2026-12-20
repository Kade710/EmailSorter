import torch 
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from .model import EmailClassifierModel
from .tokenizer import EmailTokenizer

class EmailTrainer:
    def __init__(
        self,
        tokenizer: EmailTokenizer,
        learning_rate: float = 0.001
    ):
        self.tokenizer = tokenizer,

        self.device = torch.device(
            "cuda" if torch.cuda.is_available else "cpu"
        )

        self.model = EmailClassifierModel(
            input_size=tokenizer.vocab_size
        ).to(self.device)

        self.criterion = nn.CrossEntropyLoss()

        self.optimizer = torch.optim.Adam(
            self.model.parameters(),
            lr=learning_rate
        )

    def train(
        self,
        texts: list[str],
        labels: list[int],
        epochs: int = 10,
        batch_size: int = 32
    ) -> list[float]:

        features = self.tokenizer.enocode_batch(texts)

        targets = torch.tensor(
            labels,
            dtype=torch.long
        )

        dataset = TensorDataset(features, targets)

        loader = DataLoader(
            dataset,
            batch_size=batch_size,
            shuffle=True
        )

        history = []

        for epoch in range(epochs):
            self.model.train()
            total_loss = 0.0

            for batch, target in loader:
                batch = batch.to(self.device)
                target = target.to(self.device)

                self.optimizer.zero_grad()

                outputs = self.model(batch)
                loss = self.criterion(outputs, target)

                loss.backward()
                self.optimizer.step()

                total_loss += loss.item() * target.size(0)

            average_loss = total_loss / len(dataset)
            history.append(average_loss)

            print(
                f"Epoch {epoch + 1}/{epochs} "
                f"- Loss: {average_loss:.4f}"
            )

        return history
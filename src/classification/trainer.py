import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from .model import EmailClassifierModel
from .tokenizer import EmailTokenizer

from pathlib import Path
class EmailTrainer:
    def __init__(
        self,
        tokenizer: EmailTokenizer,
        learning_rate: float = 0.001,
        class_weights: torch.Tensor | None = None
    ):
        self.tokenizer = tokenizer

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        self.model = EmailClassifierModel(
            input_size=tokenizer.vocab_size
        ).to(self.device)

        if class_weights is not None:
            class_weights = class_weights.to(self.device)

        self.criterion = nn.CrossEntropyLoss(
            weight=class_weights
        )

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

        features = self.tokenizer.encode_batch(texts)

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
    
    def evaluate(
                self,
                texts: list[str],
                labels: list[int]
        ) -> dict:
    
            if not texts or len(texts) != len(labels):
                raise ValueError("Invalid evaluation dataset")
    
            self.model.eval()
    
            features = self.tokenizer.encode_batch(
                texts
            ).to(self.device)
    
            targets = torch.tensor(
                labels,
                dtype=torch.long,
                device=self.device
            )
    
            with torch.inference_mode():
                outputs = self.model(features)
    
                loss = self.criterion(
                    outputs, targets
                ).item()
    
                predictions = outputs.argmax(dim=1)
    
                accuracy = (
                    predictions == targets
                ).float().mean().item()
    
            return {
                "loss": loss,
                "accuracy": accuracy,
                "correct": int(
                    (predictions == targets).sum().item()
                ),
                "total": len(labels)
            }

    def save(
        self,
        path: str = "models/email_classifer.pt"
    ) -> None:

        destination = Path(path)

        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        checkpoint = {
            "model_state_dict": self.model.state_dict(),
            "vocab": self.tokenizer.vocab,
            "max_vocab_size": self.tokenizer.max_vocab_size,
            "input_size": self.tokenizer.vocab_size,
            "hidden_size": 128,
            "num_classes": 2
        }

        torch.save(checkpoint, destination)

        print(f"Model saved to: {destination}")

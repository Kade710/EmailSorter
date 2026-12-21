import torch

from .model import EmailClassifierModel
from .tokenizer import EmailTokenizer

class EmailClassifier:
    def __init__(
        self,
        model_path: str = "models/email_classifer.pt"      
    ):
        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        checkpoint = torch.load(
            model_path,
            map_location="cpu",
            weights_only=True
        )

        self.tokenizer = EmailTokenizer(
            max_vocab_size=checkpoint["max_vocab_size"]
        )

        self.tokenizer.vocab = checkpoint["vocab"]

        self.model = EmailClassifierModel(
            input_size=checkpoint["input_size"],
            hidden_size=checkpoint["hidden_size"],
            num_classes=checkpoint["num_classes"]
        ).to(self.device)

        self.model.load_state_dict(
            checkpoint["model_state_dict"]
        )

        self.model.eval()

    def classify(self, text: str) -> dict:
        features = self.tokenizer.encode(
            text
        ).unsqueeze(0).to(self.device)

        with torch.inference_mode():
            outputs = self.model(features)

            probabilites = torch.softmax(
                outputs, dim=1
            )

            prediction = probabilities.argmax(
                dim=1
            ).item()

        return {
            "label": "spam" if prediction == 1 else "ham",
            "class_id": prediction,
            "confidence": probabilities[0, prediction].item(),
            "spam_probability": probabilities[0, 1].item(),
            "ham_probability": probabilities[0, 0].item()
        }

    def classify_batch(
        self, texts: list[str]
    ) -> list[dict]:
        return [
            self.classify(text)
            for text in texts
        ]
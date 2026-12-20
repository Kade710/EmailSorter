import torch
from torch import nn

class EmailClassifierModel(nn.Module):
    def __init__(
        self,
        input_size: int,
        hidden_size: int = 128,
        num_classes: int = 2      
    ):
        super().__init__()

        self.network = nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_size, num_classes)
        )
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.network
    
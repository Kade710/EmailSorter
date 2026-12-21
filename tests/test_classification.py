import pytest
import torch

from src.classification.tokenizer import EmailTokenizer
from src.classification.model import EmailClassifierModel
from src.classification.trainer import EmailTrainer
from src.classification.classifier import EmailClassifier


@pytest.fixture
def tokenizer():
    tokenizer = EmailTokenizer(max_vocab_size=100)

    tokenizer.fit([
        "team meeting monday",
        "free cash reward",
        "team project update"
    ])

    return tokenizer


def test_tokenization(tokenizer):
    assert tokenizer.tokenize("Hello, WORLD!") == [
        "hello", "world"
    ]


def test_vocabulary_size(tokenizer):
    assert tokenizer.vocab_size == 8


def test_vocabulary_limit():
    tokenizer = EmailTokenizer(max_vocab_size=2)

    tokenizer.fit([
        "hello hello world test"
    ])

    assert tokenizer.vocab_size == 2
    assert "hello" in tokenizer.vocab


def test_tensor_encoding(tokenizer):
    vector = tokenizer.encode("team meeting")

    assert isinstance(vector, torch.Tensor)
    assert vector.dtype == torch.float32
    assert vector.shape == (tokenizer.vocab_size,)
    assert vector.sum().item() == 2


def test_repeated_words(tokenizer):
    vector = tokenizer.encode("team team team")

    index = tokenizer.vocab["team"]

    assert vector[index].item() == 3


def test_unknown_words(tokenizer):
    vector = tokenizer.encode("unknown vocabulary")

    assert vector.sum().item() == 0


def test_empty_text(tokenizer):
    vector = tokenizer.encode("")

    assert vector.sum().item() == 0


def test_batch_encoding(tokenizer):
    batch = tokenizer.encode_batch([
        "team meeting",
        "free cash",
        "project update"
    ])

    assert batch.shape == (
        3,
        tokenizer.vocab_size
    )


def test_empty_batch(tokenizer):
    batch = tokenizer.encode_batch([])

    assert batch.shape == (
        0,
        tokenizer.vocab_size
    )


def test_model_output_shape(tokenizer):
    model = EmailClassifierModel(
        input_size=tokenizer.vocab_size
    )

    features = tokenizer.encode_batch([
        "team meeting",
        "free cash"
    ])

    outputs = model(features)

    assert outputs.shape == (2, 2)


def test_model_probabilities(tokenizer):
    model = EmailClassifierModel(
        input_size=tokenizer.vocab_size
    )

    model.eval()

    features = tokenizer.encode_batch([
        "team meeting",
        "free cash"
    ])

    with torch.inference_mode():
        outputs = model(features)
        probabilities = torch.softmax(outputs, dim=1)

    assert torch.all(probabilities >= 0)
    assert torch.all(probabilities <= 1)

    assert torch.allclose(
        probabilities.sum(dim=1),
        torch.ones(2)
    )


def test_cuda_model(tokenizer):
    if not torch.cuda.is_available():
        pytest.skip("CUDA is not available")

    model = EmailClassifierModel(
        input_size=tokenizer.vocab_size
    ).to("cuda")

    features = tokenizer.encode_batch([
        "team meeting",
        "free cash"
    ]).to("cuda")

    with torch.inference_mode():
        outputs = model(features)

    assert outputs.is_cuda
    assert outputs.shape == (2, 2)


@pytest.fixture
def trained_checkpoint(tmp_path, monkeypatch):
    monkeypatch.setattr(
        torch.cuda,
        "is_available",
        lambda: False
    )

    torch.manual_seed(42)

    texts = [
        "team meeting monday",
        "project status update",
        "free cash reward",
        "claim free money"
    ]

    labels = [0, 0, 1, 1]

    tokenizer = EmailTokenizer(max_vocab_size=100)
    tokenizer.fit(texts)

    trainer = EmailTrainer(tokenizer)

    history = trainer.train(
        texts,
        labels,
        epochs=3,
        batch_size=2
    )

    checkpoint = tmp_path / "classifier.pt"

    trainer.save(str(checkpoint))

    return checkpoint, history


def test_training_history(trained_checkpoint):
    checkpoint, history = trained_checkpoint

    assert len(history) == 3

    assert torch.isfinite(
        torch.tensor(history)
    ).all().item()

    assert all(loss >= 0 for loss in history)


def test_checkpoint_storage(trained_checkpoint):
    checkpoint, _ = trained_checkpoint

    assert checkpoint.exists()
    assert checkpoint.stat().st_size > 0

    data = torch.load(
        checkpoint,
        map_location="cpu",
        weights_only=True
    )

    assert "model_state_dict" in data
    assert "vocab" in data
    assert "input_size" in data


def test_classifier_inference(trained_checkpoint):
    checkpoint, _ = trained_checkpoint

    classifier = EmailClassifier(str(checkpoint))

    result = classifier.classify("team meeting")

    assert result["label"] in ("ham", "spam")
    assert result["class_id"] in (0, 1)
    assert 0 <= result["confidence"] <= 1
    assert 0 <= result["spam_probability"] <= 1
    assert 0 <= result["ham_probability"] <= 1

    assert (
        result["spam_probability"]
        + result["ham_probability"]
    ) == pytest.approx(1.0)


def test_classifier_batch(trained_checkpoint):
    checkpoint, _ = trained_checkpoint

    classifier = EmailClassifier(str(checkpoint))

    results = classifier.classify_batch([
        "team meeting",
        "free cash"
    ])

    assert len(results) == 2
    assert classifier.classify_batch([]) == []

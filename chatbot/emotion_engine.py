
import re
import html
import json
import unicodedata

import torch

from pathlib import Path

from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)


def preprocess_text(text):

    text = html.unescape(str(text))

    text = unicodedata.normalize("NFC", text)

    text = re.sub(
        r"https?://\S+|www\.\S+",
        " URL ",
        text
    )

    text = re.sub(
        r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
        " EMAIL ",
        text
    )

    text = re.sub(
        r"(?<!\w)@\w+",
        " USER ",
        text
    )

    text = re.sub(
        r"[\x00-\x08\x0b\x0c\x0e-\x1f]",
        "",
        text
    )

    return re.sub(
        r"\s+", " ", text
    ).strip()


class EmotionEngine:

    def __init__(self, project_path, device=None):

        self.project = Path(project_path)

        self.device = torch.device(
            device or (
                "cuda"
                if torch.cuda.is_available()
                else "cpu"
            )
        )

        model_dir = (
            self.project
            / "models/berturk/best_model"
        )

        self.tokenizer = (
            AutoTokenizer.from_pretrained(
                model_dir,
                local_files_only=True
            )
        )

        self.model = (
            AutoModelForSequenceClassification
            .from_pretrained(
                model_dir,
                local_files_only=True
            )
            .to(self.device)
            .eval()
        )

        calibration_path = (
            self.project
            / "models/berturk/calibration_config.json"
        )

        with open(
            calibration_path,
            encoding="utf-8"
        ) as f:

            self.temperature = float(
                json.load(f)["temperature"]
            )

        assert self.temperature > 0

        self.labels = [
            self.model.config.id2label[i]
            for i in range(8)
        ]

        self.max_length = 64

    @torch.inference_mode()
    def predict(self, text):

        text = preprocess_text(text)

        if not text:

            return {
                "emotion": "Belirsiz",
                "confidence": 0.0,
                "margin": 0.0,
                "probabilities": {},
                "uncertain": True,
                "truncated": False
            }

        original_ids = self.tokenizer(
            text,
            truncation=False,
            verbose=False
        )["input_ids"]

        truncated = (
            len(original_ids) > self.max_length
        )

        inputs = self.tokenizer(

            text,
            truncation=True,
            max_length=self.max_length,
            return_tensors="pt"

        )

        inputs = {
            k: v.to(self.device)
            for k, v in inputs.items()
        }

        logits = self.model(**inputs).logits.float()

        probabilities = torch.softmax(
            logits / self.temperature,
            dim=1
        )[0]

        values, indices = torch.topk(
            probabilities, k=2
        )

        confidence = float(values[0].item())

        margin = float(
            (values[0] - values[1]).item()
        )

        predicted_id = int(indices[0].item())

        uncertain = (
            confidence < 0.65
            or margin < 0.15
            or truncated
        )

        return {
            "emotion": self.labels[predicted_id],
            "confidence": confidence,
            "margin": margin,
            "probabilities": {
                label: float(probabilities[i].item())
                for i, label in enumerate(self.labels)
            },
            "uncertain": uncertain,
            "truncated": truncated
        }

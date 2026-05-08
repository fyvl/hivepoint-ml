"""Подход C: zero-shot classification через NLI-модель.

Используем `MoritzLaurer/mDeBERTa-v3-base-mnli-xnli` — multilingual NLI-модель,
обученная на mnli/xnli. Hugging Face pipeline `zero-shot-classification`
формулирует задачу так:
    premise = текст API
    hypothesis = "Этот текст про <категорию>."
и берёт вероятность entailment'а как «уверенность» классификатора.

Плюсы: работает без обучения и без ручных правил, легко расширяется
на новые категории.
Минусы: тяжёлая модель (~700 MB), медленный инференс на CPU
(~1–2 сек на API при 10 категориях, ~5–10 сек при 40 тегах).
В проде для тегов лучше использовать embeddings (см. embeddings_clf.py).
"""

import os
from typing import List, Optional, Tuple

import torch
from transformers import pipeline

from categories import CATEGORIES, TAGS


_MODEL_NAME = "MoritzLaurer/mDeBERTa-v3-base-mnli-xnli"
_DEVICE_ENV = "ML_DEVICE"


def resolve_pipeline_device(device: Optional[int] = None) -> int:
    """Return HF pipeline device: 0 for first CUDA GPU, -1 for CPU."""
    if device is not None:
        return device

    requested = os.getenv(_DEVICE_ENV)
    if requested:
        normalized = requested.strip().lower()
        if normalized == "cpu" or normalized == "-1":
            return -1
        if normalized.startswith("cuda"):
            if not torch.cuda.is_available():
                raise RuntimeError(
                    f"{_DEVICE_ENV}={requested!r}, but torch.cuda.is_available() is False"
                )
            if ":" in normalized:
                return int(normalized.split(":", 1)[1])
            return 0
        return int(normalized)

    return 0 if torch.cuda.is_available() else -1


class ZeroShotClassifier:
    def __init__(self, model_name: str = _MODEL_NAME, device: Optional[int] = None):
        self.device = resolve_pipeline_device(device)
        self.pipe = pipeline(
            task="zero-shot-classification",
            model=model_name,
            tokenizer=model_name,
            device=self.device,
        )
        # Подаём NLI-модели человекочитаемые лейблы (русские) — у них больше
        # семантики, чем у внутренних ключей вида "auth_identity".
        self._cat_keys = list(CATEGORIES.keys())
        self._cat_labels = [CATEGORIES[c]["label_ru"] for c in self._cat_keys]
        self._cat_label_to_key = dict(zip(self._cat_labels, self._cat_keys))

    def predict(self, text: str, top_k_tags: int = 3) -> Tuple[str, List[str]]:
        """Возвращает (best_category, top_k_tags)."""
        # Single-label: один правильный ответ из 10 кандидатов.
        cat_out = self.pipe(text, candidate_labels=self._cat_labels, multi_label=False)
        best_cat = self._cat_label_to_key[cat_out["labels"][0]]

        # Multi-label: для тегов считаем вероятности независимо.
        tag_out = self.pipe(text, candidate_labels=list(TAGS), multi_label=True)
        ranked = sorted(
            zip(tag_out["labels"], tag_out["scores"]),
            key=lambda x: x[1], reverse=True,
        )
        top_tags = [t for t, _ in ranked[:top_k_tags]]
        return best_cat, top_tags


__all__ = ["ZeroShotClassifier"]

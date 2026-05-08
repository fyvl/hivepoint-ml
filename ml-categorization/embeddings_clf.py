"""Подход B: classification by sentence-embedding similarity.

Идея: один раз закодировать описания категорий и тегов (как «эталонные» точки
в семантическом пространстве), потом для нового API считать косинусное сходство
с этими точками и выбирать ближайшие.

Модель — `paraphrase-multilingual-MiniLM-L12-v2`. Это маленькая (~480 MB),
быстрая, многоязычная sentence-encoder модель — подходит для CPU и MVP.
Для лучшего качества можно подменить на `intfloat/multilingual-e5-base`
или `paraphrase-multilingual-mpnet-base-v2`.

Плюсы: семантика, нет ручных правил, быстрый инференс (~1ms / API).
Минусы: качество тегов сильно зависит от того, как мы расширим коротые токены
тегов в осмысленные фразы (см. _tag_to_sentence ниже).
"""

import os
from typing import List, Optional, Tuple

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import torch

from categories import CATEGORIES, TAGS


_MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"
_DEVICE_ENV = "ML_DEVICE"


def resolve_torch_device(device: Optional[str] = None) -> str:
    """Auto-select CUDA when PyTorch can see a GPU; override with ML_DEVICE."""
    if device:
        return device
    requested = os.getenv(_DEVICE_ENV)
    if requested:
        return requested
    return "cuda" if torch.cuda.is_available() else "cpu"


class EmbeddingClassifier:
    def __init__(self, model_name: str = _MODEL_NAME, device: Optional[str] = None):
        self.device = resolve_torch_device(device)
        self.model = SentenceTransformer(model_name, device=self.device)

        # Один раз кодируем описания всех категорий.
        self._cat_keys = list(CATEGORIES.keys())
        cat_texts = [
            f"{c['label_ru']}. {c['label_en']}. {c['description']}"
            for c in CATEGORIES.values()
        ]
        self._cat_embs = self.model.encode(cat_texts, normalize_embeddings=True)

        # Теги — это короткие токены ("ocr", "kyc"), их голый embedding слабый.
        # Расширяем каждый в короткое осмысленное предложение.
        self._tag_keys = list(TAGS)
        tag_texts = [_tag_to_sentence(t) for t in self._tag_keys]
        self._tag_embs = self.model.encode(tag_texts, normalize_embeddings=True)

    def predict(self, text: str, top_k_tags: int = 3) -> Tuple[str, List[str]]:
        """Возвращает (best_category, top_k_tags)."""
        result = self.predict_with_scores(text, top_k_tags=top_k_tags)
        return result["category"], [item["tag"] for item in result["tags"]]

    def predict_with_scores(self, text: str, top_k_tags: int = 3) -> dict:
        """Возвращает категорию и теги вместе с cosine similarity scores."""
        emb = self.model.encode([text], normalize_embeddings=True)
        cat_sim = cosine_similarity(emb, self._cat_embs)[0]
        best_cat_idx = int(np.argmax(cat_sim))
        best_cat = self._cat_keys[best_cat_idx]

        tag_sim = cosine_similarity(emb, self._tag_embs)[0]
        top_idx = np.argsort(tag_sim)[::-1][:top_k_tags]
        top_tags = [
            {
                "tag": self._tag_keys[int(i)],
                "score": float(tag_sim[int(i)]),
            }
            for i in top_idx
        ]
        return {
            "category": best_cat,
            "category_score": float(cat_sim[best_cat_idx]),
            "tags": top_tags,
        }


def _tag_to_sentence(tag: str) -> str:
    """Расширение тега в короткое описание для качественного эмбеддинга."""
    expansions = {
        "email": "отправка и проверка email-сообщений",
        "sms": "отправка и приём SMS-сообщений",
        "push": "push-уведомления для мобильных и веб приложений",
        "voice": "голосовые звонки и IVR",
        "chatbot": "чат-бот и диалоговый интерфейс",
        "card": "оплата банковской картой",
        "subscription": "рекуррентные подписки и периодические списания",
        "invoice": "выставление электронных счетов и инвойсов",
        "refund": "возвраты платежей и отмена транзакций",
        "crypto": "криптовалюты и блокчейн платежи",
        "oauth": "OAuth 2.0 авторизация сторонних приложений",
        "sso": "Single Sign-On и social login",
        "kyc": "верификация личности и проверка документов KYC",
        "2fa": "двухфакторная аутентификация",
        "biometrics": "биометрическая идентификация по лицу и отпечатку",
        "email-validation": "валидация email-адресов и проверка домена",
        "phone-validation": "валидация номеров телефонов",
        "fraud": "выявление мошенничества и анти-фрод скоринг",
        "llm": "большие языковые модели LLM и генеративный AI",
        "embeddings": "векторные эмбеддинги текста для поиска",
        "ocr": "оптическое распознавание текста OCR",
        "speech-to-text": "распознавание речи в текст",
        "translation": "машинный перевод текста между языками",
        "computer-vision": "компьютерное зрение и распознавание изображений",
        "geocoding": "геокодинг адресов в координаты",
        "routing": "построение маршрутов и навигация",
        "weather": "прогноз погоды и метеоданные",
        "exchange-rate": "курсы валют и финансовые котировки",
        "banking": "банковские данные и open banking",
        "stocks": "котировки акций и биржевые данные",
        "shipping": "логистика, доставка и трекинг посылок",
        "products": "каталоги товаров и e-commerce",
        "transcription": "транскрибация аудио и видео",
        "image-processing": "обработка изображений и фото",
        "logging": "сбор и хранение логов приложений",
        "metrics": "сбор метрик и observability",
        "ab-testing": "A/B тесты и эксперименты",
        "webhook": "webhook callbacks и обратные вызовы",
        "real-time": "обработка событий в реальном времени",
        "batch": "пакетная обработка batch",
    }
    return expansions.get(tag, tag)


__all__ = ["EmbeddingClassifier"]

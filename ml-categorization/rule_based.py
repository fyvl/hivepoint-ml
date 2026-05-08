"""Подход A: rule-based baseline.

Простые правила по ключевым словам. Считаем, сколько ключевых слов категории
встретилось в тексте, и берём максимум. Аналогично — для тегов.

Плюсы: интерпретируемость, нулевая стоимость инференса, не нужен GPU.
Минусы: хрупкость к синонимам и новой лексике, ручное сопровождение словарей.
"""

from typing import List, Tuple

from categories import CATEGORIES, TAGS


# Ключевые слова per-категория. Lower-case, RU + EN.
# Для русского используем основу слова (стемминг «вручную»), чтобы ловить разные
# падежи: "платеж", "платежей", "платежами" -> "платеж".
CATEGORY_KEYWORDS = {
    "payments": [
        "платеж", "оплат", "биллинг", "подписк", "инвойс", "счет",
        "возврат", "карт", "stripe", "checkout",
        "payment", "billing", "subscription", "invoice", "refund",
    ],
    "communications": [
        "sms", "смс", "рассылк", "push", "пуш", "звонок", "voice",
        "уведомлен", "messenger", "мессендж", "chat", "чат",
    ],
    "auth_identity": [
        "oauth", "sso", "2fa", "двухфактор", "аутентификац",
        "kyc", "верификац", "биометр", "biometric", "паспорт",
    ],
    "data_validation": [
        "валидац", "validation", "проверк email", "проверк телефон",
        "verify email", "fraud", "фрод", "мошенн", "обогащен",
        "enrichment", "disposable", "скоринг",
    ],
    "ai_ml": [
        "llm", "gpt", "нейросет", "искусств интеллект", "ai api",
        "embeddings", "эмбеддинг", "computer vision", "распознавание объект",
        "генерац текст", "суммаризац",
    ],
    "geo_maps": [
        "геокодинг", "geocoding", "маршрут", "routing", "карт", "maps",
        "координат", "погода", "weather",
    ],
    "finance_data": [
        "курс валют", "exchange rate", "криптовалют", "crypto", "котировк",
        "stock", "акци", "банк", "bank", "open banking",
    ],
    "ecommerce_logistics": [
        "доставк", "shipping", "посылк", "parcel", "трекинг", "tracking",
        "товар", "product", "маркетплейс", "marketplace", "склад",
    ],
    "media_content": [
        "ocr", "распознавание речи", "speech-to-text", "speech to text",
        "транскриб", "transcription", "перевод", "translat",
        "изображен", "видео", "ресайз", "сжатие",
    ],
    "analytics_monitoring": [
        "метрик", "metrics", "лог", " log", "монитор", "monitor",
        "a/b", "ab-test", "ab test", "аналитик", "analytics",
        "observability", "дашборд",
    ],
}


# Ключевые слова per-тег.
TAG_KEYWORDS = {
    "email": ["email", "почт"],
    "sms": ["sms", "смс"],
    "push": ["push", "пуш-увед", "пуш увед"],
    "voice": ["voice", "звонок", "голосов"],
    "chatbot": ["chatbot", "чат-бот", "chat bot"],
    "card": ["карт", "card", "3ds"],
    "subscription": ["подписк", "subscription", "рекуррент"],
    "invoice": ["инвойс", "счет", "invoice"],
    "refund": ["возврат", "refund"],
    "crypto": ["крипт", "crypto", "bitcoin"],
    "oauth": ["oauth"],
    "sso": ["sso", "single sign", "social login"],
    "kyc": ["kyc", "паспорт", "верификац личност"],
    "2fa": ["2fa", "двухфактор", "totp"],
    "biometrics": ["биометр", "biometric"],
    "email-validation": [
        "проверк email", "email-валид", "email validation",
        "verify email", "проверки email", "проверки e-mail",
    ],
    "phone-validation": ["проверк телефон", "phone validation", "verify phone"],
    "fraud": ["fraud", "фрод", "мошенн", "санкцион", "скоринг", "чёрны спис", "черны спис"],
    "llm": ["llm", "gpt", "language model"],
    "embeddings": ["эмбеддинг", "embedding"],
    "ocr": ["ocr", "распознавание текст"],
    "speech-to-text": ["speech-to-text", "speech to text", "распознавание речи"],
    "translation": ["перевод", "translat"],
    "computer-vision": ["computer vision", "распознавание объект", "детекц"],
    "geocoding": ["геокодинг", "geocoding"],
    "routing": ["маршрут", "routing"],
    "weather": ["погод", "weather"],
    "exchange-rate": ["курс валют", "exchange rate", "котировк валют"],
    "banking": ["банк", " bank", "open banking"],
    "stocks": ["акци", "stock"],
    "shipping": ["доставк", "shipping", "посылк", "трекинг", "parcel"],
    "products": ["каталог товар", "product feed", "товар"],
    "transcription": ["транскриб", "transcription"],
    "image-processing": ["изображен", "ресайз", "сжатие изоб", "watermark"],
    "logging": ["лог", " log"],
    "metrics": ["метрик", "metrics"],
    "ab-testing": ["a/b", "ab-test", "ab test"],
    "webhook": ["webhook", "вебхук"],
    "real-time": ["real-time", "real time", "реальн врем"],
    "batch": ["batch", "пакетн"],
}


def predict_rule_based(text: str, top_k_tags: int = 3) -> Tuple[str, List[str]]:
    """Возвращает (best_category, top_k_tags) по подсчёту вхождений ключевых слов."""
    t = text.lower()

    # Категория = категория с максимальным числом совпадений ключевых слов.
    cat_scores = {
        cat: sum(1 for kw in kws if kw in t)
        for cat, kws in CATEGORY_KEYWORDS.items()
    }
    best_cat = max(cat_scores, key=cat_scores.get)
    if cat_scores[best_cat] == 0:
        # Никаких ключевых слов не нашлось — слабый дефолт.
        # В реальном UI на этом месте просим селлера выбрать категорию руками.
        best_cat = "ai_ml"

    # Теги — top-k по числу совпадений; теги с 0 совпадений отбрасываем.
    tag_scores = {
        tag: sum(1 for kw in kws if kw in t)
        for tag, kws in TAG_KEYWORDS.items()
    }
    sorted_tags = sorted(tag_scores.items(), key=lambda x: x[1], reverse=True)
    top_tags = [tag for tag, score in sorted_tags if score > 0][:top_k_tags]
    return best_cat, top_tags


__all__ = ["predict_rule_based", "CATEGORY_KEYWORDS", "TAG_KEYWORDS"]

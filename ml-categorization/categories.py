"""Taxonomy: categories + tags for the API marketplace.

10 категорий покрывают типовые семейства API на маркетплейсе.
Описание категории намеренно длинное и двуязычное — оно используется
как «эталонный» текст для embedding- и zero-shot- подходов.
"""

CATEGORIES = {
    "payments": {
        "label_ru": "Платежи и биллинг",
        "label_en": "Payments & Billing",
        "description": (
            "API для приёма платежей, подписок, выставления счетов, "
            "обработки банковских карт, рекуррентных списаний и возвратов. "
            "Payment processing, billing, subscriptions, invoicing, refunds."
        ),
    },
    "communications": {
        "label_ru": "Коммуникации",
        "label_en": "Communications",
        "description": (
            "API для отправки SMS, email, push-уведомлений, голосовых звонков "
            "и сообщений в мессенджерах. SMS, email, push, voice, chat APIs."
        ),
    },
    "auth_identity": {
        "label_ru": "Аутентификация и идентификация",
        "label_en": "Authentication & Identity",
        "description": (
            "API для входа пользователей, OAuth/SSO, двухфакторной "
            "аутентификации, биометрии, KYC и проверки документов. "
            "Authentication, OAuth, SSO, 2FA, biometrics, KYC."
        ),
    },
    "data_validation": {
        "label_ru": "Валидация и обогащение данных",
        "label_en": "Data Validation & Enrichment",
        "description": (
            "API для проверки email, номеров телефонов, адресов, реквизитов, "
            "выявления фрода и обогащения профилей. "
            "Email/phone/address validation, fraud detection, data enrichment."
        ),
    },
    "ai_ml": {
        "label_ru": "AI и машинное обучение",
        "label_en": "AI & Machine Learning",
        "description": (
            "API на базе LLM, эмбеддинги, генерация и классификация текста, "
            "распознавание изображений, NLP, рекомендательные системы. "
            "LLMs, embeddings, NLP, computer vision, recommendations."
        ),
    },
    "geo_maps": {
        "label_ru": "Геолокация и карты",
        "label_en": "Geolocation & Maps",
        "description": (
            "API для карт, геокодинга, маршрутизации, расчёта расстояний "
            "и прогноза погоды. Maps, geocoding, routing, weather."
        ),
    },
    "finance_data": {
        "label_ru": "Финансовые данные",
        "label_en": "Finance Data",
        "description": (
            "API для курсов валют, котировок акций, криптовалют, "
            "банковских данных и open banking. "
            "Exchange rates, stocks, crypto, banking, open banking."
        ),
    },
    "ecommerce_logistics": {
        "label_ru": "E-commerce и логистика",
        "label_en": "E-commerce & Logistics",
        "description": (
            "API для каталогов товаров, доставки, расчёта стоимости перевозки, "
            "трекинга посылок, маркетплейсов и складов. "
            "Products, shipping, parcel tracking, marketplaces, warehouses."
        ),
    },
    "media_content": {
        "label_ru": "Медиа и контент",
        "label_en": "Media & Content",
        "description": (
            "API для обработки изображений и видео, OCR, распознавания "
            "и синтеза речи, машинного перевода и транскрибации. "
            "Image/video processing, OCR, speech-to-text, TTS, translation."
        ),
    },
    "analytics_monitoring": {
        "label_ru": "Аналитика и мониторинг",
        "label_en": "Analytics & Monitoring",
        "description": (
            "API для сбора метрик, логов, мониторинга приложений, A/B-тестов "
            "и продуктовой аналитики. "
            "Metrics, logs, monitoring, A/B testing, product analytics."
        ),
    },
}


# Плоский список тегов. Один API получает несколько тегов из этого списка.
TAGS = [
    # Каналы коммуникаций
    "email", "sms", "push", "voice", "chatbot",
    # Платежи
    "card", "subscription", "invoice", "refund", "crypto",
    # Auth
    "oauth", "sso", "kyc", "2fa", "biometrics",
    # Валидация
    "email-validation", "phone-validation", "fraud",
    # AI
    "llm", "embeddings", "ocr", "speech-to-text", "translation", "computer-vision",
    # Geo
    "geocoding", "routing", "weather",
    # Finance
    "exchange-rate", "banking", "stocks",
    # E-commerce
    "shipping", "products",
    # Media
    "transcription", "image-processing",
    # Analytics
    "logging", "metrics", "ab-testing",
    # Cross-cutting
    "webhook", "real-time", "batch",
]

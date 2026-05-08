# API Auto-Categorization (HivePoint MVP)

Прототип модуля автоматической категоризации и тегирования API-карточек
для маркетплейса HivePoint. Модуль получает `name + description` и предлагает:

- одну основную категорию (`single-label`);
- несколько тегов (`multi-label`);
- метрики и исследовательские отчеты для сравнения методов.

## Структура

- `categories.py` — таксономия: 10 категорий и 40 тегов.
- `dataset.py` — 100 синтетических, но реалистичных API-карточек.
- `rule_based.py` — baseline по ключевым словам.
- `embeddings_clf.py` — классификация через `sentence-transformers` и cosine similarity.
- `zero_shot.py` — zero-shot classifier через Hugging Face pipeline.
- `metrics.py` — accuracy, macro precision/recall/F1, precision@3, recall@3, confusion matrix, tag set metrics.
- `compare.py` — основной runner экспериментов, ablation, threshold и reject-option.

## Таксономия

Категории:

| key | смысл |
|---|---|
| `payments` | платежи, биллинг, подписки, инвойсы, возвраты |
| `communications` | SMS, email, push, voice, chat/messaging |
| `auth_identity` | OAuth, SSO, 2FA, KYC, биометрия |
| `data_validation` | проверка email/телефонов/адресов, fraud, enrichment |
| `ai_ml` | LLM, embeddings, NLP, computer vision, ML-инструменты |
| `geo_maps` | геокодинг, маршруты, карты, погода |
| `finance_data` | exchange rates, stocks, crypto, banking |
| `ecommerce_logistics` | товары, заказы, доставка, склады |
| `media_content` | OCR, speech-to-text, translation, image/video processing |
| `analytics_monitoring` | logs, metrics, monitoring, A/B tests, observability |

Теги: `email`, `sms`, `push`, `voice`, `chatbot`, `card`, `subscription`,
`invoice`, `refund`, `crypto`, `oauth`, `sso`, `kyc`, `2fa`, `biometrics`,
`email-validation`, `phone-validation`, `fraud`, `llm`, `embeddings`, `ocr`,
`speech-to-text`, `translation`, `computer-vision`, `geocoding`, `routing`,
`weather`, `exchange-rate`, `banking`, `stocks`, `shipping`, `products`,
`transcription`, `image-processing`, `logging`, `metrics`, `ab-testing`,
`webhook`, `real-time`, `batch`.

## Датасет

`dataset.py` содержит 100 карточек: по 10 примеров на каждую категорию.
Разделение детерминированное и сбалансированное:

- `dev`: 60 карточек, по 6 на категорию;
- `test`: 40 карточек, по 4 на категорию.

`dev` нужен для настройки словарей rule-based baseline и формулировок
таксономии. `test` используется для финальных метрик, чтобы не повторять
ошибку leakage из первого прототипа на 20 карточках.

## Запуск

```powershell
cd d:\diplom\ml-categorization
.\run_gpu.ps1
```

Или напрямую:

```powershell
$env:HF_HOME="D:\diplom\hf-cache"
$env:ML_DEVICE="cuda:0"  # или "cpu"
.\.venv\Scripts\python.exe compare.py --split test --report reports/latest_results_full.md
```

Быстрый прогон без zero-shot:

```powershell
.\.venv\Scripts\python.exe compare.py --split test --skip-zero-shot --report reports/latest_results.md
```

## Метрики последнего полного прогона

Прогон: `compare.py --split test --report reports/latest_results_full.md`,
`n=40`, GPU `RTX 4070 SUPER`.

| method | accuracy | macro F1 | precision@3 | recall@3 | latency |
|---|---:|---:|---:|---:|---:|
| rule-based | 0.675 | 0.663 | 0.642 | 0.512 | ~0 ms/API |
| embeddings MiniLM | 0.850 | 0.840 | 0.400 | 0.588 | ~7 ms/API |
| zero-shot mDeBERTa NLI | 0.550 | 0.500 | 0.450 | 0.658 | ~790 ms/API |

Главный вывод: для MVP лучшим основным методом остается embeddings-подход.
Он заметно точнее rule-based и сильно быстрее zero-shot.

## Ablation для embeddings

| input | accuracy | macro F1 | precision@3 | recall@3 |
|---|---:|---:|---:|---:|
| title only | 0.625 | 0.616 | 0.275 | 0.417 |
| description only | 0.775 | 0.740 | 0.408 | 0.596 |
| title + description | 0.850 | 0.840 | 0.400 | 0.588 |

Название помогает категории, но не всегда улучшает теги: для тегов описание
дает больше предметных сигналов. Поэтому в MVP стоит передавать оба поля,
но отдельно отслеживать качество tag-suggestion.

## Threshold для тегов

`top-3` удобно для UI, но не всегда естественно для multi-label задачи.
Эксперимент по similarity threshold:

| threshold | avg tags | precision | recall | F1 |
|---:|---:|---:|---:|---:|
| 0.30 | 4.55 | 0.311 | 0.650 | 0.410 |
| 0.35 | 3.67 | 0.354 | 0.629 | 0.436 |
| 0.40 | 2.80 | 0.395 | 0.558 | 0.439 |
| 0.45 | 1.60 | 0.516 | 0.446 | 0.443 |
| 0.50 | 0.95 | 0.537 | 0.338 | 0.398 |

Для MVP разумный режим: показывать top-3, но помечать теги с низким score
как менее уверенные. Для исследовательской версии стоит сравнивать top-k
и threshold-based выдачу.

## Reject-option по уверенности категории

Если не подставлять категорию при низком `categoryScore`, точность на
принятых случаях растет:

| min score | coverage | accepted accuracy |
|---:|---:|---:|
| 0.35 | 0.950 | 0.842 |
| 0.45 | 0.650 | 0.885 |
| 0.55 | 0.325 | 0.923 |

Практический вариант для Seller Studio: если score ниже порога, показывать
вариант как подсказку с предупреждением или просить пользователя выбрать
категорию вручную.

## Типичные ошибки

Embeddings ошибаются на соседних или пересекающихся областях:

- `ai_ml` vs `media_content`: image captioning, speech intent, OCR.
- `auth_identity` vs `data_validation`: документы, KYC, fraud signals.
- `ecommerce_logistics` vs `analytics_monitoring`: price monitoring и alerts.

Zero-shot чаще путает короткие, предметно близкие описания и работает заметно
медленнее. Его полезно оставить как исследовательский baseline, но не как
основной MVP-инференс.

Rule-based остается важным baseline: он быстрый и интерпретируемый, но
плохо переносит синонимы и формулировки вне словаря.

## Архитектура интеграции в HivePoint

Текущий MVP реализован как отдельный FastAPI-сервис:

```text
Seller Studio form
  -> HivePoint backend: POST /catalog/ai/category-suggestions
  -> ml-service: POST /classify
  -> EmbeddingClassifier
  -> { category, categoryScore, tags, method, model }
```

Категория и теги подставляются в форму, но остаются редактируемыми. В базе
они хранятся в существующих полях продукта:

```prisma
category String
tags     String[]
```

Для поиска в MVP достаточно обычных фильтров:

```ts
where: { category: "payments", tags: { hasSome: ["subscription"] } }
```

Дальнейшее расширение до RAG-ассистента логично строить на тех же embeddings:
хранить embedding карточки API в Postgres + pgvector, искать top-k релевантных
API по запросу пользователя, а LLM использовать для объяснения выбора.

## Ограничения исследования

- Датасет все еще синтетический; для сильной магистерской желательно добавить
  реальные или полу-реальные карточки с API marketplace.
- `test` содержит 40 карточек: этого достаточно для пилотного сравнения, но
  для статистически устойчивых выводов лучше 150-200 карточек.
- Разметка сделана одним автором; желательно добавить second-label pass или
  хотя бы ревизию спорных примеров.
- Теги оцениваются как плоский multi-label список; связи между категорией и
  допустимыми тегами пока не моделируются.

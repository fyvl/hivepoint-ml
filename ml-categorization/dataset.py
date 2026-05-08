"""Synthetic but realistic API marketplace dataset.

The corpus is intentionally small enough for MVP experiments, but large enough
to support a basic dev/test split for a thesis-style evaluation:

- 10 marketplace categories
- 100 API cards, 10 per category
- 60 dev examples for rule/taxonomy iteration
- 40 test examples for final metrics

Every item has:
    name, description, true_category, true_tags, split
"""

from __future__ import annotations

from typing import Iterable, Literal


SplitName = Literal["dev", "test", "all"]


CATEGORY_CASES: dict[str, list[dict[str, object]]] = {
    "payments": [
        {
            "name": "CardFlow Checkout",
            "description": "Accept card payments, 3DS checks, refunds, and hosted checkout sessions for web and mobile stores.",
            "true_tags": ["card", "refund", "webhook"],
        },
        {
            "name": "Subscriptly Billing",
            "description": "Recurring subscription billing with invoice generation, plan changes, payment retries, and customer portal links.",
            "true_tags": ["subscription", "invoice"],
        },
        {
            "name": "InvoiceRail",
            "description": "Create invoices, send payment reminders, track paid and overdue bills, and export accounting records.",
            "true_tags": ["invoice", "webhook"],
        },
        {
            "name": "RefundDesk API",
            "description": "Automate payment refunds, partial reversals, dispute metadata, and transaction status callbacks.",
            "true_tags": ["refund", "card", "webhook"],
        },
        {
            "name": "CryptoPay Bridge",
            "description": "Process crypto payments in BTC, ETH, and stablecoins with exchange-rate locking and settlement webhooks.",
            "true_tags": ["crypto", "exchange-rate", "webhook"],
        },
        {
            "name": "Metered Billing Core",
            "description": "Usage-based billing API for SaaS products with subscriptions, invoices, and overage calculation.",
            "true_tags": ["subscription", "invoice", "batch"],
        },
        {
            "name": "BankCard Tokenizer",
            "description": "Tokenize bank card data, run card verification, and forward payment authorization events to merchants.",
            "true_tags": ["card", "webhook"],
        },
        {
            "name": "Marketplace Payouts",
            "description": "Split payments between sellers, schedule payout batches, handle refunds, and reconcile balances.",
            "true_tags": ["batch", "refund"],
        },
        {
            "name": "Payment Links API",
            "description": "Generate one-time payment links, checkout pages, invoice references, and webhook notifications.",
            "true_tags": ["invoice", "webhook"],
        },
        {
            "name": "Subscription Dunning",
            "description": "Recover failed recurring payments with retry schedules, card update links, and billing notifications.",
            "true_tags": ["subscription", "card"],
        },
    ],
    "communications": [
        {
            "name": "SMS Courier",
            "description": "Send SMS messages globally with delivery receipts, sender IDs, Unicode support, and webhook status updates.",
            "true_tags": ["sms", "webhook"],
        },
        {
            "name": "Email Relay Pro",
            "description": "Transactional email delivery API with templates, bounce tracking, suppression lists, and delivery metrics.",
            "true_tags": ["email", "metrics"],
        },
        {
            "name": "PushPulse",
            "description": "Push notifications for iOS, Android, and web apps with audience segments and A/B message tests.",
            "true_tags": ["push", "ab-testing"],
        },
        {
            "name": "VoiceCall Connect",
            "description": "Programmable voice calls, IVR menus, call recording, and real-time call status callbacks.",
            "true_tags": ["voice", "real-time", "webhook"],
        },
        {
            "name": "ChatBot Gateway",
            "description": "Omnichannel chatbot messaging for web chat, messengers, support flows, and escalation events.",
            "true_tags": ["chatbot", "webhook"],
        },
        {
            "name": "Campaign Messenger",
            "description": "Batch marketing campaigns across SMS and email with scheduling, opt-out handling, and delivery analytics.",
            "true_tags": ["sms", "email", "batch"],
        },
        {
            "name": "NotifyHub",
            "description": "Unified notification API for email, push, SMS, and voice fallback rules for product teams.",
            "true_tags": ["email", "push", "sms"],
        },
        {
            "name": "Inbox Parser",
            "description": "Receive inbound email, parse attachments, route messages, and trigger webhook workflows.",
            "true_tags": ["email", "webhook"],
        },
        {
            "name": "Call Center Events",
            "description": "Stream real-time voice call events, queue updates, and agent availability changes to dashboards.",
            "true_tags": ["voice", "real-time"],
        },
        {
            "name": "Support Chat API",
            "description": "Embed support chat, chatbot handoff, conversation history, and messenger notifications into apps.",
            "true_tags": ["chatbot", "push"],
        },
    ],
    "auth_identity": [
        {
            "name": "OAuthGate",
            "description": "OAuth 2.0 authorization, social login, access token rotation, and scoped API permissions.",
            "true_tags": ["oauth", "sso"],
        },
        {
            "name": "Enterprise SSO Hub",
            "description": "Single sign-on for enterprise apps with SAML, OIDC, directory sync, and session management.",
            "true_tags": ["sso", "oauth"],
        },
        {
            "name": "TwoFactor SMS",
            "description": "Two-factor authentication with SMS codes, TOTP enrollment, backup codes, and risk checks.",
            "true_tags": ["2fa", "sms"],
        },
        {
            "name": "KYC Passport Verify",
            "description": "KYC identity verification from passport photos, selfie checks, liveness, and sanction screening.",
            "true_tags": ["kyc", "biometrics", "fraud"],
        },
        {
            "name": "FaceID Match",
            "description": "Biometric face comparison, liveness detection, and user identity proofing for onboarding flows.",
            "true_tags": ["biometrics", "kyc"],
        },
        {
            "name": "Login Risk Engine",
            "description": "Score suspicious login attempts, impossible travel, device signals, and step-up authentication triggers.",
            "true_tags": ["fraud", "2fa"],
        },
        {
            "name": "Passwordless Auth",
            "description": "Magic links, passkeys, email login, session refresh, and OAuth-compatible identity tokens.",
            "true_tags": ["oauth", "email"],
        },
        {
            "name": "Document Check API",
            "description": "Verify national IDs, passports, and address documents with OCR extraction and fraud indicators.",
            "true_tags": ["kyc", "ocr", "fraud"],
        },
        {
            "name": "Consent Identity Vault",
            "description": "Store identity consent records, SSO profile attributes, and audit-ready authentication events.",
            "true_tags": ["sso", "logging"],
        },
        {
            "name": "Biometric Access API",
            "description": "Authenticate users with face and fingerprint biometrics and return confidence scores for access decisions.",
            "true_tags": ["biometrics", "real-time"],
        },
    ],
    "data_validation": [
        {
            "name": "EmailValidator Pro",
            "description": "Validate email addresses, MX records, disposable domains, and mailbox risk before signup.",
            "true_tags": ["email-validation", "fraud"],
        },
        {
            "name": "PhoneCheck Global",
            "description": "Phone validation API for mobile, landline, carrier, country, and number reachability checks.",
            "true_tags": ["phone-validation"],
        },
        {
            "name": "FraudShield",
            "description": "Real-time fraud scoring for transactions, accounts, device fingerprints, and suspicious behavior.",
            "true_tags": ["fraud", "real-time"],
        },
        {
            "name": "Lead Enrichment API",
            "description": "Enrich lead records with company, domain, location, email quality, and profile attributes.",
            "true_tags": ["email-validation"],
        },
        {
            "name": "Address Cleanser",
            "description": "Validate postal addresses, normalize fields, detect incomplete data, and geocode deliverable locations.",
            "true_tags": ["geocoding"],
        },
        {
            "name": "Disposable Mail Guard",
            "description": "Detect temporary email providers, risky domains, role accounts, and fake signup patterns.",
            "true_tags": ["email-validation", "fraud"],
        },
        {
            "name": "Risk Score Batch",
            "description": "Batch validation jobs for customer files with fraud flags, phone checks, and enrichment columns.",
            "true_tags": ["batch", "fraud", "phone-validation"],
        },
        {
            "name": "Company Domain Verify",
            "description": "Verify business domains, email patterns, MX records, and company metadata for B2B onboarding.",
            "true_tags": ["email-validation"],
        },
        {
            "name": "Profile Quality API",
            "description": "Score user profile completeness, suspicious values, duplicate records, and enrichment opportunities.",
            "true_tags": ["fraud", "metrics"],
        },
        {
            "name": "Signup Abuse Detector",
            "description": "Detect bot signups, disposable emails, proxy risk, and velocity anomalies in real time.",
            "true_tags": ["fraud", "email-validation", "real-time"],
        },
    ],
    "ai_ml": [
        {
            "name": "GPT Wrapper API",
            "description": "LLM API for text generation, question answering, summarization, entity extraction, and prompt templates.",
            "true_tags": ["llm"],
        },
        {
            "name": "Embedding Search Core",
            "description": "Generate text embeddings for semantic search, clustering, recommendations, and RAG retrieval.",
            "true_tags": ["embeddings", "llm"],
        },
        {
            "name": "VisionTag",
            "description": "Computer vision API for object detection, image tagging, OCR, and visual moderation signals.",
            "true_tags": ["computer-vision", "ocr"],
        },
        {
            "name": "NLP Classifier",
            "description": "Classify support tickets, extract topics, detect language, and route text with machine learning models.",
            "true_tags": ["llm"],
        },
        {
            "name": "Recommendation Engine",
            "description": "AI recommendations for products, content, and user segments using behavioral embeddings.",
            "true_tags": ["embeddings"],
        },
        {
            "name": "Prompt Safety API",
            "description": "Detect unsafe prompts, jailbreak attempts, toxic text, and policy violations for LLM applications.",
            "true_tags": ["llm", "fraud"],
        },
        {
            "name": "Image Caption AI",
            "description": "Generate image captions, alt text, scene descriptions, and searchable visual labels.",
            "true_tags": ["computer-vision", "llm"],
        },
        {
            "name": "Speech Intent Model",
            "description": "Classify transcribed speech intents, extract entities, and produce summaries from call center audio.",
            "true_tags": ["speech-to-text", "llm"],
        },
        {
            "name": "Vector Dedup API",
            "description": "Find near-duplicate records and semantic matches using embeddings and similarity thresholds.",
            "true_tags": ["embeddings"],
        },
        {
            "name": "AutoML Labeler",
            "description": "Suggest labels for datasets, train lightweight classifiers, and evaluate prediction quality.",
            "true_tags": ["batch", "metrics"],
        },
    ],
    "geo_maps": [
        {
            "name": "GeoRoute",
            "description": "Geocoding, reverse geocoding, route calculation, distance matrix, and delivery path optimization.",
            "true_tags": ["geocoding", "routing"],
        },
        {
            "name": "WeatherNow",
            "description": "Current weather, hourly forecast, severe alerts, and climate normals by coordinates or city.",
            "true_tags": ["weather"],
        },
        {
            "name": "MapTile Static",
            "description": "Generate static map images, markers, bounding boxes, and map snapshots for reports.",
            "true_tags": ["geocoding", "image-processing"],
        },
        {
            "name": "Fleet ETA API",
            "description": "Estimate arrival time for couriers using traffic-aware routing and live vehicle coordinates.",
            "true_tags": ["routing", "real-time"],
        },
        {
            "name": "Address Autocomplete",
            "description": "Autocomplete addresses, normalize locations, return coordinates, and validate deliverable places.",
            "true_tags": ["geocoding"],
        },
        {
            "name": "Store Locator",
            "description": "Find nearest stores, service zones, delivery radius, and route distance from customer location.",
            "true_tags": ["geocoding", "routing"],
        },
        {
            "name": "Route Batch Planner",
            "description": "Batch route optimization for many stops, depot constraints, and delivery windows.",
            "true_tags": ["routing", "batch"],
        },
        {
            "name": "GeoFence Events",
            "description": "Trigger real-time webhooks when devices enter, leave, or dwell inside configured geofences.",
            "true_tags": ["real-time", "webhook"],
        },
        {
            "name": "Marine Weather Grid",
            "description": "Weather forecast data for sea routes, wind, waves, pressure, and route safety alerts.",
            "true_tags": ["weather", "routing"],
        },
        {
            "name": "Coordinates Cleanroom",
            "description": "Validate GPS coordinates, detect impossible jumps, and enrich locations with country metadata.",
            "true_tags": ["geocoding", "fraud"],
        },
    ],
    "finance_data": [
        {
            "name": "FX Rates Live",
            "description": "Real-time exchange rates, historical currency conversion, and crypto pair quotes.",
            "true_tags": ["exchange-rate", "crypto", "real-time"],
        },
        {
            "name": "OpenBank Aggregator",
            "description": "Open banking account aggregation, balances, transaction categories, and bank connection status.",
            "true_tags": ["banking"],
        },
        {
            "name": "StockQuote Stream",
            "description": "Stock prices, market snapshots, ticker search, corporate actions, and delayed exchange data.",
            "true_tags": ["stocks", "real-time"],
        },
        {
            "name": "Crypto Index API",
            "description": "Cryptocurrency prices, market capitalization, candles, token metadata, and exchange-rate conversions.",
            "true_tags": ["crypto", "exchange-rate"],
        },
        {
            "name": "IBAN Check",
            "description": "Validate bank account identifiers, IBAN structure, bank routing metadata, and payment readiness.",
            "true_tags": ["banking"],
        },
        {
            "name": "Portfolio Metrics",
            "description": "Calculate portfolio returns, stock allocation, risk metrics, and historical performance charts.",
            "true_tags": ["stocks", "metrics"],
        },
        {
            "name": "Bank Transaction Sync",
            "description": "Sync bank transactions, balances, merchant names, and category labels for finance apps.",
            "true_tags": ["banking", "batch"],
        },
        {
            "name": "Exchange Alert API",
            "description": "Create currency threshold alerts, real-time rate webhooks, and historical conversion reports.",
            "true_tags": ["exchange-rate", "webhook"],
        },
        {
            "name": "Market News Signals",
            "description": "Financial news sentiment, stock ticker mentions, and alert scores for trading workflows.",
            "true_tags": ["stocks", "llm"],
        },
        {
            "name": "Crypto Risk Ledger",
            "description": "Score wallet risk, crypto transaction exposure, sanctions matches, and suspicious transfers.",
            "true_tags": ["crypto", "fraud"],
        },
    ],
    "ecommerce_logistics": [
        {
            "name": "ShipTrack",
            "description": "Track parcels across carriers, normalize shipping statuses, estimate delivery dates, and send webhooks.",
            "true_tags": ["shipping", "webhook"],
        },
        {
            "name": "ProductFeed Sync",
            "description": "Sync product catalogs, prices, inventory, images, and marketplace listings across stores.",
            "true_tags": ["products", "image-processing"],
        },
        {
            "name": "Warehouse Stock API",
            "description": "Inventory levels, stock reservations, batch updates, and warehouse movement events.",
            "true_tags": ["products", "batch"],
        },
        {
            "name": "Delivery Quote API",
            "description": "Calculate shipping price, courier options, delivery windows, and parcel restrictions.",
            "true_tags": ["shipping", "routing"],
        },
        {
            "name": "Returns Portal API",
            "description": "Handle ecommerce returns, labels, refund status, parcel tracking, and customer notifications.",
            "true_tags": ["shipping", "refund"],
        },
        {
            "name": "Marketplace Orders",
            "description": "Import marketplace orders, product SKUs, fulfillment states, and batch shipment updates.",
            "true_tags": ["products", "batch"],
        },
        {
            "name": "Catalog Search API",
            "description": "Product search, filters, facets, availability, and ranking signals for ecommerce catalogs.",
            "true_tags": ["products", "metrics"],
        },
        {
            "name": "Last Mile Events",
            "description": "Real-time courier location updates, delivery status changes, and failed delivery webhooks.",
            "true_tags": ["shipping", "real-time", "webhook"],
        },
        {
            "name": "Price Monitor",
            "description": "Monitor marketplace product prices, stock changes, competitor listings, and alert workflows.",
            "true_tags": ["products", "webhook"],
        },
        {
            "name": "Fulfillment Planner",
            "description": "Plan picking, packing, batch shipments, stock allocation, and warehouse route priorities.",
            "true_tags": ["shipping", "batch"],
        },
    ],
    "media_content": [
        {
            "name": "Transcribe.ai",
            "description": "Speech-to-text transcription for audio and video files with speaker labels and timestamps.",
            "true_tags": ["speech-to-text", "transcription"],
        },
        {
            "name": "TranslateBox",
            "description": "Translate text and documents between languages while preserving formatting and detecting source language.",
            "true_tags": ["translation"],
        },
        {
            "name": "OCR Receipt Reader",
            "description": "Extract text, totals, dates, and line items from receipt images and PDF documents.",
            "true_tags": ["ocr", "image-processing"],
        },
        {
            "name": "ImageResize CDN",
            "description": "Resize, crop, compress, watermark, and optimize images for web and mobile delivery.",
            "true_tags": ["image-processing"],
        },
        {
            "name": "Video Thumbnail API",
            "description": "Generate thumbnails, extract frames, detect scenes, and process video metadata in batch.",
            "true_tags": ["image-processing", "batch"],
        },
        {
            "name": "Subtitle Maker",
            "description": "Create subtitles from speech-to-text transcripts and translate captions into multiple languages.",
            "true_tags": ["speech-to-text", "translation"],
        },
        {
            "name": "Document OCR Batch",
            "description": "Batch OCR for scanned contracts, invoices, PDFs, and searchable document archives.",
            "true_tags": ["ocr", "batch"],
        },
        {
            "name": "Media Moderation",
            "description": "Detect unsafe images, explicit content, text overlays, and policy violations in uploaded media.",
            "true_tags": ["computer-vision", "ocr"],
        },
        {
            "name": "Podcast Transcript API",
            "description": "Transcribe podcasts, separate speakers, generate chapters, and export searchable text.",
            "true_tags": ["transcription", "speech-to-text"],
        },
        {
            "name": "Localized Content API",
            "description": "Translate product descriptions, adapt text for locales, and queue localization jobs.",
            "true_tags": ["translation", "batch"],
        },
    ],
    "analytics_monitoring": [
        {
            "name": "MetricsPipe",
            "description": "Collect product metrics, events, funnels, cohort analytics, and dashboard-ready aggregates.",
            "true_tags": ["metrics"],
        },
        {
            "name": "LogStream",
            "description": "Centralized logging, log search, real-time monitoring, alerting, and anomaly detection.",
            "true_tags": ["logging", "real-time"],
        },
        {
            "name": "AB Experiment API",
            "description": "Create A/B tests, assign variants, collect conversion metrics, and report experiment results.",
            "true_tags": ["ab-testing", "metrics"],
        },
        {
            "name": "Uptime Watch",
            "description": "Monitor API uptime, latency, error rates, incidents, and status page notifications.",
            "true_tags": ["metrics", "webhook"],
        },
        {
            "name": "Event Lake Ingest",
            "description": "Batch and streaming event ingestion for analytics warehouses with schema validation.",
            "true_tags": ["batch", "real-time", "metrics"],
        },
        {
            "name": "AuditTrail API",
            "description": "Store audit logs, user actions, compliance events, and searchable activity timelines.",
            "true_tags": ["logging"],
        },
        {
            "name": "Observability Bridge",
            "description": "Collect logs, metrics, traces, and service health signals for engineering dashboards.",
            "true_tags": ["logging", "metrics"],
        },
        {
            "name": "Conversion Analytics",
            "description": "Track checkout funnels, attribution, product analytics, and conversion metrics for growth teams.",
            "true_tags": ["metrics", "ab-testing"],
        },
        {
            "name": "Realtime Alert API",
            "description": "Create real-time alerts from logs and metrics and deliver incidents through webhooks.",
            "true_tags": ["real-time", "webhook", "logging"],
        },
        {
            "name": "Feature Flag Metrics",
            "description": "Measure feature flag rollouts, experiment cohorts, usage metrics, and impact dashboards.",
            "true_tags": ["ab-testing", "metrics"],
        },
    ],
}


def _build_dataset() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for category, cases in CATEGORY_CASES.items():
        for index, case in enumerate(cases):
            rows.append(
                {
                    "name": case["name"],
                    "description": case["description"],
                    "true_category": category,
                    "true_tags": case["true_tags"],
                    "split": "dev" if index < 6 else "test",
                }
            )
    return rows


DATASET = _build_dataset()
DEV_SET = [item for item in DATASET if item["split"] == "dev"]
TEST_SET = [item for item in DATASET if item["split"] == "test"]


def get_dataset(split: SplitName = "all") -> list[dict[str, object]]:
    if split == "dev":
        return DEV_SET
    if split == "test":
        return TEST_SET
    return DATASET


def iter_by_category(split: SplitName = "all") -> Iterable[tuple[str, list[dict[str, object]]]]:
    dataset = get_dataset(split)
    for category in CATEGORY_CASES:
        yield category, [
            item for item in dataset if item["true_category"] == category
        ]

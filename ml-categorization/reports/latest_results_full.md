# API categorization experiment

Dataset: 100 total, 60 dev, 40 test.
Current split: test (40 items).
CUDA: available (NVIDIA GeForce RTX 4070 SUPER, torch 2.11.0+cu128, CUDA 12.8)

## Split balance
| category             |   items |
|----------------------|---------|
| payments             |       4 |
| communications       |       4 |
| auth_identity        |       4 |
| data_validation      |       4 |
| ai_ml                |       4 |
| geo_maps             |       4 |
| finance_data         |       4 |
| ecommerce_logistics  |       4 |
| media_content        |       4 |
| analytics_monitoring |       4 |

## Main metrics
| method                   |   accuracy |   precision |   recall |    f1 |   precision@3 |   recall@3 |   ms/item |
|--------------------------|------------|-------------|----------|-------|---------------|------------|-----------|
| rule-based               |      0.675 |       0.75  |    0.675 | 0.663 |         0.642 |      0.512 |       0   |
| embeddings (MiniLM)      |      0.85  |       0.897 |    0.85  | 0.84  |         0.4   |      0.588 |       7.3 |
| zero-shot (mDeBERTa NLI) |      0.55  |       0.624 |    0.55  | 0.5   |         0.45  |      0.658 |     789.6 |

=== Per-method category errors ===

[rule-based] category errors: 13
  Inbox Parser                 true=communications         pred=ai_ml
  Document Check API           true=auth_identity          pred=data_validation
  Company Domain Verify        true=data_validation        pred=ai_ml
  Route Batch Planner          true=geo_maps               pred=ai_ml
  GeoFence Events              true=geo_maps               pred=ai_ml
  Coordinates Cleanroom        true=geo_maps               pred=ai_ml
  Exchange Alert API           true=finance_data           pred=ai_ml
  Last Mile Events             true=ecommerce_logistics    pred=ai_ml
  Fulfillment Planner          true=ecommerce_logistics    pred=ai_ml
  Document OCR Batch           true=media_content          pred=payments
  Media Moderation             true=media_content          pred=ai_ml
  Podcast Transcript API       true=media_content          pred=ai_ml
  Localized Content API        true=media_content          pred=ecommerce_logistics

[embeddings (MiniLM)] category errors: 6
  Document Check API           true=auth_identity          pred=data_validation score=0.638
  Image Caption AI             true=ai_ml                  pred=media_content score=0.547
  Speech Intent Model          true=ai_ml                  pred=media_content score=0.439
  Vector Dedup API             true=ai_ml                  pred=data_validation score=0.449
  Price Monitor                true=ecommerce_logistics    pred=analytics_monitoring score=0.534
  Document OCR Batch           true=media_content          pred=data_validation score=0.409

[zero-shot (mDeBERTa NLI)] category errors: 18
  BankCard Tokenizer           true=payments               pred=auth_identity
  Marketplace Payouts          true=payments               pred=finance_data
  Payment Links API            true=payments               pred=finance_data
  Company Domain Verify        true=data_validation        pred=auth_identity
  Signup Abuse Detector        true=data_validation        pred=auth_identity
  Image Caption AI             true=ai_ml                  pred=media_content
  Speech Intent Model          true=ai_ml                  pred=auth_identity
  Vector Dedup API             true=ai_ml                  pred=analytics_monitoring
  AutoML Labeler               true=ai_ml                  pred=analytics_monitoring
  Route Batch Planner          true=geo_maps               pred=communications
  Marine Weather Grid          true=geo_maps               pred=data_validation
  Coordinates Cleanroom        true=geo_maps               pred=data_validation
  Crypto Risk Ledger           true=finance_data           pred=analytics_monitoring
  Last Mile Events             true=ecommerce_logistics    pred=analytics_monitoring
  Price Monitor                true=ecommerce_logistics    pred=finance_data
  Fulfillment Planner          true=ecommerce_logistics    pred=data_validation
  Document OCR Batch           true=media_content          pred=finance_data
  Observability Bridge         true=analytics_monitoring   pred=data_validation

## Confusion matrix: embeddings
| true \ pred          |   payments |   communications |   auth_identity |   data_validation |   ai_ml |   geo_maps |   finance_data |   ecommerce_logistics |   media_content |   analytics_monitoring |
|----------------------|------------|------------------|-----------------|-------------------|---------|------------|----------------|-----------------------|-----------------|------------------------|
| payments             |          4 |                0 |               0 |                 0 |       0 |          0 |              0 |                     0 |               0 |                      0 |
| communications       |          0 |                4 |               0 |                 0 |       0 |          0 |              0 |                     0 |               0 |                      0 |
| auth_identity        |          0 |                0 |               3 |                 1 |       0 |          0 |              0 |                     0 |               0 |                      0 |
| data_validation      |          0 |                0 |               0 |                 4 |       0 |          0 |              0 |                     0 |               0 |                      0 |
| ai_ml                |          0 |                0 |               0 |                 1 |       1 |          0 |              0 |                     0 |               2 |                      0 |
| geo_maps             |          0 |                0 |               0 |                 0 |       0 |          4 |              0 |                     0 |               0 |                      0 |
| finance_data         |          0 |                0 |               0 |                 0 |       0 |          0 |              4 |                     0 |               0 |                      0 |
| ecommerce_logistics  |          0 |                0 |               0 |                 0 |       0 |          0 |              0 |                     3 |               0 |                      1 |
| media_content        |          0 |                0 |               0 |                 1 |       0 |          0 |              0 |                     0 |               3 |                      0 |
| analytics_monitoring |          0 |                0 |               0 |                 0 |       0 |          0 |              0 |                     0 |               0 |                      4 |

## Embedding ablation
| text input        |   accuracy |    f1 |   precision@3 |   recall@3 |
|-------------------|------------|-------|---------------|------------|
| title             |      0.625 | 0.616 |         0.275 |      0.417 |
| description       |      0.775 | 0.74  |         0.408 |      0.596 |
| title_description |      0.85  | 0.84  |         0.4   |      0.588 |

## Tag threshold experiment
|   threshold |   avg tags |   precision |   recall |    f1 |
|-------------|------------|-------------|----------|-------|
|        0.3  |       4.55 |       0.311 |    0.65  | 0.41  |
|        0.35 |       3.67 |       0.354 |    0.629 | 0.436 |
|        0.4  |       2.8  |       0.395 |    0.558 | 0.439 |
|        0.45 |       1.6  |       0.516 |    0.446 | 0.443 |
|        0.5  |       0.95 |       0.537 |    0.338 | 0.398 |

## Category reject option
|   min category score |   coverage |   accepted accuracy |
|----------------------|------------|---------------------|
|                 0.35 |      0.95  |               0.842 |
|                 0.45 |      0.65  |               0.885 |
|                 0.55 |      0.325 |               0.923 |
|                 0.65 |      0     |               0     |


"""Метрики качества для категории (single-label) и тегов (multi-label).

Категория:
    accuracy, precision, recall, F1 (macro).
    macro = усреднение по классам, чтобы редкие категории не растворялись.

Теги:
    precision@k, recall@k. k=3 — мы готовы показать селлеру топ-3 предложения
    в UI, и хотим, чтобы среди них было максимум правильных.
"""

from typing import List

from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
)


def category_metrics(y_true: List[str], y_pred: List[str]) -> dict:
    """Метрики для одной-категория-на-API."""
    acc = accuracy_score(y_true, y_pred)
    p, r, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0,
    )
    return {"accuracy": acc, "precision": p, "recall": r, "f1": f1}


def tags_at_k(
    y_true_list: List[List[str]],
    y_pred_list: List[List[str]],
    k: int = 3,
) -> dict:
    """precision@k и recall@k, усреднённые по датасету.

    precision@k = доля правильных тегов среди top-k предсказаний
    recall@k    = доля найденных правильных тегов из общего числа правильных
    """
    precisions, recalls = [], []
    for true, pred in zip(y_true_list, y_pred_list):
        true_set = set(true)
        pred_topk = pred[:k]
        if not pred_topk:
            precisions.append(0.0)
        else:
            precisions.append(len(true_set & set(pred_topk)) / len(pred_topk))
        if not true_set:
            # Нечего ловить — recall неопределён, считаем нейтральным 1.0.
            recalls.append(1.0)
        else:
            recalls.append(len(true_set & set(pred_topk)) / len(true_set))
    return {
        f"precision@{k}": sum(precisions) / len(precisions),
        f"recall@{k}": sum(recalls) / len(recalls),
    }


def tags_set_metrics(
    y_true_list: List[List[str]],
    y_pred_list: List[List[str]],
) -> dict:
    """Macro precision/recall/F1 for variable-size multi-label predictions."""
    precisions, recalls, f1s = [], [], []
    for true, pred in zip(y_true_list, y_pred_list):
        true_set = set(true)
        pred_set = set(pred)
        tp = len(true_set & pred_set)
        precision = tp / len(pred_set) if pred_set else 0.0
        recall = tp / len(true_set) if true_set else 1.0
        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall > 0
            else 0.0
        )
        precisions.append(precision)
        recalls.append(recall)
        f1s.append(f1)
    return {
        "tag_precision": sum(precisions) / len(precisions),
        "tag_recall": sum(recalls) / len(recalls),
        "tag_f1": sum(f1s) / len(f1s),
    }


def confusion_rows(
    y_true: List[str],
    y_pred: List[str],
    labels: List[str],
) -> list[list[object]]:
    """Return confusion matrix rows suitable for tabulate."""
    matrix = confusion_matrix(y_true, y_pred, labels=labels)
    return [
        [label, *[int(value) for value in matrix[row_index]]]
        for row_index, label in enumerate(labels)
    ]

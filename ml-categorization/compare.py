"""Run classification experiments for the API categorization prototype.

Examples:
    python compare.py
    python compare.py --split test --skip-zero-shot
    python compare.py --split test --report reports/latest_results.md
"""

from __future__ import annotations

import argparse
from pathlib import Path
from time import perf_counter
from typing import Callable

from tabulate import tabulate

from categories import CATEGORIES, TAGS
from dataset import DATASET, DEV_SET, TEST_SET, get_dataset, iter_by_category
from metrics import category_metrics, confusion_rows, tags_at_k, tags_set_metrics
from rule_based import predict_rule_based


PredictionFn = Callable[[dict[str, object]], tuple[str, list[str], float | None]]


def build_text(item: dict[str, object], mode: str = "title_description") -> str:
    title = str(item["name"])
    description = str(item["description"])
    if mode == "title":
        return title
    if mode == "description":
        return description
    return f"{title}. {description}"


def print_runtime() -> str:
    try:
        import torch

        if torch.cuda.is_available():
            return (
                "CUDA: available "
                f"({torch.cuda.get_device_name(0)}, torch {torch.__version__}, "
                f"CUDA {torch.version.cuda})"
            )
        return f"CUDA: unavailable (torch {torch.__version__})"
    except Exception as exc:
        return f"CUDA: check failed ({type(exc).__name__}: {exc})"


def evaluate_method(name: str, predict_fn: PredictionFn, dataset: list[dict[str, object]]) -> dict:
    cat_pred, tags_pred = [], []
    cat_true, tags_true = [], []
    scores: list[float | None] = []
    detailed = []
    started = perf_counter()

    for item in dataset:
        c_hat, t_hat, score = predict_fn(item)
        cat_pred.append(c_hat)
        tags_pred.append(t_hat)
        scores.append(score)
        cat_true.append(str(item["true_category"]))
        tags_true.append(list(item["true_tags"]))
        detailed.append(
            {
                "name": item["name"],
                "true_cat": item["true_category"],
                "pred_cat": c_hat,
                "true_tags": item["true_tags"],
                "pred_tags": t_hat,
                "score": score,
                "ok": c_hat == item["true_category"],
            }
        )

    elapsed = perf_counter() - started
    cm = category_metrics(cat_true, cat_pred)
    tm = tags_at_k(tags_true, tags_pred, k=3)
    return {
        "method": name,
        **cm,
        **tm,
        "latency_ms_per_item": elapsed * 1000 / max(len(dataset), 1),
        "_detailed": detailed,
        "_cat_true": cat_true,
        "_cat_pred": cat_pred,
        "_tags_true": tags_true,
        "_tags_pred": tags_pred,
        "_scores": scores,
    }


def format_summary(results: list[dict]) -> str:
    headers = [
        "method",
        "accuracy",
        "precision",
        "recall",
        "f1",
        "precision@3",
        "recall@3",
        "ms/item",
    ]
    rows = [
        [
            r["method"],
            f"{r['accuracy']:.3f}",
            f"{r['precision']:.3f}",
            f"{r['recall']:.3f}",
            f"{r['f1']:.3f}",
            f"{r['precision@3']:.3f}",
            f"{r['recall@3']:.3f}",
            f"{r['latency_ms_per_item']:.1f}",
        ]
        for r in results
    ]
    return tabulate(rows, headers=headers, tablefmt="github")


def format_errors(results: list[dict]) -> str:
    lines = ["=== Per-method category errors ==="]
    for result in results:
        errors = [row for row in result["_detailed"] if not row["ok"]]
        lines.append(f"\n[{result['method']}] category errors: {len(errors)}")
        for row in errors[:20]:
            score = row["score"]
            score_text = "" if score is None else f" score={score:.3f}"
            lines.append(
                f"  {str(row['name'])[:28]:28s} true={row['true_cat']:22s} "
                f"pred={row['pred_cat']}{score_text}"
            )
        if len(errors) > 20:
            lines.append(f"  ... {len(errors) - 20} more")
    return "\n".join(lines)


def format_confusion(result: dict) -> str:
    labels = list(CATEGORIES.keys())
    rows = confusion_rows(result["_cat_true"], result["_cat_pred"], labels)
    return tabulate(rows, headers=["true \\ pred", *labels], tablefmt="github")


def embedding_ablation(emb, dataset: list[dict[str, object]]) -> str:
    rows = []
    for mode in ["title", "description", "title_description"]:
        result = evaluate_method(
            f"embeddings/{mode}",
            lambda item, text_mode=mode: _predict_embedding(emb, item, text_mode),
            dataset,
        )
        rows.append(
            [
                mode,
                f"{result['accuracy']:.3f}",
                f"{result['f1']:.3f}",
                f"{result['precision@3']:.3f}",
                f"{result['recall@3']:.3f}",
            ]
        )
    return tabulate(
        rows,
        headers=["text input", "accuracy", "f1", "precision@3", "recall@3"],
        tablefmt="github",
    )


def tag_threshold_experiment(emb, dataset: list[dict[str, object]]) -> str:
    rows = []
    for threshold in [0.30, 0.35, 0.40, 0.45, 0.50]:
        y_true, y_pred = [], []
        for item in dataset:
            result = emb.predict_with_scores(
                build_text(item),
                top_k_tags=len(TAGS),
            )
            selected = [
                tag["tag"]
                for tag in result["tags"]
                if float(tag["score"]) >= threshold
            ][:5]
            y_true.append(list(item["true_tags"]))
            y_pred.append(selected)
        metrics = tags_set_metrics(y_true, y_pred)
        avg_tags = sum(len(tags) for tags in y_pred) / max(len(y_pred), 1)
        rows.append(
            [
                f"{threshold:.2f}",
                f"{avg_tags:.2f}",
                f"{metrics['tag_precision']:.3f}",
                f"{metrics['tag_recall']:.3f}",
                f"{metrics['tag_f1']:.3f}",
            ]
        )
    return tabulate(
        rows,
        headers=["threshold", "avg tags", "precision", "recall", "f1"],
        tablefmt="github",
    )


def category_reject_experiment(result: dict) -> str:
    scored = [
        row
        for row in result["_detailed"]
        if isinstance(row["score"], float)
    ]
    rows = []
    for threshold in [0.35, 0.45, 0.55, 0.65]:
        accepted = [row for row in scored if row["score"] >= threshold]
        coverage = len(accepted) / max(len(scored), 1)
        accuracy = (
            sum(1 for row in accepted if row["ok"]) / len(accepted)
            if accepted
            else 0.0
        )
        rows.append([f"{threshold:.2f}", f"{coverage:.3f}", f"{accuracy:.3f}"])
    return tabulate(
        rows,
        headers=["min category score", "coverage", "accepted accuracy"],
        tablefmt="github",
    )


def dataset_overview(split: str) -> str:
    rows = []
    for category, items in iter_by_category(split):
        rows.append([category, len(items)])
    return tabulate(rows, headers=["category", "items"], tablefmt="github")


def _predict_rule(item: dict[str, object]) -> tuple[str, list[str], None]:
    category, tags = predict_rule_based(build_text(item), top_k_tags=3)
    return category, tags, None


def _predict_embedding(
    emb,
    item: dict[str, object],
    text_mode: str = "title_description",
) -> tuple[str, list[str], float]:
    result = emb.predict_with_scores(build_text(item, text_mode), top_k_tags=3)
    return (
        result["category"],
        [tag["tag"] for tag in result["tags"]],
        float(result["category_score"]),
    )


def _predict_zero_shot(zs, item: dict[str, object]) -> tuple[str, list[str], None]:
    category, tags = zs.predict(build_text(item), top_k_tags=3)
    return category, tags, None


def run(args: argparse.Namespace) -> str:
    dataset = get_dataset(args.split)
    lines = [
        "# API categorization experiment",
        "",
        f"Dataset: {len(DATASET)} total, {len(DEV_SET)} dev, {len(TEST_SET)} test.",
        f"Current split: {args.split} ({len(dataset)} items).",
        print_runtime(),
        "",
        "## Split balance",
        dataset_overview(args.split),
        "",
    ]

    results = [evaluate_method("rule-based", _predict_rule, dataset)]
    emb = None

    try:
        from embeddings_clf import EmbeddingClassifier

        emb = EmbeddingClassifier()
        emb_result = evaluate_method(
            "embeddings (MiniLM)",
            lambda item: _predict_embedding(emb, item),
            dataset,
        )
        results.append(emb_result)
    except Exception as exc:
        lines.append(f"[skip] embeddings: {type(exc).__name__}: {exc}")
        emb_result = None

    if not args.skip_zero_shot:
        try:
            from zero_shot import ZeroShotClassifier

            zs = ZeroShotClassifier()
            results.append(
                evaluate_method(
                    "zero-shot (mDeBERTa NLI)",
                    lambda item: _predict_zero_shot(zs, item),
                    dataset,
                )
            )
        except Exception as exc:
            lines.append(f"[skip] zero-shot: {type(exc).__name__}: {exc}")

    lines.extend(
        [
            "## Main metrics",
            format_summary(results),
            "",
            format_errors(results),
            "",
        ]
    )

    if emb_result:
        lines.extend(
            [
                "## Confusion matrix: embeddings",
                format_confusion(emb_result),
                "",
            ]
        )

    if emb:
        lines.extend(
            [
                "## Embedding ablation",
                embedding_ablation(emb, dataset),
                "",
                "## Tag threshold experiment",
                tag_threshold_experiment(emb, dataset),
                "",
                "## Category reject option",
                category_reject_experiment(emb_result),
                "",
            ]
        )

    report = "\n".join(lines)
    if args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report + "\n", encoding="utf-8")
    return report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["all", "dev", "test"], default="test")
    parser.add_argument("--skip-zero-shot", action="store_true")
    parser.add_argument("--report", help="Optional Markdown report path")
    return parser.parse_args()


def main() -> None:
    print(run(parse_args()))


if __name__ == "__main__":
    main()

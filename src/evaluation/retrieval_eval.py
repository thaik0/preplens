"""Hand-labeled retrieval evaluation for PrepLens retrieval methods."""

import json
from pathlib import Path
from typing import Any, Iterable

from src.database.access import (
    list_all_chunks,
    list_chunks_missing_embeddings,
    list_query_embeddings,
)
from src.retrieval.embeddings import EMBEDDING_MODEL
from src.services.search_service import (
    feedback_chunk_search,
    hybrid_chunk_search,
    keyword_search,
    semantic_chunk_search,
)


METHODS = ("keyword", "semantic", "hybrid")
FEEDBACK_AWARE_METHOD = "feedback_aware"
ALL_METHODS = (*METHODS, FEEDBACK_AWARE_METHOD)
EMBEDDING_REQUIRED_METHODS = {"semantic", "hybrid", FEEDBACK_AWARE_METHOD}
INSUFFICIENT_CONTEXT_BEHAVIORS = {"insufficient_context", "needs_clarification"}
UNCATEGORIZED_CATEGORY = "uncategorized"


def load_evaluation_questions(path: str | Path) -> list[dict[str, Any]]:
    """Load and validate a hand-labeled JSON retrieval evaluation dataset."""
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Evaluation file does not exist: {file_path}")

    try:
        data = json.loads(file_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Evaluation file is not valid JSON: {file_path}") from exc

    if not isinstance(data, list) or not data:
        raise ValueError("Evaluation JSON must contain a non-empty list of questions.")

    questions: list[dict[str, Any]] = []
    for index, item in enumerate(data, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Evaluation item {index} must be an object.")

        item_id = item.get("id", f"question_{index}")
        question = item.get("question")
        expected_documents = item.get("expected_documents", [])
        expected_terms = item.get("expected_terms", [])
        expected_chunk_ids = item.get("relevant_chunk_ids", [])

        if not isinstance(item_id, str) or not item_id.strip():
            raise ValueError(f"Evaluation item {index} needs a non-empty id.")
        if not isinstance(question, str) or not question.strip():
            raise ValueError(f"Evaluation item {index} needs a non-empty question.")
        if not isinstance(expected_documents, list) or not all(
            isinstance(document, str) and document.strip()
            for document in expected_documents
        ):
            raise ValueError(
                f"Evaluation item {index} has invalid expected_documents."
            )
        if not isinstance(expected_terms, list) or not all(
            isinstance(term, str) and term.strip() for term in expected_terms
        ):
            raise ValueError(f"Evaluation item {index} has invalid expected_terms.")
        if not isinstance(expected_chunk_ids, list) or not all(
            isinstance(chunk_id, int) and not isinstance(chunk_id, bool) and chunk_id > 0
            for chunk_id in expected_chunk_ids
        ):
            raise ValueError(
                f"Evaluation item {index} has invalid relevant_chunk_ids."
            )
        if not expected_documents and not expected_chunk_ids:
            raise ValueError(
                f"Evaluation item {index} needs expected_documents."
            )

        category = item.get("category")
        normalized_category = (
            category.strip()
            if isinstance(category, str) and category.strip()
            else UNCATEGORIZED_CATEGORY
        )

        questions.append(
            {
                "id": item_id.strip(),
                "category": normalized_category,
                "question": question.strip(),
                "expected_documents": [document.strip() for document in expected_documents],
                "expected_terms": [term.strip() for term in expected_terms],
                "expected_chunk_ids": expected_chunk_ids,
                "notes": str(item.get("notes", "")).strip(),
            }
        )

    return questions


def load_insufficient_context_examples(path: str | Path) -> list[dict[str, str]]:
    """Load and validate non-answerable or clarification-needed eval examples."""
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Evaluation file does not exist: {file_path}")

    try:
        data = json.loads(file_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Evaluation file is not valid JSON: {file_path}") from exc

    if not isinstance(data, list) or not data:
        raise ValueError("Evaluation JSON must contain a non-empty list of examples.")

    examples: list[dict[str, str]] = []
    for index, item in enumerate(data, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Evaluation item {index} must be an object.")

        item_id = item.get("id", f"example_{index}")
        question = item.get("question")
        expected_behavior = item.get("expected_behavior")

        if not isinstance(item_id, str) or not item_id.strip():
            raise ValueError(f"Evaluation item {index} needs a non-empty id.")
        if not isinstance(question, str) or not question.strip():
            raise ValueError(f"Evaluation item {index} needs a non-empty question.")
        if expected_behavior not in INSUFFICIENT_CONTEXT_BEHAVIORS:
            valid = ", ".join(sorted(INSUFFICIENT_CONTEXT_BEHAVIORS))
            raise ValueError(
                f"Evaluation item {index} has invalid expected_behavior. "
                f"Valid values: {valid}."
            )

        examples.append(
            {
                "id": item_id.strip(),
                "question": question.strip(),
                "expected_behavior": str(expected_behavior).strip(),
                "notes": str(item.get("notes", "")).strip(),
            }
        )

    return examples


def parse_methods(methods: str | Iterable[str] | None) -> list[str]:
    """Normalize a comma-separated or iterable method selection."""
    if methods is None:
        return list(METHODS)

    if isinstance(methods, str):
        selected = [method.strip() for method in methods.split(",") if method.strip()]
    else:
        selected = [str(method).strip() for method in methods if str(method).strip()]

    if not selected:
        raise ValueError("At least one retrieval method must be selected.")

    unknown_methods = sorted(set(selected) - set(ALL_METHODS))
    if unknown_methods:
        valid_methods = ", ".join(ALL_METHODS)
        raise ValueError(
            f"Unknown retrieval method(s): {', '.join(unknown_methods)}. "
            f"Valid methods: {valid_methods}."
        )

    ordered_unique_methods = []
    for method in selected:
        if method not in ordered_unique_methods:
            ordered_unique_methods.append(method)
    return ordered_unique_methods


def ensure_embeddings_available() -> None:
    """Require complete chunk embedding coverage before semantic comparisons."""
    missing_chunks = list_chunks_missing_embeddings(EMBEDDING_MODEL)

    if missing_chunks:
        raise RuntimeError(
            "Embeddings are missing. Run python3 main.py embed-chunks first."
        )


def ensure_query_embeddings_available() -> None:
    """Require logged query embeddings before feedback-aware evaluation."""
    query_embeddings = list_query_embeddings(EMBEDDING_MODEL)

    if not query_embeddings:
        raise RuntimeError(
            "No query embeddings found. Run python3 main.py embed-queries"
        )


def _result_document_name(result: dict[str, Any]) -> str:
    return str(result.get("document_name", result.get("filename", "")))


def rank_first_hit(
    ranked_results: list[dict[str, Any]],
    expected_documents: Iterable[str],
    expected_chunk_ids: Iterable[int] | None = None,
) -> int | None:
    """Return the 1-based rank of the first expected document or chunk hit."""
    expected_document_set = set(expected_documents)
    expected_chunk_id_set = set(expected_chunk_ids or [])

    for rank, result in enumerate(ranked_results, start=1):
        document_hit = (
            bool(expected_document_set)
            and _result_document_name(result) in expected_document_set
        )
        chunk_hit = (
            bool(expected_chunk_id_set)
            and int(result.get("chunk_id", -1)) in expected_chunk_id_set
        )
        if document_hit or chunk_hit:
            return rank

    return None


def score_first_hit_rank(first_hit_rank: int | None) -> dict[str, float]:
    """Calculate top-k and reciprocal-rank metrics from one first-hit rank."""
    return {
        "top_1_accuracy": 1.0 if first_hit_rank == 1 else 0.0,
        "top_3_recall": 1.0
        if first_hit_rank is not None and first_hit_rank <= 3
        else 0.0,
        "top_5_recall": 1.0
        if first_hit_rank is not None and first_hit_rank <= 5
        else 0.0,
        "mrr": 1.0 / first_hit_rank if first_hit_rank is not None else 0.0,
    }


def expected_terms_hit(
    ranked_results: list[dict[str, Any]], expected_terms: Iterable[str]
) -> bool:
    """Return whether any expected term appears in retrieved text or previews."""
    terms = [term.lower() for term in expected_terms]
    if not terms:
        return False

    retrieved_text = " ".join(
        f"{result.get('preview', '')} {result.get('text', '')}".lower()
        for result in ranked_results
    )
    return any(term in retrieved_text for term in terms)


def summarize_result(result: dict[str, Any]) -> str:
    """Format one retrieved result as document#chunk for compact reports."""
    document_name = _result_document_name(result) or "unknown"
    chunk_index = result.get("chunk_index", "?")
    return f"{document_name}#{chunk_index}"


def calculate_metrics(per_question: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate retrieval metrics from scored per-question results."""
    if not per_question:
        raise ValueError("At least one scored evaluation question is required.")

    totals = {
        "top_1_accuracy": 0.0,
        "top_3_recall": 0.0,
        "top_5_recall": 0.0,
        "mrr": 0.0,
    }
    expected_terms_count = 0
    expected_terms_hits = 0

    for result in per_question:
        scores = score_first_hit_rank(result.get("first_hit_rank"))
        for metric, value in scores.items():
            totals[metric] += value

        if result.get("expected_terms"):
            expected_terms_count += 1
            expected_terms_hits += 1 if result.get("expected_terms_hit") else 0

    question_count = len(per_question)
    metrics: dict[str, Any] = {
        "total_questions": question_count,
        "top_1_accuracy": totals["top_1_accuracy"] / question_count,
        "top_3_recall": totals["top_3_recall"] / question_count,
        "top_5_recall": totals["top_5_recall"] / question_count,
        "mrr": totals["mrr"] / question_count,
    }
    if expected_terms_count:
        metrics["expected_terms_hit_rate"] = (
            expected_terms_hits / expected_terms_count
        )
    return metrics


def calculate_category_metrics(
    per_question: list[dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Calculate retrieval metrics for each evaluation-question category."""
    questions_by_category: dict[str, list[dict[str, Any]]] = {}
    for result in per_question:
        category = result.get("category", UNCATEGORIZED_CATEGORY)
        normalized_category = (
            category.strip()
            if isinstance(category, str) and category.strip()
            else UNCATEGORIZED_CATEGORY
        )
        questions_by_category.setdefault(normalized_category, []).append(result)

    return {
        category: calculate_metrics(category_questions)
        for category, category_questions in sorted(questions_by_category.items())
    }


def calculate_method_metrics(
    questions: list[dict[str, Any]],
    ranked_results_by_question_id: dict[str, list[dict[str, Any]]],
    top_k: int = 5,
) -> dict[str, Any]:
    """Calculate aggregate and category retrieval metrics with failures."""
    if not questions:
        raise ValueError("At least one evaluation question is required.")
    if top_k < 5:
        raise ValueError("top_k must be at least 5 to calculate top_5_recall.")

    failures = []
    per_question = []

    for item in questions:
        question_id = str(item["id"])
        ranked_results = ranked_results_by_question_id.get(question_id, [])[:top_k]
        first_hit_rank = rank_first_hit(
            ranked_results,
            item.get("expected_documents", []),
            item.get("expected_chunk_ids", []),
        )
        term_hit = None
        if item.get("expected_terms"):
            term_hit = expected_terms_hit(ranked_results, item["expected_terms"])

        detail = {
            "id": question_id,
            "category": item.get("category", UNCATEGORIZED_CATEGORY),
            "question": item["question"],
            "expected_documents": item.get("expected_documents", []),
            "expected_chunk_ids": item.get("expected_chunk_ids", []),
            "expected_terms": item.get("expected_terms", []),
            "expected_terms_hit": term_hit,
            "top_results": [summarize_result(result) for result in ranked_results],
            "first_hit_rank": first_hit_rank,
        }
        per_question.append(detail)

        if first_hit_rank != 1:
            failures.append(detail)

    metrics = calculate_metrics(per_question)
    metrics["category_metrics"] = calculate_category_metrics(per_question)
    metrics["failures"] = failures
    metrics["per_question"] = per_question
    return metrics


def format_failure_report(failures: list[dict[str, Any]]) -> str:
    """Render compact, human-readable failure details."""
    if not failures:
        return "Failures: none"

    lines = ["Failures:"]
    for failure in failures:
        expected_documents = failure.get("expected_documents", [])
        expected_chunk_ids = failure.get("expected_chunk_ids", [])
        if expected_documents:
            expected = ", ".join(str(document) for document in expected_documents)
        else:
            expected = "chunk " + ", ".join(str(chunk_id) for chunk_id in expected_chunk_ids)

        top_results = ", ".join(failure.get("top_results", [])) or "none"
        first_hit_rank = failure.get("first_hit_rank")
        rank_text = str(first_hit_rank) if first_hit_rank is not None else "missed"

        lines.extend(
            [
                f"- {failure['id']}",
                f"  question: {failure['question']}",
                f"  expected: {expected}",
                f"  top results: {top_results}",
                f"  first hit rank: {rank_text}",
            ]
        )
        if failure.get("expected_terms"):
            term_text = "yes" if failure.get("expected_terms_hit") else "no"
            lines.append(f"  expected terms found: {term_text}")

    return "\n".join(lines)


def format_category_report(category_metrics: dict[str, dict[str, Any]]) -> str:
    """Render category-level retrieval metrics for the command-line report."""
    if not category_metrics:
        return "By Category:\n  none"

    lines = ["By Category:"]
    for category, metrics in sorted(category_metrics.items()):
        lines.extend(
            [
                f"{category}:",
                f"  Questions: {int(metrics['total_questions'])}",
                f"  Top-1 accuracy: {float(metrics['top_1_accuracy']):.2f}",
                f"  Top-3 recall: {float(metrics['top_3_recall']):.2f}",
                f"  Top-5 recall: {float(metrics['top_5_recall']):.2f}",
                f"  MRR: {float(metrics['mrr']):.2f}",
            ]
        )
        if "expected_terms_hit_rate" in metrics:
            lines.append(
                "  Expected-term hit rate: "
                f"{float(metrics['expected_terms_hit_rate']):.2f}"
            )

    return "\n".join(lines)


def _run_method(
    method: str,
    question: str,
    top_k: int,
    alpha: float,
    candidate_k: int,
    similarity_threshold: float,
    gamma: float,
) -> list[dict[str, Any]]:
    if method == "keyword":
        return keyword_search(question, limit=top_k)["results"]
    if method == "semantic":
        return semantic_chunk_search(question, limit=top_k)["results"]
    if method == "hybrid":
        return hybrid_chunk_search(question, alpha=alpha, limit=top_k)["results"]
    if method == FEEDBACK_AWARE_METHOD:
        return feedback_chunk_search(
            question,
            top_k=top_k,
            candidate_k=candidate_k,
            alpha=alpha,
            similarity_threshold=similarity_threshold,
            gamma=gamma,
        )["results"]
    raise ValueError(f"Unknown retrieval method: {method}")


def evaluate_retrieval(
    evaluation_path: str | Path,
    alpha: float = 0.5,
    top_k: int = 5,
    methods: str | Iterable[str] | None = None,
    include_feedback: bool = False,
    candidate_k: int = 20,
    similarity_threshold: float = 0.65,
    gamma: float = 0.20,
    verbose: bool = False,
) -> dict[str, Any]:
    """Compare retrieval methods against hand-labeled evaluation questions."""
    if not 0.0 <= alpha <= 1.0:
        raise ValueError("alpha must be between 0.0 and 1.0.")
    if top_k < 5:
        raise ValueError("top_k must be at least 5 to calculate top_5_recall.")
    if candidate_k < top_k:
        raise ValueError("candidate_k must be greater than or equal to top_k.")
    if not 0.0 <= similarity_threshold <= 1.0:
        raise ValueError("similarity_threshold must be between 0.0 and 1.0.")
    if gamma < 0:
        raise ValueError("gamma must be greater than or equal to 0.")

    selected_methods = parse_methods(methods)
    if include_feedback and FEEDBACK_AWARE_METHOD not in selected_methods:
        selected_methods.append(FEEDBACK_AWARE_METHOD)

    questions = load_evaluation_questions(evaluation_path)
    chunks = list_all_chunks()
    if not chunks:
        raise ValueError("No chunks found. Run: python3 main.py ingest notes/")

    available_chunk_ids = {int(chunk["id"]) for chunk in chunks}
    for index, question in enumerate(questions, start=1):
        unknown_chunk_ids = set(question.get("expected_chunk_ids", [])) - available_chunk_ids
        if unknown_chunk_ids:
            unknown_ids = ", ".join(str(chunk_id) for chunk_id in sorted(unknown_chunk_ids))
            raise ValueError(
                f"Evaluation item {index} refers to unknown chunk IDs: {unknown_ids}."
            )

    if set(selected_methods) & EMBEDDING_REQUIRED_METHODS:
        ensure_embeddings_available()
    if FEEDBACK_AWARE_METHOD in selected_methods:
        ensure_query_embeddings_available()

    report: dict[str, Any] = {
        "question_count": len(questions),
        "methods": selected_methods,
        "alpha": alpha,
        "top_k": top_k,
        "include_feedback": FEEDBACK_AWARE_METHOD in selected_methods,
        "verbose": verbose,
    }

    for method in selected_methods:
        ranked_results_by_question_id = {
            item["id"]: _run_method(
                method,
                str(item["question"]),
                top_k,
                alpha,
                candidate_k,
                similarity_threshold,
                gamma,
            )
            for item in questions
        }
        method_metrics = calculate_method_metrics(
            questions,
            ranked_results_by_question_id,
            top_k=top_k,
        )
        if not verbose:
            method_metrics.pop("per_question", None)
        report[method] = method_metrics

    return report

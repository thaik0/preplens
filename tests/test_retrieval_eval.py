import json
from pathlib import Path

import pytest

from src.evaluation.retrieval_eval import (
    calculate_method_metrics,
    format_failure_report,
    load_insufficient_context_examples,
    load_evaluation_questions,
    rank_first_hit,
    score_first_hit_rank,
)


def test_load_evaluation_questions_accepts_document_expectations(
    tmp_path: Path,
) -> None:
    eval_path = tmp_path / "retrieval_questions.json"
    eval_path.write_text(
        json.dumps(
            [
                {
                    "id": "graphs_dfs",
                    "question": "how do I run dfs?",
                    "expected_documents": ["basic-graphs.md"],
                    "expected_terms": ["dfs", "visited"],
                    "notes": "Small hand-labeled example.",
                }
            ]
        ),
        encoding="utf-8",
    )

    questions = load_evaluation_questions(eval_path)

    assert questions == [
        {
            "id": "graphs_dfs",
            "question": "how do I run dfs?",
            "expected_documents": ["basic-graphs.md"],
            "expected_terms": ["dfs", "visited"],
            "expected_chunk_ids": [],
            "notes": "Small hand-labeled example.",
        }
    ]


def test_load_evaluation_questions_rejects_items_without_expected_documents(
    tmp_path: Path,
) -> None:
    eval_path = tmp_path / "bad_retrieval_questions.json"
    eval_path.write_text(
        json.dumps([{"id": "missing_docs", "question": "what should happen?"}]),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="expected_documents"):
        load_evaluation_questions(eval_path)


def test_load_insufficient_context_examples_accepts_expected_behaviors(
    tmp_path: Path,
) -> None:
    eval_path = tmp_path / "insufficient_context.json"
    eval_path.write_text(
        json.dumps(
            [
                {
                    "id": "vague_help",
                    "question": "help",
                    "expected_behavior": "insufficient_context",
                    "notes": "No concrete topic.",
                },
                {
                    "id": "topic_dp",
                    "question": "DP is impossible",
                    "expected_behavior": "needs_clarification",
                },
            ]
        ),
        encoding="utf-8",
    )

    examples = load_insufficient_context_examples(eval_path)

    assert examples == [
        {
            "id": "vague_help",
            "question": "help",
            "expected_behavior": "insufficient_context",
            "notes": "No concrete topic.",
        },
        {
            "id": "topic_dp",
            "question": "DP is impossible",
            "expected_behavior": "needs_clarification",
            "notes": "",
        },
    ]


def test_load_insufficient_context_examples_rejects_unknown_behavior(
    tmp_path: Path,
) -> None:
    eval_path = tmp_path / "bad_insufficient_context.json"
    eval_path.write_text(
        json.dumps(
            [
                {
                    "id": "bad",
                    "question": "help",
                    "expected_behavior": "answer_from_sources",
                }
            ]
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="expected_behavior"):
        load_insufficient_context_examples(eval_path)


def test_rank_first_hit_uses_expected_document_names() -> None:
    ranked_results = [
        {"document_name": "linked_lists.md", "chunk_index": 0},
        {"document_name": "basic-graphs.md", "chunk_index": 2},
    ]

    assert rank_first_hit(ranked_results, ["basic-graphs.md"]) == 2
    assert rank_first_hit(ranked_results, ["dynamic_programming.md"]) is None


def test_score_first_hit_rank_calculates_mrr() -> None:
    assert score_first_hit_rank(4) == {
        "top_1_accuracy": 0.0,
        "top_3_recall": 0.0,
        "top_5_recall": 1.0,
        "mrr": 0.25,
    }
    assert score_first_hit_rank(None)["mrr"] == 0.0


def test_calculate_method_metrics_for_known_fake_rankings() -> None:
    questions = [
        {
            "id": "q1",
            "question": "find dfs",
            "expected_documents": ["basic-graphs.md"],
            "expected_terms": ["dfs"],
            "expected_chunk_ids": [],
        },
        {
            "id": "q2",
            "question": "find dp",
            "expected_documents": ["dynamic_programming.md"],
            "expected_terms": ["state"],
            "expected_chunk_ids": [],
        },
    ]
    ranked_results = {
        "q1": [
            {
                "document_name": "basic-graphs.md",
                "chunk_index": 1,
                "text": "DFS uses visited nodes.",
            }
        ],
        "q2": [
            {"document_name": "linked_lists.md", "chunk_index": 0, "text": "cycle"},
            {
                "document_name": "dynamic_programming.md",
                "chunk_index": 0,
                "text": "state transition",
            },
        ],
    }

    metrics = calculate_method_metrics(questions, ranked_results)

    assert metrics["total_questions"] == 2
    assert metrics["top_1_accuracy"] == 0.5
    assert metrics["top_3_recall"] == 1.0
    assert metrics["top_5_recall"] == 1.0
    assert metrics["mrr"] == 0.75
    assert metrics["expected_terms_hit_rate"] == 1.0
    assert metrics["failures"][0]["id"] == "q2"
    assert metrics["failures"][0]["first_hit_rank"] == 2


def test_format_failure_report_is_compact_and_readable() -> None:
    report = format_failure_report(
        [
            {
                "id": "graphs_topological_sort",
                "question": "what handles prerequisites?",
                "expected_documents": ["advanced-graphs.md"],
                "expected_chunk_ids": [],
                "expected_terms": ["topological"],
                "expected_terms_hit": False,
                "top_results": [
                    "basic-graphs.md#0",
                    "dynamic_programming.md#4",
                    "advanced-graphs.md#7",
                ],
                "first_hit_rank": 3,
            }
        ]
    )

    assert "- graphs_topological_sort" in report
    assert "expected: advanced-graphs.md" in report
    assert (
        "top results: basic-graphs.md#0, dynamic_programming.md#4, "
        "advanced-graphs.md#7"
    ) in report
    assert "first hit rank: 3" in report
    assert "expected terms found: no" in report

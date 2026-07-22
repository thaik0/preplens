# Retrieval Evaluation Summary

## Evaluation Setup

This review uses `eval/retrieval_questions.sample.json`, a 199-question hand-authored retrieval set for the included study notes. The final keyword baseline was run with the repository's deterministic query normalization, existing character-based chunking, `top_k=5`, and `alpha=0.5` (alpha is not used by keyword retrieval). No retrieval, normalization, chunking, or dataset changes were made for this review.

The manual review below covers 18 representative keyword-evaluation samples: all nine linked-list top-1 failures, seven arrays/hashing top-1 failures, and two basic-graphs misses. The likely-cause labels are human judgments based on the source note, question wording, and returned results; they are not automated classifier outputs and should not be read as causal proof.

## Keyword Baseline

| Metric | Result |
|---|---:|
| Top-1 accuracy | 0.77 |
| Top-3 recall | 0.87 |
| Top-5 recall | 0.91 |
| MRR | 0.83 |
| Expected-term hit rate | 0.93 |
| Top-1 failures | 46 / 199 (23.1%) |

## Category-Level Observations

| Category | Questions | Top-1 accuracy | Top-5 recall | Top-1 failures |
|---|---:|---:|---:|---:|
| linked_lists | 20 | 0.55 | 0.75 | 9 / 20 (45.0%) |
| arrays_hashing | 20 | 0.65 | 0.90 | 7 / 20 (35.0%) |
| backtracking | 8 | 0.75 | 1.00 | 2 / 8 (25.0%) |
| basic_graphs | 26 | 0.77 | 0.92 | 6 / 26 (23.1%) |

- Linked lists is the weakest category both at rank one and within the top five. Its source is a very short note containing a single chunk, so it has little lexical coverage for natural-language variants such as “runner” or “center node.”
- Arrays/hashing usually reaches the expected document by rank five, which points more often to ranking competition than wholesale corpus absence. Heap, bucket, checklist, and generic Python terms occur in several notes.
- Basic graphs has a moderate aggregate rate, but two natural-language phrasing examples missed the expected document completely even though the note contains the underlying concepts. This is worth recording without changing normalization in this wrap-up.
- Backtracking has a higher failure rate than the broader categories but only eight questions, so its perfect top-5 recall is more informative here than a strong claim from its small sample.

## Failure-Flag Summary

The deterministic flags overlap; their counts do not sum to the number of top-1 failures.

| Deterministic flag | Count | Rate |
|---|---:|---:|
| expected_document_not_retrieved | 18 | 9.0% |
| expected_document_below_top1 | 28 | 14.1% |
| expected_terms_missing | 14 | 7.0% |
| ambiguous_multiple_expected_documents | 12 | 6.0% |
| missing_or_invalid_expectation | 0 | 0.0% |

The split of 18 expected-document misses and 28 expected documents below rank one is the key diagnostic: the former indicates a top-five coverage issue, while the latter is a ranking issue under this benchmark.

## Reviewed Failures

| question_id | category | abbreviated question | expected document | top retrieved document | deterministic failure flags | human-reviewed likely cause | brief note |
|---|---|---|---|---|---|---|---|
| linked_lists_two_speed_loop | linked_lists | Why does the two-speed trick reveal a loop? | linked_lists.md | two-pointers-notes.md | expected_document_not_retrieved; expected_terms_missing | source_note_too_short | The single small source chunk names cycles but offers little lexical coverage for “two-speed” and “loop.” |
| linked_lists_middle_without_length | linked_lists | Find the center without measuring the list? | linked_lists.md | basic-graphs.md | expected_document_not_retrieved; expected_terms_missing | source_note_too_short | The note says “middle,” but not “center,” “length,” or this phrasing. |
| linked_lists_compare_two_halves | linked_lists | Split a list to compare front and back halves? | linked_lists.md | sliding-window-notes.md | expected_document_below_top1 | competing_document_keyword_overlap | The expected chunk is second; generic “front/back” wording creates competition. |
| linked_lists_fast_next_bug | linked_lists | Guard before advancing a runner twice? | linked_lists.md | two-pointers-notes.md | expected_document_not_retrieved; expected_terms_missing | source_note_missing_terminology | The source uses `fast` and `fast.next`, not “runner pointer” or “two nodes.” |
| linked_lists_runner_mental_model | linked_lists | Mental model for the runner technique? | linked_lists.md | dynamic_programming.md | expected_document_not_retrieved; expected_terms_missing | source_note_missing_terminology | “Runner technique” is absent from the short source note. |
| linked_lists_middle_or_cycle_same_pattern | linked_lists | Why do middle and cycle use the same setup? | linked_lists.md | advanced-graphs.md | expected_document_not_retrieved; expected_terms_missing | source_note_too_short | The note lists both uses, but has too little supporting terminology for the paraphrase. |
| linked_lists_pointer_guard_before_loop | linked_lists | What guard precedes advancing fast twice? | linked_lists.md | dynamic_programming.md | expected_document_below_top1 | ranking_issue | The expected source is rank three and directly contains the guard; broad `loop` and `fast` terms outrank it. |
| linked_lists_loop_not_array_window | linked_lists | Linked-list loop, not an array window—what pattern? | linked_lists.md | sliding-window-notes.md | expected_document_below_top1 | competing_document_keyword_overlap | “Array window” pulls a sliding-window chunk ahead of the explicit linked-list intent. |
| linked_lists_when_not_to_count_length | linked_lists | Avoid length counting; use two moving pointers? | linked_lists.md | two-pointers-notes.md | expected_document_below_top1 | competing_document_keyword_overlap | The closely related two-pointers note contains stronger direct terminology. |
| arrays_hashing_fast_lookup_trigger | arrays_hashing | When replace repeated search with set/map lookup? | arrays-hashing-notes.md | dynamic_programming.md | expected_document_below_top1 | ranking_issue | Expected arrays chunks are ranks two and three; the prompt is generic rather than source-specific. |
| arrays_hashing_top_k_bucket | arrays_hashing | When use a bucket instead of a heap for top frequencies? | arrays-hashing-notes.md | advanced-graphs.md | expected_document_below_top1 | competing_document_keyword_overlap | “Heap” and frequency buckets also occur in advanced-graphs and greedy notes. |
| arrays_hashing_sudoku_box_math | arrays_hashing | What do `r` divided by 3 and `c` divided by 3 mean in Sudoku? | arrays-hashing-notes.md | dynamic_programming.md | expected_document_not_retrieved; expected_terms_missing | source_note_missing_terminology | The source uses integer-division syntax (`//`) and “box,” while the question says “divided by.” |
| arrays_hashing_sorting_vs_lookup | arrays_hashing | When is hashing better than sorting for lookup? | arrays-hashing-notes.md | binary-search-notes.md | expected_document_not_retrieved | source_note_missing_terminology | The source explains repeated search versus set membership, but does not make the sort-versus-lookup contrast. |
| arrays_hashing_items_iteration | arrays_hashing | How do I get dictionary keys and values together? | arrays-hashing-notes.md | sliding-window-notes.md | expected_document_below_top1 | ranking_issue | The `.items()` guidance exists in an expected chunk, but it is ranked fourth. |
| arrays_hashing_frustrated_counts | arrays_hashing | What signals an array problem is about counts? | arrays-hashing-notes.md | dynamic_programming.md | expected_document_below_top1 | ranking_issue | Count/frequency guidance is present in the expected note, but generic words lead the ranking. |
| arrays_hashing_checklist | arrays_hashing | What arrays/hashing checklist should I use? | arrays-hashing-notes.md | sliding-window-notes.md | expected_document_below_top1 | competing_document_keyword_overlap | Other notes contain checklists and broad pattern tables; the expected note is fourth. |
| basic_graphs_visited_set_reason | basic_graphs | Why remember nodes I already walked through? | basic-graphs.md | sliding-window-notes.md | expected_document_not_retrieved | query_normalization_mismatch | The note uses `visited`; the natural-language “walked through” wording receives no equivalent deterministic expansion. |
| basic_graphs_max_area_region | basic_graphs | What changes when I need the biggest land blob? | basic-graphs.md | sliding-window-notes.md | expected_document_not_retrieved | query_normalization_mismatch | The source says “Max Area of Island”; “land blob” does not connect to its terminology under the current normalizer. |

## Keyword, Semantic, and Hybrid Comparison

`OPENAI_API_KEY` was not available in the final-review environment. Semantic and hybrid evaluation was therefore not run, and no semantic or hybrid results are claimed here. The keyword baseline above is preserved as the only measured final result.

After setting a valid key and embedding the currently ingested corpus, run the following locally:

```bash
export OPENAI_API_KEY="your_api_key"
python3 main.py embed-chunks
python3 main.py eval-retrieval eval/retrieval_questions.sample.json \
  --methods keyword,semantic,hybrid \
  --top-k 5 \
  --alpha 0.5 \
  --failure-limit 5
```

Until that command runs against the same corpus, there is insufficient evidence to say whether semantic retrieval improves natural-language questions, whether hybrid improves linked-list or arrays/hashing performance, or whether keyword remains better for exact technical terminology.

## Key Conclusions

- The keyword baseline is a credible project-specific starting point, but its top-1 aggregate hides pronounced linked-list and arrays/hashing weaknesses.
- Ranking failures and top-five misses should be treated differently: 28 expected documents are below first, while 18 are absent from the returned five.
- The manual review points most often to thin source coverage, terminology gaps, and keyword overlap across related study notes—not to a single demonstrated retrieval defect.
- The current evidence supports retaining the measured baseline and documenting future comparison work, not making a categorical retrieval-method claim.

## Limitations

- The benchmark is hand-authored for this corpus and is not a public standardized benchmark.
- Manual likely-cause labels are qualitative review notes, not ground truth or a learned classifier.
- This review intentionally did not alter retrieval, normalization, chunking, hybrid weighting, or evaluation labels.
- Semantic and hybrid comparison requires a valid OpenAI key and complete stored embeddings, which were unavailable in this environment.
- Source-note quality and terminology constrain both retrieval and the quality of any grounded answer.

# Answer eval over 3 runs — heldout

Queries `eval/answer_queries_heldout.yaml`; runs `run1_heldout`, `run2_heldout`, `run3_heldout`. Same settings each run; differences are model sampling noise.

## local-ollama

| metric | run 1 | run 2 | run 3 | mean | range |
|---|---|---|---|---|---|
| in_scope_answered / 15 | 15 | 15 | 15 | 15 | 15–15 |
| in_scope_right_pest_cited / 15 | 15 | 15 | 15 | 15 | 15–15 |
| in_scope_expected_category / 12 | 11 | 11 | 11 | 11 | 11–11 |
| out_of_scope_declined / 8 | 8 | 8 | 8 | 8 | 8–8 |
| steps_kept | 58 | 60 | 66 | 61.333 | 58–66 |
| latency_median_s | 3.9 | 4.0 | 3.9 | 3.933 | 3.9–4.0 |
| supported_rate | 0.769 | 0.768 | 0.855 | 0.797 | 0.768–0.855 |
| partial | 12 | 12 | 9 | 11 | 9–12 |
| unsupported | 0 | 1 | 0 | 0.333 | 0–1 |

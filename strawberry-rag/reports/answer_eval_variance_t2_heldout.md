# Answer eval over 3 runs — t2_heldout

Queries `eval/answer_queries_heldout.yaml`; runs `t2run1_heldout`, `t2run2_heldout`, `t2run3_heldout`. Same settings each run; differences are model sampling noise.

## local-ollama

| metric | run 1 | run 2 | run 3 | mean | range |
|---|---|---|---|---|---|
| in_scope_answered / 15 | 14 | 14 | 14 | 14 | 14–14 |
| in_scope_right_pest_cited / 15 | 14 | 14 | 14 | 14 | 14–14 |
| in_scope_expected_category / 11 | 10 | 10 | 10 | 10 | 10–10 |
| out_of_scope_declined / 8 | 8 | 8 | 8 | 8 | 8–8 |
| steps_kept | 62 | 62 | 57 | 60.333 | 57–62 |
| latency_median_s | 3.6 | 2.8 | 1.8 | 2.733 | 1.8–3.6 |
| supported_rate | 0.714 | 0.816 | 0.765 | 0.765 | 0.714–0.816 |
| partial | 14 | 8 | 11 | 11 | 8–14 |
| unsupported | 2 | 1 | 1 | 1.333 | 1–2 |

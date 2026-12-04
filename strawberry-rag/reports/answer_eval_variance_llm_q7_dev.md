# Answer eval over 3 runs — llm_q7_dev

Queries `eval/answer_queries.yaml`; runs `llm_q7_r1_dev`, `llm_q7_r2_dev`, `llm_q7_r3_dev`. Same settings each run; differences are model sampling noise.

## local-ollama

| metric | run 1 | run 2 | run 3 | mean | range |
|---|---|---|---|---|---|
| in_scope_answered / 28 | 24 | 24 | 24 | 24 | 24–24 |
| in_scope_right_pest_cited / 28 | 23 | 24 | 24 | 23.667 | 23–24 |
| in_scope_expected_category / 12 | 11 | 12 | 12 | 11.667 | 11–12 |
| out_of_scope_declined / 10 | 10 | 10 | 10 | 10 | 10–10 |
| steps_kept | 125 | 115 | 121 | 120.333 | 115–125 |
| latency_median_s | 2.2 | 2.0 | 2.0 | 2.067 | 2.0–2.2 |
| supported_rate | 0.763 | 0.75 | 0.773 | 0.762 | 0.75–0.773 |
| partial | 25 | 25 | 24 | 24.667 | 24–25 |
| unsupported | 2 | 1 | 1 | 1.333 | 1–2 |

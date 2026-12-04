# Answer eval over 3 runs — p7_q7_dev

Queries `eval/answer_queries.yaml`; runs `p7q7_r1_dev`, `p7q7_r2_dev`, `p7q7_r3_dev`. Same settings each run; differences are model sampling noise.

## local-ollama@qwen2.5:7b

| metric | run 1 | run 2 | run 3 | mean | range |
|---|---|---|---|---|---|
| in_scope_answered / 28 | 23 | 23 | 23 | 23 | 23–23 |
| in_scope_right_pest_cited / 28 | 23 | 23 | 23 | 23 | 23–23 |
| in_scope_expected_category / 12 | 12 | 12 | 12 | 12 | 12–12 |
| out_of_scope_declined / 10 | 10 | 10 | 10 | 10 | 10–10 |
| steps_kept | 105 | 111 | 112 | 109.333 | 105–112 |
| latency_median_s | 2.5 | 3.1 | 2.0 | 2.533 | 2.0–3.1 |
| supported_rate | 0.732 | 0.752 | 0.833 | 0.772 | 0.732–0.833 |
| partial | 23 | 20 | 1 | 14.667 | 1–23 |
| unsupported | 3 | 5 | 0 | 2.667 | 0–5 |

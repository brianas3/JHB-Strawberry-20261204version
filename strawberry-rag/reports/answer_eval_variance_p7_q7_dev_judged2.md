# Answer eval over 2 runs — p7_q7_dev_judged2

Queries `eval/answer_queries.yaml`; runs `p7q7_r1_dev_rejudge`, `p7q7_r2_dev`. Same settings each run; differences are model sampling noise.

## local-ollama@qwen2.5:7b

| metric | run 1 | run 2 | mean | range |
|---|---|---|---|---|
| in_scope_answered / 28 | 23 | 23 | 23 | 23–23 |
| in_scope_right_pest_cited / 28 | 23 | 23 | 23 | 23–23 |
| in_scope_expected_category / 12 | 12 | 12 | 12 | 12–12 |
| out_of_scope_declined / 10 | 10 | 10 | 10 | 10–10 |
| steps_kept | 105 | 111 | 108 | 105–111 |
| latency_median_s | 2.5 | 3.1 | 2.8 | 2.5–3.1 |
| supported_rate | 0.742 | 0.752 | 0.747 | 0.742–0.752 |
| partial | 22 | 20 | 21 | 20–22 |
| unsupported | 3 | 5 | 4 | 3–5 |

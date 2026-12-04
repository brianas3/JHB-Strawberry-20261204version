# Answer eval over 3 runs — v6_q7_dev

Queries `eval/answer_queries.yaml`; runs `v6_q7_r1_dev`, `v6_q7_r2_dev`, `v6_q7_r3_dev`. Same settings each run; differences are model sampling noise.

## local-ollama

| metric | run 1 | run 2 | run 3 | mean | range |
|---|---|---|---|---|---|
| in_scope_answered / 28 | 23 | 23 | 23 | 23 | 23–23 |
| in_scope_right_pest_cited / 28 | 23 | 23 | 23 | 23 | 23–23 |
| in_scope_expected_category / 11 | 11 | 11 | 11 | 11 | 11–11 |
| out_of_scope_declined / 10 | 10 | 10 | 10 | 10 | 10–10 |
| steps_kept | 117 | 119 | 117 | 117.667 | 117–119 |
| latency_median_s | 8.6 | 4.9 | 8.2 | 7.233 | 4.9–8.6 |
| supported_rate | 0.708 | 0.731 | 0.729 | 0.723 | 0.708–0.731 |
| partial | 28 | 26 | 27 | 27 | 26–28 |
| unsupported | 3 | 3 | 2 | 2.667 | 2–3 |

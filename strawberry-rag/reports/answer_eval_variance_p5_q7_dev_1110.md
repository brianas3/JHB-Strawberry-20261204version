# Answer eval over 3 runs — p5_q7_dev_1110

Queries `eval/answer_queries.yaml`; runs `p5q7_r1_dev`, `p5q7_r2_dev`, `p5q7_r3_dev`. Same settings each run; differences are model sampling noise.

## local-ollama@qwen2.5:7b

| metric | run 1 | run 2 | run 3 | mean | range |
|---|---|---|---|---|---|
| in_scope_answered / 28 | 24 | 23 | 24 | 23.667 | 23–24 |
| in_scope_right_pest_cited / 28 | 24 | 23 | 24 | 23.667 | 23–24 |
| in_scope_expected_category / 12 | 12 | 11 | 12 | 11.667 | 11–12 |
| out_of_scope_declined / 10 | 10 | 10 | 10 | 10 | 10–10 |
| steps_kept | 122 | 123 | 120 | 121.667 | 120–123 |
| latency_median_s | 2.1 | 2.1 | 2.2 | 2.133 | 2.1–2.2 |
| supported_rate | 0.793 | 0.739 | 0.773 | 0.768 | 0.739–0.793 |
| partial | 21 | 26 | 21 | 22.667 | 21–26 |
| unsupported | 2 | 3 | 4 | 3 | 2–4 |

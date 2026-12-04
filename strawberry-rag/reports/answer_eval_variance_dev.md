# Answer eval over 3 runs — dev

Queries `eval/answer_queries.yaml`; runs `run1_dev`, `run2_dev`, `run3_dev`. Same settings each run; differences are model sampling noise.

## local-ollama

| metric | run 1 | run 2 | run 3 | mean | range |
|---|---|---|---|---|---|
| in_scope_answered / 20 | 20 | 20 | 20 | 20 | 20–20 |
| in_scope_right_pest_cited / 20 | 20 | 20 | 20 | 20 | 20–20 |
| in_scope_expected_category / 10 | 10 | 10 | 10 | 10 | 10–10 |
| out_of_scope_declined / 10 | 10 | 10 | 10 | 10 | 10–10 |
| steps_kept | 110 | 103 | 105 | 106 | 103–110 |
| latency_median_s | 4.8 | 4.2 | 4.5 | 4.5 | 4.2–4.8 |
| supported_rate | 0.763 | 0.75 | 0.759 | 0.757 | 0.75–0.763 |
| partial | 20 | 21 | 20 | 20.333 | 20–21 |
| unsupported | 2 | 0 | 1 | 1 | 0–2 |

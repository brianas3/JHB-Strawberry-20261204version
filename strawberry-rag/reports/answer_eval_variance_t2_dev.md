# Answer eval over 3 runs — t2_dev

Queries `eval/answer_queries.yaml`; runs `t2run1_dev`, `t2run2_dev`, `t2run3_dev`. Same settings each run; differences are model sampling noise.

## local-ollama

| metric | run 1 | run 2 | run 3 | mean | range |
|---|---|---|---|---|---|
| in_scope_answered / 20 | 19 | 19 | 19 | 19 | 19–19 |
| in_scope_right_pest_cited / 20 | 19 | 19 | 19 | 19 | 19–19 |
| in_scope_expected_category / 10 | 10 | 10 | 10 | 10 | 10–10 |
| out_of_scope_declined / 10 | 10 | 10 | 10 | 10 | 10–10 |
| steps_kept | 94 | 91 | 91 | 92 | 91–94 |
| latency_median_s | 4.1 | 3.6 | 2.3 | 3.333 | 2.3–4.1 |
| supported_rate | 0.75 | 0.765 | 0.797 | 0.771 | 0.75–0.797 |
| partial | 19 | 20 | 16 | 18.333 | 16–20 |
| unsupported | 2 | 0 | 0 | 0.667 | 0–2 |

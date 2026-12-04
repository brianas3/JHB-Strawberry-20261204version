# Answer eval over 3 runs — llm_q14_dev

Queries `eval/answer_queries.yaml`; runs `llm_q14_r1_dev`, `llm_q14_r2_dev`, `llm_q14_r3_dev`. Same settings each run; differences are model sampling noise.

## local-ollama@qwen2.5:14b

| metric | run 1 | run 2 | run 3 | mean | range |
|---|---|---|---|---|---|
| in_scope_answered / 28 | 28 | 28 | 28 | 28 | 28–28 |
| in_scope_right_pest_cited / 28 | 27 | 27 | 27 | 27 | 27–27 |
| in_scope_expected_category / 13 | 13 | 13 | 13 | 13 | 13–13 |
| out_of_scope_declined / 10 | 10 | 10 | 10 | 10 | 10–10 |
| steps_kept | 118 | 112 | 113 | 114.333 | 112–118 |
| latency_median_s | 3.7 | 3.6 | 3.7 | 3.667 | 3.6–3.7 |
| supported_rate | 0.721 | 0.701 | 0.725 | 0.716 | 0.701–0.725 |
| partial | 28 | 29 | 27 | 28 | 27–29 |
| unsupported | 3 | 3 | 1 | 2.333 | 1–3 |

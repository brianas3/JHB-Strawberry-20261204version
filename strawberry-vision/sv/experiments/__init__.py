"""Experiments that failed their gates and are kept for the paper and for a rerun on field photos (PLAN #16, #18).

Nothing here is imported by the live service: `sv.predict` imports `experiments.multicrop` only for a model card
that carries a `multicrop` rule, and `sv multicrop … apply` writes one only if the rule's report passed.

* `multicrop`: multi-crop fallback (`python -m sv multicrop RUN collect|collect-features|select|report|apply`);
* `croprej`: crop-level rejectors for that fallback (`python -m sv croprej RUN`).
"""

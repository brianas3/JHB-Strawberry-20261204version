# JH Biotech product table (`jh_products.yaml`): guide for Ben

This table is the fourth part of every answer: "JH Biotech products verified for this pest". Code reads it and shows the entries for the diagnosed pest group exactly as written. **The LLM never chooses, edits or invents products.**

JH's product folder (received 2026-11-06) and what each label says per pest group are studied in [`JH_CATALOG.md`](JH_CATALOG.md); the label files are in `data/jh/labels/`.

It is empty on purpose until real, reviewed entries exist. Until then every answer says "JH Biotech product recommendations are pending JH review."

## The rule: verified only

A product goes in only if **its label lists strawberry and the pest**. Both are recorded as `true` together with the quoted label line. A product that "may help", or is labelled for a different crop or pest, does not go in `products`. If it supports plant health, put it in `supporting` (see below).

**An empty result is valid.** If no JHB product is labelled for a pest, leave that pest out. The grower then sees "pending JH review", which is correct, rather than a guess.

## Where the entries go

```yaml
products:
  <pest_group>:          # one of the 20 pest groups below
    - name: ...
      ...
supporting:              # optional
  <pest_group>:
    - name: ...
```

`pest_group` must be one of the knowledge base's groups for the 21 UC IPM pests (`config.yaml → scope.pest_groups`):

`aphids`, `armyworms`, `cyclamen_and_broad_mites`, `corn_earworm`, `cutworms`, `earwigs`, `garden_symphylans`, `root_weevils_and_beetles` (Hoplia beetle and weevils), `loopers`, `lygus_bugs`, `nematodes`, `pillbugs_and_sowbugs`, `snails_and_slugs`, `spider_mites`, `spittlebugs`, `spotted_wing_drosophila`, `strawberry_crown_moth`, `leafrollers`, `thrips`, `wireworms`.

Diseases, whiteflies and other pests outside the list are rejected.

## Fields of a product entry

| Field | Required | What to write |
|---|---|---|
| `name` | yes | Product name as on the label |
| `product_line` | yes | The JHB product line |
| `active_ingredient` | yes | As on the label |
| `label_lists_strawberry` | yes | `true`. Anything else is rejected |
| `label_lists_pest` | yes | `true`. Anything else is rejected |
| `label_pest_line` | yes | The label line that names the pest, quoted exactly |
| `source` | yes | `{url: <label link>, page: <n>}` or `{file: <label PDF>, page: <n>}` |
| `reviewed_by` | yes | The JH agronomist who checked the entry |
| `reviewed_on` | yes | `YYYY-MM-DD` |
| `epa_reg_no` | no | EPA registration number |
| `ca_registered` | no | `true` / `false`: registered in California |
| `omri` | no | `true` / `false`: OMRI listed (organic) |
| `rate` | no | As written on the label, with units |
| `rei` | no | Restricted-entry interval, as on the label |
| `phi` | no | Pre-harvest interval, as on the label |
| `restrictions` | no | Label restrictions (bees, crop stage, maximum applications…) |
| `notes` | no | Anything else for the grower |

You may add other fields. They are kept and passed to the answer unchanged, so the UI can show them later.

## `supporting` (optional)

Plant-health products (for example biostimulants) that are **not** labelled against the pest. They need `name`, `use` (what the label says the product is for), `source`, `reviewed_by` and `reviewed_on`. They are validated and stored, but **never shown as a treatment**. They are not part of the answer yet.

## Checking the file

```bash
cd strawberry-rag
.venv/bin/python -m kb check-products     # lists every problem; exit code 1 if there is any
```

An entry that fails a check is never shown. The rest of the table still works, so one typo never takes the service down. The number of rejected entries also appears in `GET /health` as `jh_products_rejected`. After editing, restart the API (`kill $(cat run/api.pid)`; the watchdog restarts it).

The machine-readable format is [`contracts/jh_products.schema.json`](../contracts/jh_products.schema.json).

## Example

**NOT REAL DATA.** The product, numbers and reviewer below are invented to show the format. Do not copy them into the file.

```yaml
products:
  spider_mites:
    - name: "EXAMPLE-MITE 1.0 (fake)"
      product_line: "Example line"
      active_ingredient: "example ingredient 10%"
      label_lists_strawberry: true
      label_lists_pest: true
      label_pest_line: "Strawberry: twospotted spider mite (example text)"
      epa_reg_no: "00000-00"
      ca_registered: true
      omri: false
      rate: "1 fl oz per gallon (example)"
      rei: "4 hours (example)"
      phi: "0 days (example)"
      restrictions: "Example: do not apply during bloom"
      source: {file: "example-label.pdf", page: 2}
      reviewed_by: "Example Agronomist"
      reviewed_on: "2026-01-01"
```

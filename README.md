# AI Assistants for Multi-Channel E-commerce

Instruction sets ("skills") for Claude that I built and use in daily work at a food-supplement company,
plus the small deterministic tools and checks around them. They turn a label photo and a short note into
compliant marketplace drafts, store products, product visuals and ERP records - with a human approving every
step that changes anything outside the conversation.

This repository is a **sanitized portfolio version**: company and brand names, account ids, URLs, local
paths, real products and the in-house copy library are removed. The rules, workflows and guardrails are the
ones used in production. The skills evolved through many internal versions (the `v3`-`v9` references in the
QA log); that history lives in a private workspace, so this repository starts with the cleaned-up state.

## The assistants

| Assistant | What it does | Environment |
|---|---|---|
| [Marketplace listing](skills/marketplace-listing/SKILL.md) | Label photos -> title, description, catalogue parameters, health-claim risk table -> INACTIVE drafts x1/x2/x3 via the Allegro REST API | Claude + Python script + browser (read-only keyword planner) |
| [Store adaptation](skills/store-adaptation/SKILL.md) | The same product rewritten for the brand's WooCommerce store: SEO for Google, different page layout, draft via the store API | Claude + Python build script |
| [Product visuals](skills/product-visuals/SKILL.md) | Mockup -> lifestyle, ingredient and white-background images (x1/x2/x3), assembled with the logo in one Canva design; fallback variant for generating in ChatGPT | Claude + Canva tools |
| [Marketplace -> ERP sync](skills/marketplace-erp-sync/SKILL.md) | Unattended daily browser agent: new offers -> import into the ERP, bundles with per-item prices, offer relations, report | Claude in Chrome |
| [Contest entry filter](workflows/make-ai-webhook-validation.md) | Webhook -> LLM yes/no classifier -> router -> HTTP response, before entries reach email marketing | Make.com + OpenAI |

```mermaid
flowchart TD
    IN(["Label photos<br/>+ short product note"])

    subgraph AI ["1 · AI assistants prepare"]
        direction LR
        L["<b>Marketplace listing</b><br/>title, description, parameters,<br/>health-claim risk table<br/><i>label_check.py: % NRV, 15% rule</i>"]
        S["<b>Store adaptation</b><br/>rewrite for Google SEO"]
        V["<b>Product visuals</b><br/>lifestyle, ingredients, thumbnails"]
        L --> S
        L --> V
    end

    H{"2 · Human review<br/>explicit 'yes'"}

    subgraph OUT ["3 · Drafts only"]
        direction LR
        AD["<b>Allegro offer</b><br/>status INACTIVE<br/><i>validate_offer.py first</i>"]
        WD["<b>WooCommerce product</b><br/>status draft"]
        CD["<b>Canva design</b><br/>saved after approval"]
    end

    ERP["<b>4 · ERP sync</b><br/>daily, unattended<br/>skip and report<br/><i>bundle_prices.py</i>"]

    IN --> L
    AI --> H
    H --> OUT
    AD -- "published<br/>by a human" --> ERP

    classDef ai fill:#e8f0fe,stroke:#4a6fd1,color:#111
    classDef human fill:#fff4e0,stroke:#c58a1c,color:#111
    classDef out fill:#eef7ee,stroke:#3d8b4f,color:#111
    classDef input fill:#ffffff,stroke:#888,color:#111
    class L,S,V,ERP ai
    class H human
    class AD,WD,CD out
    class IN input
    style AI fill:transparent,stroke:#999
    style OUT fill:transparent,stroke:#999
```

## One product, adapted to several channels and tools

The same product knowledge is reused, but each assistant is adapted to the target environment instead of
copying text between them:

| Concern | Marketplace | Web store | Visuals | ERP |
|---|---|---|---|---|
| Goal | marketplace search + conversion | Google ranking, no duplicate content | consistent, compliant images | correct stock, prices, relations |
| Format | allowed HTML subset, 1-2 items per section | JSON -> HTML rendered by script | 1080x1080, fixed logo position | ERP forms in the browser |
| Limits | title <= 75 chars | meta title <= 60, description <= 155 | thumbnails x1 only | single/X2/X3 share an EAN |
| Output | INACTIVE draft | `draft` product | uncommitted Canva design until approval | report with skipped items |

## Design principles

1. **No guessing on regulated data.** Label values are copied 1:1. Anything illegible becomes
   `[TO_BE_COMPLETED]`, and the validator refuses to upload while a placeholder remains. This does not make
   the model hallucination-free; it makes guessing visible and blocks it at the upload step.
2. **Arithmetic and money are not done by the model.** % NRV, the 15% rule and bundle prices are computed by
   small scripts ([`tools/`](tools/)).
3. **Human in the loop, scoped approvals.** Drafts are always INACTIVE; approval covers one product and one
   account; publishing is manual.
4. **Credentials are out of the model's reach.** OAuth device flow; tokens and `.env` are never read by the assistant.
5. **Report, don't silently fix.** Label errors and risky claims are reported with a proposal; the user decides.
   The unattended ERP agent skips anything ambiguous and lists it in the report.
6. **Token and credit economy.** Cached keyword data, one JavaScript read instead of screenshots, two-round
   image generation (variants only after the single-item image is correct).

## Repository map

```
skills/
  marketplace-listing/   SKILL.md + references/ (description style, claims check, keyword research)
  store-adaptation/      SKILL.md
  product-visuals/       SKILL.md + references/ (thumbnail and ingredient prompt templates)
  marketplace-erp-sync/  SKILL.md
workflows/               Make.com webhook + LLM classifier
tools/                   validate_offer.py, label_check.py, bundle_prices.py (Python 3.9+, stdlib only)
schemas/                 offer.schema.json (JSON Schema, draft 2020-12)
examples/                fictional offer and label files
tests/                   unit tests for the tools
evals/                   behavioural test cases for the assistants + results table
qa/                      QA responsibilities, risk levels, defect log
```

## Try it

```bash
python tools/validate_offer.py examples/offer_x1.example.json
python tools/validate_offer.py --schema schemas/offer.schema.json examples/offer_x1.example.json   # needs: pip install jsonschema
python tools/label_check.py examples/label_with_errors.example.json
python tools/bundle_prices.py 49.99
python -m unittest discover -s tests -v
```

Example output of the label check on a deliberately broken fictional label:

```
Label check: Example Vitamin C Immune Complex (fictional label with deliberate errors, daily portion = 1 tablet)
  Vitamin C (L-ascorbic acid): declared 1250%, computed 1250.0%, claim OK
  Zinc: declared 10%, computed 10.0%, no claim
    -> 10.0% NRV < 15% - do not attach an authorised claim to this nutrient
  Vitamin D3 (cholecalciferol): declared 50%, computed 500.0%, claim unverified - resolve the label value first
    -> declared 50% vs computed 500.0%
  Selenium: declared 100%, computed 100000.0%, claim unverified - resolve the label value first
    -> declared 100% vs computed 100000.0%; declared value matches µg - possible unit mix-up
  Vitamin B12: declared -, computed 100.0%, claim OK
  ...
```

## Worked example

Input (fictional): Vitamin D3 + K2, 120 vegan capsules, daily portion 1 capsule: vitamin D3 50 µg / 2000 IU
(1000% NRV), vitamin K2 MK-7 100 µg (133% NRV).

- **Title (64/75):** `VITAMIN D3 2000 IU + K2 MK-7 100 mcg Bones Immunity 120 capsules`
- **Label check:** consistent (D3 1000%, K2 133.3% computed).
- **Claims:** vitamin D - immune system and bones; vitamin K - bones. Both above 15% NRV, authorised under
  Reg. 432/2012. No HIGH risks.
- **Draft:** [`examples/offer_x1.example.json`](examples/offer_x1.example.json) passes `validate_offer.py`
  and the JSON Schema; status is forced to INACTIVE on upload.

## Limitations
- The Allegro upload script, the WooCommerce build script and the brand libraries are private and not included.
- Behavioural evals are run manually and recorded in [`evals/listing-cases.md`](evals/listing-cases.md);
  empty result cells mean a case has not been run yet.
- Claim rules are a working aid, not legal advice.

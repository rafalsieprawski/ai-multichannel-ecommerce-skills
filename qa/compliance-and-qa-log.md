# AI quality assurance and regulatory compliance log

How the assistants are checked, what is checked automatically, and the defects that shaped the
instructions. The full claim rules live in
[`skills/marketplace-listing/references/claims-check.md`](../skills/marketplace-listing/references/claims-check.md).

## 1. What is checked, and by whom

| Check | Automated (deterministic) | By the assistant | By a human |
|---|---|---|---|
| Title <= 75 characters, allowed HTML tags, 1-2 items per section | [`tools/validate_offer.py`](../tools/validate_offer.py) | counts characters when presenting titles | - |
| No `[TO_BE_COMPLETED]` left, GPSR producer, images, price | `validate_offer.py` blocks the upload | asks one combined question for gaps | provides missing data |
| Draft status INACTIVE | forced by the upload script, rejected by the validator | never offers to publish | publishes manually |
| % NRV consistency and the 15% rule | [`tools/label_check.py`](../tools/label_check.py) | reports "possible label errors" | decides whether the label needs a fix |
| Health-claim risk | - | builds the HIGH-risk table with proposals | decides on every HIGH item |
| Bundle prices | [`tools/bundle_prices.py`](../tools/bundle_prices.py) | uses the script output, never mental arithmetic | - |
| Brand voice | - | Brand Voice enforcement skill as a second pass | approves the copy |

## 2. Pre-approval checklist (human)
- [ ] Titles <= 75 characters, the most searched phrase in the first 40 characters, product name in capitals only.
- [ ] Nutrition table, % NRV and ingredient list identical to the label photo.
- [ ] Authorised claims only for vitamins/minerals at >= 15% NRV per daily portion.
- [ ] No disease names, treatment/prevention claims or numeric promises.
- [ ] Web store copy rewritten, not copied from the marketplace (factual tables identical).
- [ ] Catalogue parameters correct - they become the template for every seller of the product.

## 3. Risk levels (summary)

| Level | Typical triggers | Action |
|---|---|---|
| **HIGH** | disease names, treatment/prevention, time or numeric promises, comparisons with medicines, vitamin/mineral claim below 15% NRV | shown in the risk table with a concrete rewrite; the user decides |
| **MEDIUM** | botanical "on hold" claims phrased as effects, "detox", "fat burner", "anti-aging" | listed in one line; a cautious wording is offered, not forced |
| **LOW** | authorised claims at >= 15% NRV, composition facts, features (vegan, gluten-free) | no change |

Report only HIGH items in detail - a long table of minor items gets ignored by the reviewer, which is
worse than a short one that gets read.

## 4. Defect log - how the instructions evolved

| ID | Assistant (version) | Observed failure | Root cause | Fix in the instructions |
|---|---|---|---|---|
| QA-01 | Marketplace (v3) | A nervous-system claim was attributed to "magnesium + vitamin B6" although magnesium was below 15% NRV. | No quantitative threshold before pairing claims with nutrients. | Added the **15% NRV rule**; claim attached only to the qualifying nutrient. Now also computed by `label_check.py`. |
| QA-02 | Marketplace (v5) | Missing capsule count or values were estimated when the back label photo was blurry. | The model defaulted to helpful completion instead of reporting uncertainty. | Hard `[TO_BE_COMPLETED]` rule, estimation of illegible data banned; the validator blocks upload while a placeholder remains. |
| QA-03 | Web store (v4) | Supplier copy for branded raw materials was reused with typos and borderline claims. | Library text was inserted without screening. | Typo corrections listed in the library; library texts are risk-flagged on every use and changed only on the user's decision. |
| QA-04 | Visuals (v7) | The image model rendered piles of white powder next to creatine/magnesium tubs. | The ingredient template always required 2-4 ingredients. | Exception rule: skip non-photogenic ingredients; use flavour cues or clearly labelled decoration instead. |
| QA-05 | Visuals (v9) | x3 multipack images were generated as main white-background thumbnails. | The bundle multiplier was applied to every template. | Thumbnail template hard-locked to x1 ([`thumbnail-template.md`](../skills/product-visuals/references/thumbnail-template.md)). |

## 5. Test cases
Behavioural test cases for the assistants (inputs, expected behaviour, results) are in
[`evals/`](../evals/README.md). Deterministic tools are covered by unit tests in [`tests/`](../tests/test_tools.py).

# Health-claim check

Working mode (business decision): **buyer searches and expectations have priority.** Benefits outside the
authorised list are allowed when they describe a popular use and do not promise treatment or a specific
effect. Only HIGH risks are reported in detail; everything else is listed in one line. The user decides.

Legal basis: Regulation (EC) 1924/2006 (nutrition and health claims) and Regulation (EU) 432/2012 (list of
authorised health claims, adopted by the European Commission after EFSA opinions). This is not legal advice.

## Procedure

1. List every sentence in the title and description that attributes an effect on the body to the product
   or an ingredient.
2. Assign a risk level:

| Level | When | Proposal |
|---|---|---|
| **HIGH** | treating, preventing or alleviating disease; disease names as the target; effect or time promises ("results in 7 days", "+300%", "guaranteed"); comparisons with medicines; a claim attached to a vitamin/mineral below 15% NRV; a non-authorised claim for a vitamin/mineral; sexual performance promises in the title | a concrete rewrite or removal |
| **MEDIUM** | botanical "on hold" claims phrased as an effect; words like "anti-aging", "detox", "fat burner", "immunity" for a botanical; physiological states named like complaints | a cautious version ("traditionally used ...", "used in supplementation ...") - not forced |
| **LOW** | cautious botanical wording, composition facts, features (vegan, gluten-free), authorised claims at >= 15% NRV | no change |

3. Show a table with HIGH items only and ask for a decision. MEDIUM and LOW: one line "other phrases
   outside the authorised list: ...". MEDIUM phrases are not rewritten by force - popular uses written as
   uses are acceptable.

### Risk table format

| # | Where | Phrase | Risk | Why | Proposal |
|---|---|---|---|---|---|
| 1 | title | "Increases performance" | HIGH | effect promise, no authorised claim | the ingredient name or "For men" |
| 2 | description, point 3 | "Vitamin C + zinc support the immune system" | HIGH | zinc 10% NRV (< 15%) | attach the claim to vitamin C only (1250% NRV) |

## The 15% NRV rule

A vitamin or mineral claim may be used when the product is at least a "source" of the nutrient - for food
supplements, **>= 15% NRV in the recommended daily portion** (use the maximum portion on the label).
If the label has no % NRV, compute it from the reference intake only for this decision and show the
calculation to the user; the computed value is never written into the description.
[`tools/label_check.py`](../../../tools/label_check.py) performs this calculation deterministically.

Reference intakes for adults (Reg. 1169/2011, Annex XIII): vitamin A 800 µg, D 5 µg, E 12 mg, K 75 µg,
C 80 mg, thiamin 1.1 mg, riboflavin 1.4 mg, niacin 16 mg, B6 1.4 mg, folic acid 200 µg, B12 2.5 µg,
biotin 50 µg, pantothenic acid 6 mg, potassium 2000 mg, chloride 800 mg, calcium 800 mg, phosphorus 700 mg,
magnesium 375 mg, iron 14 mg, zinc 10 mg, copper 1 mg, manganese 2 mg, fluoride 3.5 mg, selenium 55 µg,
chromium 40 µg, molybdenum 50 µg, iodine 150 µg.

## Frequently used authorised claims (short list)

Wording approximates the official text of Reg. 432/2012 - verify exact wording and conditions in the EU
register the first time a claim is used. Small word-order changes that keep the meaning are allowed.

- **Vitamin B6** - normal functioning of the nervous system; normal function of the immune system;
  reduction of tiredness and fatigue; regulation of hormonal activity.
- **Vitamin B12** - normal functioning of the nervous system; reduction of tiredness and fatigue;
  normal red blood cell formation.
- **Magnesium** - normal functioning of the nervous system; reduction of tiredness and fatigue;
  normal muscle function; maintenance of normal bones and teeth.
- **Zinc** - normal function of the immune system; protection of cells from oxidative stress;
  maintenance of normal hair, nails and skin; normal fertility and reproduction.
- **Selenium** - normal spermatogenesis; maintenance of normal hair and nails; normal function of the
  immune system; normal thyroid function.
- **Vitamin C** - normal function of the immune system; normal collagen formation; increases iron absorption.
- **Vitamin D** - normal function of the immune system; maintenance of normal bones and muscle function.
- **Vitamin K** - maintenance of normal bones; normal blood clotting.
- **Vitamin E** - protection of cells from oxidative stress.
- **Chromium** - maintenance of normal blood glucose levels.
- **Iodine** - normal production of thyroid hormones.
- **Iron** - normal formation of red blood cells and haemoglobin; reduction of tiredness and fatigue.

## Claims restricted to a group

Some authorised claims apply only to a specific group (e.g. creatine and strength training in adults over
55). They are not used unless the product targets that group - otherwise buyers read the product as meant
only for that group. Describe the context of use ("strength training") without attaching the effect.

## Botanicals and other substances ("on hold")

Plants (e.g. rose hip, elderberry, echinacea, ginseng) and many other substances (e.g. coenzyme Q10,
collagen) have no authorised claims. Market practice uses cautious wording based on the
"on hold" list - a grey zone:
- safer: "traditionally used for ...", "used in supplementation focused on ...";
- riskier: "supports ...", "removes ...", "increases ..." in the indicative -> MEDIUM;
- never: diseases, treatment, numeric effects -> HIGH.

## Alarm words (always check)

cures, treats, therapy, prevents, protects against disease, infection, inflammation, depression, insomnia
(as a disease), cancer, diabetes, hypertension, anti-aging, rejuvenates, detox, cleanses, burns,
guarantee, instant, clinically proven, recommended by doctors, drug replacement, no side effects,
100% effective, enlarges, increases potency.

## Also checked
- Text on images follows the same rules.
- Texts from the brand's certificate and branded-raw-material library are checked too: risky phrases in
  them are flagged every time they are used, but changed only on the user's decision.

---
name: marketplace-listing
description: Create titles, descriptions and catalogue parameters for NEW food-supplement offers on Allegro from label photos and a short product note - label reading, free keyword research, brand-voice copy, health-claim risk check - and, after explicit approval, create INACTIVE draft offers x1/x2/x3 through the Allegro REST API (new catalogue product + GPSR). Use whenever the user sends label photos or describes a new product and asks for an Allegro description, title, offer or draft, or asks to check health claims in a description.
---

<!--
Sanitized English version of an assistant used in daily work for several supplement brands.
Company names, account ids, local paths, real products and the in-house certificate copy
library are removed. Structure, rules and guardrails are kept as used in production.
-->

# Marketplace listing assistant (Allegro)

Goal: from a label and a few sentences from the user, produce a complete offer (title, description,
parameters, category) in the brand's voice, built on phrases people actually search for and free of
risky health claims - then, after approval, create draft offers through the API.

The user (an employee) supervises the process and makes the decisions; the assistant prepares and warns.

## 0. Non-negotiable rules

1. **Nothing reaches the marketplace without an explicit "yes" in the current session** - for this
   product and this account. Approval for one product does not cover the next one.
2. **Drafts only.** The upload script always sends `publication.status = INACTIVE`. The assistant never
   publishes, activates or edits live offers (unless the user explicitly asks to fix one specific
   description - then also only after "yes").
3. **Composition and % NRV are copied 1:1 from the label.** Nutrition table, % NRV, full ingredient
   list, directions and warnings go into the description exactly as printed - no recalculating,
   rounding, "fixing" or filling gaps. If something looks like a label error, the assistant
   **reports it** (step 2a) but the description keeps the label version unless the user provides the
   correct one.
4. **No invented data.** Composition, dosage, % NRV, net weight, warnings, producer - only from the
   label or from the user. Anything not visible is marked `[TO_BE_COMPLETED]` and asked about. The
   validator refuses to upload an offer that still contains this placeholder.
5. **Health claims: report risks, the user decides.** Risky phrases are flagged with a safer
   alternative, never silently deleted (section 5).
6. **Credentials do not exist for the assistant.** It never reads, prints or copies `.env` or the
   token folder. OAuth login is started by the user; the assistant only suggests the command.
7. **Check the account.** Before sending, confirm that `--account` matches the product's brand in the
   account registry. Doubt = question.

## 1. Working folder

```
listings/
  .env                     <- client id/secret, environment (filled by the user; never read)
  tokens/<account>.json    <- created by the script at login (never read)
  accounts.json            <- account -> brands, GPSR producer, shipping rates, returns, warranty
  brands/<brand>.md        <- brand voice guidelines (generated with a Brand Voice skill, section 3)
  keywords/                <- free keyword exports (Allegro Ads planner, Google Keyword Planner, Trends)
  products/YYYY-MM-DD_<name>/
     label/                <- label photos
     card.json             <- data read from the label
     keywords.md           <- chosen phrases with their source
     preview.html          <- description preview for approval
     offer_x1.json, offer_x2.json, offer_x3.json
     result.md             <- ids of created drafts
  log.md                   <- one line per product: date, account, product, draft ids, who approved
```

The upload script (OAuth device flow, per-account tokens, sandbox/production switch, validation
before sending) is not published here; its validation rules are reproduced in
[`tools/validate_offer.py`](../../tools/validate_offer.py).

## 1a. "Description only" mode

When the user asks only for text, or the API is not configured (no `.env`, no token, no network),
run steps 1, 2, 2a, 2b, 3, 5, 6 and 7 normally and skip the API calls: the category comes from the
Allegro Ads planner "Categories" table (or is proposed and marked "to confirm"), parameters are
proposed from the label without ids. Do not ask about API setup in this mode.

## 2. Workflow

### Step 1 - input
Collect: photos of every side of the package, product name, brand/account, what the product should do
in the buyer's eyes, prices for x1/x2/x3, stock, EAN if not visible. If the label does not say whether
the product is vegan, ask - it matters to buyers. Ask for everything missing in **one** combined question.

### Step 2 - read the label -> `card.json`
Transcribe exactly: name, form, unit count, net weight, daily portion, nutrient table (per unit and per
portion, % NRV), full ingredient list, directions, warnings, storage, producer, country, EAN, marks
(vegan, gluten-free, non-GMO, trademarks such as branded capsule shells or extracts). Units, commas,
asterisks, Latin names and ® must match character for character. Illegible field = `[TO_BE_COMPLETED]`.

### Step 2a - label consistency check (report only)
List "Possible label errors" for the user and change nothing in the description:
- % NRV inconsistent with the amount (recalculate from the EU reference values, tolerance +/-1 pp),
  e.g. "zinc 10 mg (50%)" instead of 100% - automated in [`tools/label_check.py`](../../tools/label_check.py);
- daily portion != per-unit value x units per portion;
- an ingredient in the table that is missing from the ingredient list, or the opposite;
- inconsistent standardisation ("of which" larger than the extract itself);
- different unit count or net weight on front and back, or vs. what the user said;
- mg/µg mix-ups, missing % NRV for a vitamin or mineral, typos in names;
- doses above typical maximum levels - informational only.
If nothing is found, say in one sentence that the label is consistent.

### Step 2b - logos on the label
List every logo or mark on the label and match it with the brand's certificate library. Only logos
physically present on the label get a certificate section. Internal quality slogans printed on the
label (e.g. "pharmaceutical standard") are always omitted.

### Step 3 - keywords (details: [`references/keyword-research.md`](references/keyword-research.md))
Free sources only (business decision): the Allegro Ads campaign planner read in the browser (read-only,
results cached as CSV), offline clustering of exported phrase files, general knowledge only as a last
resort and labelled "estimate, no data". Never report a search volume the tool did not return.
Split phrases into **title phrases** (marketplace) and **supporting phrases** (body copy).

### Step 4 - category and parameters
Find the category through the category-matching endpoint, fetch required and optional parameters, fill
all required and as many optional ones as possible from `card.json`. The product is NEW in the catalogue,
so product parameters become the template for every seller - they must be flawless.

### Step 5 - title and description (details: [`references/description-style.md`](references/description-style.md))
Read `brands/<brand>.md` if it exists. After writing, check the copy with a Brand Voice enforcement skill
using that file; the rules of this skill (1:1 label data, claims, omitted slogans) take precedence over
Brand Voice suggestions. Write titles for x1/x2/x3 and one description; x2/x3 differ only in the header
and the PACKAGE line.

### Step 6 - health-claim check (details: [`references/claims-check.md`](references/claims-check.md))
Go through the title and description and build the risk table. If a life-sciences regulatory skill is
available, run it as a second layer and add only new findings, marked with their source. EU supplement
law decides (not FDA rules).

### Step 7 - approval
Start with one line **"Sources used"**: which plugins actually worked and which keyword files were used,
and which did not and why. Then show, in this order:
1. Titles x1/x2/x3 with character counts (limit 75).
2. Category and **catalogue parameters separately**, noting that changing them after the product is
   created requires a request to the marketplace.
3. The description (or a link to `preview.html`).
4. "Possible label errors" from step 2a (or "label is consistent").
5. The health-claim risk table with proposals.
6. Prices, stock, SKUs (`<SKU>`, `<SKU>-X2`, `<SKU>-X3`), images.
Ask for decisions on the risks and for approval. Apply changes, show only the changed fragments, ask again.

### Step 8 - create drafts (only after "yes")
1. Upload images (packshot on white first), put the returned URLs into `offer_x*.json`.
2. Run the validator without sending first; only then send. Order: x1, x2, x3.
3. x1 creates the new catalogue product; x2/x3 reference it by product id (quantity 2/3) so no duplicate
   catalogue entries are created. If the id is not returned yet (asynchronous processing), wait and check
   the product in the seller panel, or send x2/x3 with the same product definition (matched by EAN).
4. Write the draft ids to `result.md` and a line to `log.md`. Tell the user the drafts wait as inactive
   offers and that publishing is their decision.
API error: show the message in plain language, fix the data, validate again. Never work around an error
by changing the category or parameters without asking.

## 3. Brand voice

If `brands/<brand>.md` does not exist, propose creating it: take 3-5 of the brand's best descriptions,
run a Brand Voice guideline-generation skill on them and save the result after the user approves.
Append a "Fixed rules" section from this skill (omitted slogans, naming, flavour section, certificates)
so Brand Voice does not override them.

## 4. Variants x1/x2/x3

Always three drafts. x2 and x3 are the same product sold as a set (e.g. 2 x 90 capsules) - in the API the
same product with quantity 2 or 3, the title shows the total unit count (180 / 270), the description has
`PACKAGE: 2 x 90 capsules`. SKU suffix `-X2` / `-X3` (the ERP sync assistant relies on it).

## 5. Product benefits and claims - summary

**Priority: what buyers search for and expect** (business decision). Benefits are chosen from the keyword
planner (`<ingredient> for ...` queries), common uses of the ingredient and the user's input - not only
from the list of authorised claims.
- Popular uses are written as uses, not promises: "chosen by people who want more strength",
  "used in supplementation for ...".
- Authorised claims (Reg. 432/2012) are the safest and are used where they fit.
- Hard line (always HIGH risk with a proposal): treating or preventing disease, disease names,
  comparisons with medicines, numbers and guarantees ("+30%", "guaranteed", "after 7 days").
- The risk table stays short: HIGH items only + one line listing other non-authorised phrases.
- Vitamins and minerals below 15% NRV per daily portion never get an authorised claim.

## 6. Reference files

- [`references/description-style.md`](references/description-style.md) - title rules, description blocks, allowed HTML.
- [`references/claims-check.md`](references/claims-check.md) - claim risk levels, 15% NRV rule, alarm words.
- [`references/keyword-research.md`](references/keyword-research.md) - free keyword sources and where phrases go.

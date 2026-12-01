# Titles and descriptions

Derived from an analysis of the brand's best-performing live offers. A `brands/<brand>.md` file, if
present, takes precedence over this file.

## Title (max 75 characters - count exactly)

Pattern: `PRODUCT NAME` + use/benefit + 2-3 key ingredients with dose + form and unit count.

Rules:
- The **product name** is in capitals; the rest of the title is not (a title written entirely in
  capitals is not allowed).
- The most searched phrase (ingredient or need) sits within the first 40 characters - that is what is
  visible in Google and in the mobile app list.
- Not allowed: "promotion", "deal", "free", "best", exclamation marks, emoji, phone numbers, other
  brands' names, repeated words.
- **Benefit instead of generic features.** Words like "natural" or "premium" are rarely searched; use
  the benefit people actually search for (strength, sleep, immunity). Check `<ingredient> for` in the
  keyword planner. Features (vegan, sugar-free) go into the title only when the planner shows searches
  for them or there is space left.
- **Brand name only as a last resort** - small brands do not attract searches; the brand goes into the
  "Brand" parameter anyway.
- Unit count always at the end; x2/x3 titles show the total count (180 / 270).
- When showing titles to the user, give the character count.

## Description blocks

The layout adapts to the product, but blocks marked [REQUIRED] are always present, in this relative order.

1. **[REQUIRED] Header** (`h1`): `NAME | INGREDIENT + INGREDIENT + INGREDIENT | 90 CAPSULES` (keep ®).
2. **[REQUIRED] Opening sentence** (`p`): who the formula is for, one sentence, no promises.
3. **[REQUIRED] ✔️ bullets**: 5-8 points `✔️ <b>Ingredient + ingredient</b> – what it does / what it is`.
   The last points are features from the label or the user (vegan, non-GMO, sugar-free). If the
   product is vegan it always gets its own point and a matching "Who is it for" point.
4. Image - main product visual.
5. Summary paragraph - 2-3 sentences on how the formula combines its areas.
6. **[REQUIRED] NUTRITION INFORMATION** - per unit / per daily portion, `of which:` lines for
   standardisation, % NRV with asterisk, footnote `*NRV – nutrient reference value`. Everything 1:1 from
   the label. No % NRV on the label = none in the description (report it to the user).
7. Image - e.g. ingredient composition.
8. Ingredient sections - `✔️ INGREDIENT – SHORT BENEFIT` (`h2`) + 1-3 sentences, for the 3-6 most
   important ingredients.
8a. **[REQUIRED for flavoured products] Flavour and form** - taste, form, preparation from the label,
   no promises that are not on the label.
8b. **[REQUIRED when logos are on the label] Certificates and branded raw materials** - directly before
   "Who is it for"; each logo = image + text from the brand's certificate library.
9. Optional blocks: "How to use" (unusual dosing), "Why this form" (technology, standardisation),
   "How long a set lasts" (x2/x3 only, calculated from the portion).
10. **[REQUIRED] WHO IS THIS SUPPLEMENT FOR?** - 3-4 ✔️ points describing situations and lifestyles,
    never diseases.
11. Image - lifestyle visual.
12. **[REQUIRED] INFORMATION** - `INGREDIENTS:` word for word from the label, then `PACKAGE:`,
    `DIRECTIONS:`, `BEST BEFORE:`, `COUNTRY OF ORIGIN:`, `PRODUCER:`.
13. **[REQUIRED] Warning text** - the brand's fixed supplement disclaimer + any product-specific warnings
    from the label. If the label differs, the label wins.

## Always omitted
- Internal quality slogans and logos such as "pharmaceutical standard".
- Marketing slogans from the label ("market leader", "highest quality guaranteed").

## Naming
Product, ingredient and feature names are written in the marketplace language (Polish) even if the
package front uses English ("Creatine Monohydrate" -> "kreatyna monohydrat"), except brand names and
trademarks. Exception: the INFORMATION block and the nutrition table stay 1:1 with the label.

## Tone
Factual and calm ("for people who care about ...", "an ingredient used in supplementation ...").
Bold ingredient name at the start of a point, then an en dash. No superlatives, no time-to-effect
promises, no "buy now" imperatives. Each supporting phrase appears at most twice.

## HTML allowed by the marketplace
A description section has 1 or 2 items (TEXT and/or IMAGE).
Allowed tags in TEXT: `h1`, `h2`, `p`, `ul`, `ol`, `li`, `b` - nothing else (no `div`, `span`, `br`,
`table`, styles or links). `b` only inside `p` or `li`. The nutrition table is written as consecutive `p`
elements because HTML tables are not allowed. [`tools/validate_offer.py`](../../../tools/validate_offer.py)
rejects any other tag before upload.

## No FAQ section
The description has no FAQ block (business decision); buyer questions only inform the vocabulary.

## Example (fragment, after the claims check)

```html
<h1>VITAMIN C 1000 MG | ROSE HIP + ZINC | 60 TABLETS</h1>
<p>A daily formula for adults who want to support their immunity in autumn and winter.</p>
<ul>
<li>✔️ <b>Vitamin C 1000 mg</b> – contributes to the normal function of the immune system and to the reduction of tiredness and fatigue.</li>
<li>✔️ <b>Rose hip extract 100 mg</b> – a traditional plant source of vitamin C, popular in autumn supplementation.</li>
<li>✔️ <b>Zinc</b> – a mineral that complements the formula.</li>
<li>✔️ <b>Vegan product</b> – no animal-derived ingredients.</li>
</ul>
```
(Fictional product, daily portion = 1 tablet.) Zinc is below 15% NRV (1 mg = 10%), so it gets no authorised
claim; the immune-system claim is attached to vitamin C (1000 mg = 1250% NRV). Rose hip is a botanical, so it
is described as a traditional use, not as an effect.

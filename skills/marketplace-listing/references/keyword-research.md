# Keywords: sources and placement

Every phrase is saved in the product's `keywords.md` with its source and, when the tool returned one,
its search volume. **Free tools only** (business decision).

## Main source: Allegro Ads campaign planner (free, real marketplace searches)

The planner shows average monthly searches, related queries, CPC, competition and the category for a
phrase. Using it is free; only a launched campaign costs money - **the planner is only read, a campaign
is never created.**

Procedure (browser automation, user already logged in to the seller panel):
1. **Cache first:** use `keywords/planner_<phrase>_YYYY-MM.csv` from this or last month if it exists - no browser.
2. Otherwise open the planner URL with the phrase as a query parameter in a new tab.
3. Read the result with **one** JavaScript call that returns the total and the table rows as text - no
   screenshots, to save tokens. The last row of the "Categories" table confirms the category for step 4.
4. Save the result as CSV in `keywords/` (phrase, reach, cpc, competition) so later products on the same
   topic need no browser.
5. Close the tab.

2-4 queries per product: main ingredient, ingredient + form, distinguishing feature, and
`<ingredient> for`, which shows the benefits people search for.

Using the data:
- Title phrases: non-branded phrases with the highest reach that fit the product; phrases containing
  competitor brand names are never used.
- Between variants of the same phrase, take the higher reach and put it at the start of the title.
- Low-reach phrases that describe the product exactly (flavour, sugar-free) fit the end of the title and
  the body copy.
- Volumes are reported exactly as the planner shows them.

## Supporting sources (free)
- Google Keyword Planner (ranges such as 1K-10K), Google Trends (relative 0-100 index), AnswerThePublic
  (questions as buyer vocabulary only), marketplace search suggestions pasted by the user.
- All exported files are clustered offline with a keyword-clustering skill.
- General knowledge only as a last resort, labelled "estimate, no data".

## Placement
- **Title phrases:** main ingredient, form + dose, the need in the buyer's words - 3-5 in the title.
- **Supporting phrases:** synonyms, Latin names, alternative spellings, secondary ingredients - woven into
  bullets and ingredient sections, each at most twice.
- **Questions:** vocabulary only; no FAQ section.

## `keywords.md` report
```
## Title phrases
- vitamin c 1000 mg - Allegro Ads planner, 5,000/month   (illustrative)
## Supporting phrases
...
## Rejected (and why)
- vitamin c for colds - disease claim
```

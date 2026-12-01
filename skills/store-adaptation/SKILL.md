---
name: store-adaptation
description: From product information (label text, nutrition table, photos) and optionally a link to an Allegro offer or draft, create the description and all settings of a WooCommerce product for the brand's own store and create it as a DRAFT through the store API; on request produce only a local preview. Use whenever the user sends product information or an Allegro offer link and wants it in the web store.
---

<!--
Sanitized English version of an assistant used in daily work. The store name, domain, credentials file,
category list of the real store and local paths are removed. Rules and workflow are kept.
This is the same product knowledge as the marketplace assistant, adapted to a different channel:
different page layout, different SEO goal (Google instead of marketplace search), different API.
-->

# Store product: description + settings -> draft in WooCommerce

## Modes
- **DRAFT (default):** description + settings -> local preview for approval -> after approval `--send`
  creates a product with status `draft`. Publishing is done by the user.
- **PREVIEW ONLY** ("preview", "don't send"): stop at `preview_store.html`, send nothing, do not even test
  the connection.
- Connection error / 403 when testing the store API (domain blocked by network settings): say so in one
  sentence and finish with the preview.

## Rules
1. Never read or print the credentials file.
2. Brand name exactly as registered (a similar company name belongs to a different company); placeholders
   in certificate texts are replaced with the brand name.
3. **INGREDIENTS and INFORMATION tables:** composition and values 1:1 with the label; illegible or missing
   = `[TO_BE_COMPLETED]`, never guessed. Best-before, country of origin and producer are added by the
   build script from settings - the assistant does not write them unless the user gives different text.
4. Narrative copy uses a customer-friendly term for the capsule type ("vege capsules") instead of the
   capsule supplier's trademark; the ingredient table keeps the label wording 1:1.
5. Internal quality slogans ("pharmaceutical standard") are always omitted.
6. **Token economy:** tables are never written as HTML by the model - data goes into `product.json`, the
   build script renders the HTML tabs. No screenshots. Tool output is not copied back into files.
   Chat gets only a short summary.
7. Do not ask about what is already in the data or in the Allegro offer. Collect gaps in one question;
   if only price/EAN/images are missing, proceed and list them (price and EAN are required before `--send`).

## Sources (cheapest first)
1. Text and photos from the user (label rules from the marketplace assistant, step 2).
2. Files already produced by the marketplace assistant (`card.json`, `keywords.md`, approved description).
3. **Allegro offer link:** in the browser, one JavaScript call returning only title, price, parameters,
   EAN, description text (up to ~4000 characters) and image URLs; fall back to page text.
4. **Allegro draft link** (seller panel, user logged in): one read of the page text; read only - nothing
   is clicked or saved. Close the tab after reading.

## Store product structure

| Element | Field in `product.json` |
|---|---|
| Name | `name`: short commercial name without an ingredient list - also the page title and H1 |
| Main SEO text | `short_description`: `<h1>NAME – BENEFIT</h1>`, intro paragraph with the main phrase, then `<p><b>Ingredient</b> – role in the formula</p>`; 1100-1750 characters |
| Who is it for | `who_for`: heading + 3-5 points, 600-900 characters |
| Tables | `ingredients` + `information` -> "Ingredients" and "Information" tabs (always both) |
| Certificates | list of `{name, text}`; a block is added only when the logo is visible on the label **and** a logo file exists - no file, no block, no placeholder. Order: product certificates first, then branded raw materials |
| SEO plugin fields | main phrase, meta title <= 60, meta description <= 155 with a call to action |
| SKU | built from the EAN automatically |
| Images | front only is uploaded; back and side photos are used only to read the label |
| Ingredient graphic | 1080 x 1080, if available |

Categories: choose only from the store's existing categories (list exported from the API), several
allowed. Tags: 3-4 phrases with real demand.

## Content
- **Never copy the marketplace description verbatim** - rewrite it; duplicate content hurts SEO. Factual
  tables stay identical.
- Health claims follow the marketplace assistant's claims check: safe wording, never "cures/prevents".
  Risks (also in library certificate texts) are listed in the summary; library texts are not changed
  without the user's decision.

## SEO research (free sources, max ~6 reads per product)
Goal: 1 main phrase + 4-8 supporting phrases + 3-5 buyer questions, saved in `keywords.md`
(re-used on revisions, not researched again).
1. Exported files (Search Console, AnswerThePublic, Keyword Planner, Trends) and the marketplace
   assistant's `keywords.md`; large exports are clustered offline.
2. Google autocomplete (2-3 queries: `<ingredient>`, `<ingredient> for`, `<ingredient> which`).
3. Google Trends - only to choose the main phrase among 2-5 candidates.
4. AnswerThePublic - only when the user is logged in (daily limit) or provided an export.
5. Keyword clustering skill - only when more than 15 phrases were collected.
Paid tools are never used. Volumes are reported only when a tool returned them.

**Where phrases go:**
- Main phrase: H1 of the short description, first sentence, start of the meta title, meta description,
  slug (short, no diacritics), image alt text, SEO plugin focus keyword.
- Supporting phrases: naturally in ingredient paragraphs and "Who is it for", each 1-2 times.
- Buyer questions: answered in sentences; no FAQ section.
- Meta title: `Main phrase – benefit | Store name` <= 60 characters; meta description <= 155 characters.
- Tags: 3-4, each a phrase with real demand, existing tags first; no one-off tags or category duplicates
  (every tag is a separate thin page in Google).
- The front image is resized by the script (max 1500 px, WebP) - a faster page ranks better.

## `product.json` (shape)
```json
{
  "name": "Vitamin C 1000 mg with Rose Hip and Zinc 60 tablets",
  "slug": "vitamin-c-1000-mg-rose-hip-60-tablets",
  "ean": "5900000000000", "price": "29.99", "sale_price": "",
  "categories": ["Immunity", "Vitamins"], "tags": ["vitamin c", "vitamin c 1000 mg"],
  "short_description": "<h1>...</h1><p>...</p>",
  "who_for": "<h3>WHO IS THIS SUPPLEMENT FOR</h3><ul><li>...</li></ul>",
  "seo": {"title": "...", "description": "...", "focus_phrase": "..."},
  "images": ["1_front.png"], "label_images": ["2_back.png"], "alt": "...", "ingredient_graphic": "",
  "certificates": [{"name": "CLEAN LABEL", "text": "<b>Clean Label</b> – ..."}],
  "ingredients": {"portions": ["1 TABLET"],
                  "rows": [["Vitamin C", "1000 mg (1250%*)"], ["Zinc", "1 mg (10%*)"], ["Rose hip extract", "100 mg"], ["of which: vitamin C", "5 mg"]]},
  "information": {"INGREDIENTS": "...", "DIRECTIONS": "...", "WARNINGS": "...", "STORAGE": "...", "PACKAGE": "..."}
}
```
Fictional example. Rows follow the label order; sub-ingredients as "of which: ...".

## Workflow
1. Collect data (sources above).
2. Save `products/YYYY-MM-DD_<name>/product.json`.
3. Run the build script -> fix reported issues -> `preview_store.html` is generated.
4. In chat: where the preview is + 3-5 lines (main phrase, meta title, categories, claim risks, gaps).
   Ask for approval (not in PREVIEW ONLY mode).
5. Changes -> edit only the changed fields in `product.json` (read-modify-write), rebuild.
6. After approval: `--send` -> link to the draft in the store admin, a line in `log.md`. On the first
   draft ever, ask the user to check the tabs, "Who is it for" and the ingredient graphic in the admin.
   API error: show it, fix, validate again; never change categories without asking.

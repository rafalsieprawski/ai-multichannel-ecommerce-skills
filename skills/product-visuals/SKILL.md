---
name: product-visuals
description: Generate a consistent set of 1080x1080 product visuals from a packaging mockup and one sentence about what the product does - lifestyle scenes with a person, ingredient compositions and white-background thumbnails, in x1/x2/x3 variants - and assemble them into one Canva design with the brand logo. Use whenever the user sends a product photo or mockup and asks for product images, lifestyle scenes, ingredient visuals, thumbnails or multipack visuals for a marketplace, store or social media.
---

<!--
Sanitized English version of two assistants used in daily work:
  * variant A generates images directly in Canva (text-to-image with the mockup as reference);
  * variant B (used when Canva image credits run out) writes short image "orders" that the user runs in
    ChatGPT, then assembles the uploaded results in Canva.
Both share the same concepts, prompt templates, quality criteria and layout rules - the same assistant
adapted to a different tool. Folder ids, logo files and brand names are removed.
-->

# Product visuals (Canva, with a ChatGPT fallback)

From a mockup and one sentence about the product, produce a consistent set of 1080 x 1080 visuals:
- **lifestyle**: product on the left in the foreground, a person on the right in the background;
- **ingredients**: product in the centre surrounded by its key ingredients, no person
  ([`references/ingredients-template.md`](references/ingredients-template.md));
- **thumbnails**: 2 images, **x1 only** (also when sets are ordered), pure white background, no logo
  ([`references/thumbnail-template.md`](references/thumbnail-template.md)). Always made unless the user declines.

On all visuals except thumbnails the brand logo sits at the top centre. Mockups are never edited.
Everything lands in one Canva design `<Product name> – <Brand>`. The assistant waits for the user only at
concept approval (step 3) and at the final review (step 7). It talks to the user in Polish and writes image
prompts in English.

## Step 1 - input
Mockup x1 (and x2, x3 for sets), product name and purpose, number of visuals of each type (default: 4
lifestyle), variants (default x1; never for thumbnails), and for ingredient visuals the ingredient list
(never guessed). Missing items -> one short question.

## Step 2 - label analysis
Determine: label colours; the scene colour strategy (cool or neutral label -> the whole scene in that
palette; strong warm label -> bright neutral scene, the colour only in clothing and 1-2 details, never red
near the neck); packaging type; name and brand for the design title. The product form (capsules, powder,
scoop) is not shown unless asked. The product is an exact copy of the mockup; it dominates because it is
close to the lens, while the person stands 2-3 m behind it at realistic scale.

## Step 3 - concepts and approval
Each concept: a different place, surface and activity; people matching the target group, in a calm moment;
colours from the strategy. Numbering: F1, F2 (thumbnails), then lifestyle, then ingredients; each concept in
1-2 sentences plus one line with the plan. Approval of the concepts is also consent to create the design.
Nothing is generated before approval; on changes only the changed concepts are rewritten.

## Step 4 - assets
Upload the mockup once to get a media id (one attempt; if the upload fails, ask the user to upload the
mockups to Canva with fixed names and find them with one folder listing). Fixed ids (folder, logo, empty
1080 x 1080 template design) are stored in the private config and searched for only when missing.

## Step 5 - generation in two rounds (saves image credits)
Prompts are assembled from the templates; variants of one concept share an identical scene.
Every non-thumbnail prompt asks for natural light brightening the top centre of the frame (window, bright
ceiling, hazy sky) so the logo stays readable.
1. **Round 1:** all x1 images (thumbnails and concepts). After sending all jobs, read each job result once.
2. An x1 image with an obvious defect is regenerated **once, without asking**. Defects: distorted label or
   changed product; person the size of the bottle or standing next to it (wrong scale); floating or missing
   product; extra logos or text; for non-thumbnails, anything important or a dark busy background in the top
   16% of the frame centre.
3. **Round 2:** x2 and x3 only for concepts whose x1 was correct. Same review plus one more defect: wrong
   number of items.
Minor imperfections are not auto-fixed; they are noted in step 7.

## Step 6 - assemble the design
Page order: F1, F2, then each concept x1, x2, x3. Logo (transparent PNG) on every page except thumbnails,
always centred at the very top with fixed size and position, alt text set, no background or glow; if the
logo collides with the scene, the image is regenerated - the logo is never moved.
Copy the template, open one editing transaction, add all pages and fill them in as few edit calls as
possible (one call for all remaining pages; one call per page only if the batch is rejected). Do not commit
before step 7.

## Step 7 - review and save
Use the thumbnails returned by the last edit call. One sentence of overall assessment, then only the pages
with issues (logo unreadable or on a face/product, weak label rendering). Ask once: save? which pages to
fix? After approval: commit and move to the brand folder. Fixes: new image (changing only what was asked),
replace in a new transaction, preview, save after approval. After 3 failed attempts on the same image,
propose a new concept.

## Fixed rules
- Prompts never mention the logo area (the generator would draw a logo). Exclusions go at the end.
- Label, shape and proportions identical to the mockup - more important than a pretty background.
- Ordinary-looking people (skin texture, natural expression); no real persons, no other brands.
- Text on an image only from the label or authorised EU health claims - never "cures", never disease names.

## Token and credit economy
- Reference files are read once per conversation, only for the ordered visual types.
- Prompts are not shown to the user; concepts in 1-2 sentences, assessments in one sentence.
- No polling loops, no extra previews, minimal field filters on every read.
- One product per conversation.

## Variant B: generation in ChatGPT
When image credits are exhausted, steps 1-3 stay the same. Step 5 becomes: write one short "order" per
concept (the fixed generation rules live once in a ChatGPT Project instruction, so orders contain only
the concept), name each file with a code `<SHORT>-<concept>-<variant>` (e.g. `VITC-3-x2`), and give the user
one file with all orders plus a short FIX message for the most common defects. The user generates x1
first, fixes it if needed, then x2/x3, uploads the files to Canva - and step 6 continues as above.

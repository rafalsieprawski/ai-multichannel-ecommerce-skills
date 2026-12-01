# Thumbnails (main marketplace image on white)

Made for every product unless the user declines. No logo on thumbnails.

Always 2 thumbnails, **single item (x1) only** - even when x2 and x3 sets are ordered, set thumbnails are
not made. The product is the main element and as large as possible; slightly behind it stands a person
whose pose or activity fits the product's purpose. The background is pure white.

The two thumbnails differ in the person and activity (e.g. woman and man, or different age and pose) so the
user can choose. The product and its size are identical in both.

## What else may appear
- **Ingredients:** only if ingredient visuals are also ordered - then the same 1-3 ingredients, small, at the
  base of the product. Otherwise no ingredients.
- **Product form** (capsules, tablets, powder, scoop): only on the user's request.

## Prompt (x1 only)

```text
Reference image 1: the product — [short packaging description]. Reproduce it exactly as in the reference: same shape, proportions, colors and every word of the label, sharp and legible. The product must stay unchanged: do not redesign, recolor, simplify, crop or reshape it and do not change any text or graphic on the label; only the scene lighting may fall on it.

Scene: A photorealistic e-commerce product photograph on a pure white seamless studio background (#FFFFFF), taken on a real camera with a 50mm lens, square 1:1 format.

Composition: The product is the dominant element, as large as possible: it stands slightly left of center, front-facing, filling about 78% of the frame height, its base near the bottom edge and its top just below the upper fifth of the frame. The upper fifth of the frame is plain, bright, evenly lit white. [Only if ingredient visuals are ordered: At the base of the product lie a few small [ingredients with Latin names], never covering the label.]

Person: Slightly behind the product on the right, a [person: gender, age] [activity or pose matching the product's purpose, in a calm, natural moment], standing on the same white background about 2 meters further from the camera than the product. The person is clearly smaller in the frame than the product only because of the distance (correct perspective, realistic human proportions, never a miniature figure), visible from head to waist or hips, partly behind the product but never covering the label, with very slight softness so the product stays the main focus. Natural skin texture with visible pores, natural expression, realistic proportions. [He/She] wears [clothing in the label colors].

Lighting: Bright, soft, even studio lighting from the front with a gentle soft shadow under the product; clean, fresh, premium look. Natural, vivid colors.

Hard exclusions: no watermark, no logos, no extra text anywhere except the original label on the product, no props other than those listed.
```

## When something goes wrong (change one thing at a time)
- **Background not white** (grey, cream, gradient): repeat "pure white seamless background (#FFFFFF), no
  gradient, no texture".
- **Person dominates:** crop the person to head-to-chest and add "The product is at least twice as large in
  the frame as the person."
- **Product reaches into the top band:** reduce the product's share by 3-5 percentage points.
- **Person covers the label:** move them clearly to the right, "fully to the right of the product".

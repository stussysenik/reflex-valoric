# Spec: Landing Page vs Product Differentiation

**Status:** Implemented
**Created:** 2026-08-26

## Summary

Clearly separate the marketing landing page (`/`) from the product tool (`/app`) in visual density, layout, tone, and functionality.

## Problem

Previously, the landing page and product page shared the same header, same font sizes, same spacing, and same general feel. Users arriving at `/` couldn't immediately tell they were on a marketing page vs. the actual tool. This blurs the conversion funnel — marketing pages should sell, tools should work.

## Solution

### Landing Page (`/`) — Marketing Mode

**Visual traits:**
- Generous whitespace (pt-20 hero, max-w-4xl containers)
- Large display type (text-5xl hero headlines)
- Marketing copy ("Paste your schema. Get a full-stack app.")
- Social proof row (12+ kernels, 7 formats, 0 config files)
- Feature cards with icons
- Distill demo teaser (NL → SQL example)
- UX Audit cross-promo
- FAQ section
- Conversion CTAs ("Start generating — it's free")

**Layout:** `template_landing_page` — vertical stack, each section is full-width with generous padding.

**Tone:** Aspirational, benefit-focused, trust-building.

### Product Page (`/app`) — Tool Mode

**Visual traits:**
- Compact header with distill toggle
- Smaller hero (text-3xl, dynamic based on Pro status)
- Kernel selector pills (dense grid)
- Side-by-side I/O panels (input left, output right)
- Compile button (primary action)
- No social proof, no FAQ, no marketing copy

**Layout:** `template_app_page` — focused grid, max-w-4xl, everything visible without scrolling.

**Tone:** Functional, immediate, no distractions.

### Key Differences

| Aspect | Landing (`/`) | Product (`/app`) |
|--------|---------------|-------------------|
| Hero size | text-5xl, 2 lines | text-3xl, 1 line |
| Whitespace | Generous (py-16 sections) | Compact (py-6) |
| Social proof | Yes | No |
| Feature cards | Yes (3-col grid) | No |
| FAQ | Yes | No |
| Distill | Demo teaser (static) | Interactive panel |
| CTA | "Start generating" | "Generate" |
| Header links | UX Audit, App, Pricing | Same + Distill toggle |
| Background | Pure white | Pure white |

## Implementation Notes

- Both pages share the same `organism_header` component — consistency in navigation.
- The landing page uses `molecule_feature_card` for features; the product page uses `molecule_kernel_pill` for kernel selection.
- The distill feature appears on both: as a static demo on landing, as an interactive panel in product.
- The `landing_page()` and `index()` functions in `pages.py` are the two entry points that enforce this separation.

## Future Considerations

- A/B test landing hero copy
- Add testimonials or logo wall to social proof
- Consider a "how it works" 3-step section on landing
- Product page could show recent builds or examples in empty state

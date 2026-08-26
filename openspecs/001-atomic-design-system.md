# Spec: Atomic Design Component System

**Status:** Implemented
**Created:** 2026-08-26

## Summary

Reorganized the Valoric UI from flat monolithic components into a proper atomic design hierarchy: atoms → molecules → organisms → templates → pages.

## Motivation

The original `ui.py` had everything in one file — buttons, panels, headers, full pages — with no reuse hierarchy. Adding new features meant copy-pasting patterns. The landing page and product page looked identical in density and structure, making it hard for users to distinguish "marketing" from "tool."

## Structure

```
reflex_valoric/ui/
├── __init__.py        # Public API — re-exports everything
├── atoms.py           # Smallest building blocks (text, badge, button, input, icon)
├── molecules.py       # Small groups (stat, feature card, kernel pill, FAQ item, pricing card)
├── organisms.py       # Complex sections (header, hero, kernel selector, I/O panels, compile bar)
├── templates.py       # Page skeletons (app page, landing page, pricing page)
└── pages.py           # Full page compositions wired to state
```

## Component Inventory

### Atoms (`atoms.py`)
| Component | Props | Purpose |
|-----------|-------|---------|
| `atom_text` | content, size, weight, color, align | Styled text span |
| `atom_badge` | label, variant | Status/label pill |
| `atom_button` | label, on_click, variant, size, disabled | Clickable button |
| `atom_input` | value, on_change, placeholder | Single-line input |
| `atom_text_area` | value, on_change, placeholder, min_h | Multi-line textarea |
| `atom_icon` | name, class_name, on_click | Heroicon wrapper |
| `atom_divider` | class_name | Horizontal rule |
| `atom_spacer` | class_name | Flex spacer |
| `atom_logo` | href, class_name | Brand text link |
| `atom_container` | children, max_w, class_name | Centered content wrapper |

### Molecules (`molecules.py`)
| Component | Props | Composes |
|-----------|-------|----------|
| `molecule_stat` | value, label | atom_text × 2 |
| `molecule_feature_card` | title, description, icon | atom_text × 2 + icon |
| `molecule_kernel_pill` | kernel, is_selected, on_click, is_pro | atom_text + atom_badge |
| `molecule_faq_item` | question, answer | atom_text × 2 |
| `molecule_pricing_card` | name, price, period, description, features, cta_label, cta_action, highlighted | atom_text + atom_button + list |

### Organisms (`organisms.py`)
| Component | Props | Composes |
|-----------|-------|----------|
| `organism_header` | is_pro, class_name, logo_href, show_nav | atom_logo + atom_badge + links |
| `organism_hero` | is_pro, builds_remaining, can_compile | atom_text × 2 |
| `organism_kernel_selector` | kernels, selected_kernel_id, current_description, is_pro, on_select | molecule_kernel_pill × N |
| `organism_input_panel` | value, on_change, placeholder, on_reset | atom_text_area + atom_button |
| `organism_output_panel` | output_text, error_text, is_compiling, has_output, on_download | rx.code_block + atom_button |
| `organism_compile_bar` | can_compile, is_compiling, has_input, on_compile, on_upgrade | atom_button (conditional) |
| `organism_footer` | class_name | atom_text |
| `organism_social_proof` | stats | molecule_stat × N |

### Templates (`templates.py`)
| Component | Purpose |
|-----------|---------|
| `template_app_page` | Dense tool layout: header → hero → kernels → I/O grid → compile bar |
| `template_landing_page` | Spacious marketing layout: header → hero → proof → features → promo → FAQ → footer |
| `template_pricing_page` | Pricing layout: header → heading → card grid → footer |

### Pages (`pages.py`)
| Component | Route | Purpose |
|-----------|-------|---------|
| `index(kernels)` | `/app` | Product — the compiler tool with distill panel |
| `landing_page()` | `/` | Marketing — spacious, aspirational |
| `pricing_page()` | `/pricing` | Pricing tiers |

## Design Rules

1. **Atoms never contain other components from the system** — only Reflex primitives.
2. **Molecules compose 2-4 atoms** — no state access, purely presentational.
3. **Organisms compose molecules + atoms** — may access state for display logic.
4. **Templates compose organisms** — define page skeleton, no direct state.
5. **Pages wire templates to state** — the only place where state meets layout.
6. **Landing page ≠ product page** — landing is spacious and aspirational; product is dense and tool-like.

## Access Patterns

```python
# Import what you need from any level:
from reflex_valoric.ui.atoms import atom_button, atom_badge
from reflex_valoric.ui.molecules import molecule_kernel_pill
from reflex_valoric.ui.organisms import organism_header
from reflex_valoric.ui.templates import template_app_page
from reflex_valoric.ui.pages import index, landing_page

# Or grab everything:
from reflex_valoric.ui import atom_text, organism_hero, landing_page
```

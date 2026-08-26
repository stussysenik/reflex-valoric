# Spec: Future Frontend Expansion — From Atoms to Living Organisms

**Status:** Architecture defined, Ready for implementation
**Created:** 2026-08-26

## Summary

This spec outlines how to expand the frontend component system beyond the current implementation — adding more organisms, enabling component composition patterns, and building toward a "living" design system that grows with the product.

## Current State

The atomic design system is implemented with:
- 10 atoms
- 5 molecules
- 8 organisms
- 3 templates
- 3 pages

This covers the core flows: landing, pricing, compiler tool, UX audit. But the system is designed to grow.

## Component Roadmap

### Phase 1: Core (Done)
- [x] Atoms: text, badge, button, input, textarea, icon, divider, spacer, logo, container
- [x] Molecules: stat, feature card, kernel pill, FAQ item, pricing card
- [x] Organisms: header, hero, kernel selector, input panel, output panel, compile bar, footer, social proof
- [x] Templates: app page, landing page, pricing page
- [x] Pages: index, landing, pricing

### Phase 2: Enhanced Interactions (Next)
- [ ] **Toast/Notification atom** — success/error/info messages
- [ ] **Tooltip atom** — hover explanations for complex options
- [ ] **Modal organism** — confirm dialogs, feature details
- [ ] **Tab molecule** — tabbed content (e.g., output format selector)
- [ ] **Code block molecule** — syntax-highlighted code with copy button
- [ ] **Empty state organism** — when no output yet, show helpful guidance
- [ ] **Error state organism** — structured error display with recovery actions

### Phase 3: Advanced Features
- [ ] **Split-pane organism** — resizable input/output panels
- [ ] **File tree molecule** — for multi-file outputs (ZIP export)
- [ ] **Diff view organism** — compare input schema vs output code
- [ ] **History panel organism** — recent builds with restore
- [ ] **Theme toggle atom** — light/dark mode
- [ ] **Keyboard shortcut molecule** — Cmd+Enter to compile

### Phase 4: Living System
- [ ] **Component playground** — `/playground` route to browse all components
- [ ] **Design tokens page** — visual reference for colors, spacing, typography
- [ ] **Animation atoms** — fade-in, slide-up, pulse for state transitions
- [ ] **Skeleton loaders** — placeholder content during async operations
- [ ] **Progressive disclosure** — advanced options hidden behind "Show more"

## Composition Patterns

### Pattern 1: Slot-based Organisms

Some organisms need flexible content areas. Use children slots:

```python
def organism_card(
    header: rx.Component | None = None,
    body: rx.Component | None = None,
    footer: rx.Component | None = None,
    class_name: str = "",
) -> rx.Component:
    return rx.box(
        rx.cond(header is not None, header, ""),
        rx.cond(body is not None, body, ""),
        rx.cond(footer is not None, footer, ""),
        class_name=f"rounded-xl border border-gray-200 {class_name}",
    )
```

### Pattern 2: State-driven Variants

Organisms that change based on state should accept computed vars:

```python
def organism_output_panel(
    output_text: str,
    error_text: str,
    is_compiling: bool,
    # ... instead of passing has_output as bool
):
    # Use rx.cond for internal state rendering
```

### Pattern 3: Composable Templates

Templates should accept optional sections:

```python
def template_app_page(
    header: rx.Component,
    hero: rx.Component,
    kernel_selector: rx.Component,
    input_panel: rx.Component,
    output_panel: rx.Component,
    compile_bar: rx.Component,
    sidebar: rx.Component | None = None,  # Optional
    class_name: str = "",
) -> rx.Component:
```

## New Page Ideas

### `/playground` — Component Playground
Interactive catalog of all components. Developers can:
- Browse atoms, molecules, organisms
- See props and variants
- Copy component code
- Toggle between light/dark

### `/docs` — Documentation
Auto-generated from component docstrings:
- Component API reference
- Usage examples
- Composition patterns
- Migration guide

### `/kernels` — Kernel Catalog
Visual catalog of all 15+ kernels:
- Input/output examples
- Pricing tier
- Category filters
- "Try this kernel" CTA

### `/distill` — Standalone Distill Page
Dedicated page for the distill feature:
- Larger NL input area
- Schema type selector
- History of past distills
- Export distilled schema

## Accessibility Requirements

All new components must meet WCAG AA:

- [ ] Color contrast ≥ 4.5:1 for text
- [ ] Keyboard navigable (Tab, Enter, Escape)
- [ ] Focus indicators visible
- [ ] ARIA labels on icon-only buttons
- [ ] `prefers-reduced-motion` respected
- [ ] Semantic HTML (nav, main, button, not div onclick)

## Performance Budget

- Initial page load: < 200KB JS (gzipped)
- Component render: < 16ms (60fps)
- Distill API call: < 2s p95
- No layout shift on state changes

## File Organization (Future)

```
reflex_valoric/ui/
├── __init__.py
├── atoms/
│   ├── __init__.py
│   ├── text.py
│   ├── button.py
│   ├── input.py
│   ├── feedback.py     # toast, tooltip, progress
│   └── layout.py       # divider, spacer, container
├── molecules/
│   ├── __init__.py
│   ├── cards.py        # feature card, pricing card
│   ├── navigation.py   # kernel pill, tabs, breadcrumbs
│   └── display.py      # stat, code block
├── organisms/
│   ├── __init__.py
│   ├── header.py       # header, footer
│   ├── panels.py       # input panel, output panel, sidebar
│   ├── forms.py        # kernel selector, distill panel
│   └── marketing.py    # hero, social proof, FAQ
├── templates/
│   ├── __init__.py
│   ├── app.py          # tool layout
│   ├── marketing.py    # landing, pricing layout
│   └── docs.py         # documentation layout
└── pages/
    ├── __init__.py
    ├── app.py          # /app
    ├── marketing.py    # /, /pricing
    ├── distill.py      # /distill (future)
    └── playground.py   # /playground (future)
```

This split happens when files exceed ~200 lines. Current single-file-per-level is fine for now.

## Design Tokens

Extract these into a shared config:

```python
# ui/tokens.py
COLORS = {
    "primary": "#4F46E5",    # indigo-600
    "success": "#10B981",    # emerald-500
    "warning": "#F59E0B",    # amber-500
    "error": "#EF4444",      # red-500
    "surface": "#FFFFFF",
    "text": "#111827",       # gray-900
    "textMuted": "#6B7280",  # gray-500
}

SPACING = {
    "xs": "4px",
    "sm": "8px",
    "md": "16px",
    "lg": "24px",
    "xl": "48px",
}

RADIUS = {
    "sm": "4px",
    "md": "8px",
    "lg": "12px",
    "full": "9999px",
}
```

Currently using Tailwind classes directly. Tokens file enables:
- Consistent spacing without memorizing Tailwind
- Easy theme switching
- Non-Tailwind consumers to reference values

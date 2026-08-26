"""UX Audit data — design system checks, UX laws, frontend heuristics."""

from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class CheckItem:
    id: str
    title: str
    description: str
    category: str
    severity: str  # "critical", "high", "medium", "low"
    law_or_principle: str = ""
    example_pass: str = ""
    example_fail: str = ""


@dataclass
class CheckCategory:
    name: str
    icon: str
    description: str
    items: list[CheckItem] = field(default_factory=list)


# ── UX Laws ──────────────────────────────────────────────────────────────────

ux_laws = CheckCategory(
    name="UX Laws & Principles",
    icon="⚖️",
    description="Foundational laws of user experience and interface design.",
    items=[
        CheckItem(
            id="hicks-law",
            title="Hick's Law",
            description="Decision time increases with the number of choices. Minimize options to reduce cognitive load.",
            category="ux-laws",
            severity="high",
            law_or_principle="Hick's Law (1952)",
            example_pass="Navigation with 5-7 clearly grouped items. Progressive disclosure for advanced options.",
            example_fail="Mega menus with 50+ options. Settings pages with 100 toggles on one screen.",
        ),
        CheckItem(
            id="fitts-law",
            title="Fitts's Law",
            description="Time to reach a target depends on its size and distance. Make important targets large and close.",
            category="ux-laws",
            severity="high",
            law_or_principle="Fitts's Law (1954)",
            example_pass="Primary CTA buttons are 44px+ tall. Key actions near cursor/finger resting position.",
            example_fail="Tiny click targets (under 24px). Important buttons buried in corners or far from cursor.",
        ),
        CheckItem(
            id="jakob-law",
            title="Jakob's Law",
            description="Users spend most of their time on other sites. They expect your site to work like others.",
            category="ux-laws",
            severity="medium",
            law_or_principle="Jakob's Law (2000)",
            example_pass="Cart icon top-right. Search in header. Logo links to home. Hamburger for mobile nav.",
            example_fail="Cart in footer. Search behind a gesture. Non-standard iconography without labels.",
        ),
        CheckItem(
            id="miller-law",
            title="Miller's Law",
            description="Working memory holds ~7±2 items. Chunk information to make it memorable.",
            category="ux-laws",
            severity="medium",
            law_or_principle="Miller's Law (1956)",
            example_pass="Phone numbers: (555) 123-4567. Credit cards: 4 groups of 4. Stepped forms.",
            example_fail="16-digit credit card input unbroken. Single form with 30 fields. Long paragraphs.",
        ),
        CheckItem(
            id="tesler-law",
            title="Tesler's Law",
            description="For any system, there is a minimum complexity. Decide who bears it — user or developer.",
            category="ux-laws",
            severity="low",
            law_or_principle="Tesler's Law (1984)",
            example_pass="Smart defaults. Auto-fill. AI suggestions. Complex validation on backend.",
            example_fail="Asking users to configure 20 settings before first use. No smart defaults.",
        ),
        CheckItem(
            id="peak-end",
            title="Peak-End Rule",
            description="People judge an experience by its peak and its end, not the average of every moment.",
            category="ux-laws",
            severity="medium",
            law_or_principle="Peak-End Rule (Kahneman, 1993)",
            example_pass="Delightful loading states. Smooth success animations. Great empty states.",
            example_fail="Boring success messages. Jarring error alerts. Clunky transitions at critical moments.",
        ),
        CheckItem(
            id="aesthetic-usability",
            title="Aesthetic-Usability Effect",
            description="Users perceive aesthetically pleasing designs as more usable, even when they aren't.",
            category="ux-laws",
            severity="medium",
            law_or_principle="Aesthetic-Usability Effect (Kurosu & Kashimura, 1995)",
            example_pass="Consistent spacing, color, and typography. Visual hierarchy through size and weight.",
            example_fail="Clashing colors. Inconsistent spacing. No visual hierarchy. Comic Sans in production.",
        ),
        CheckItem(
            id="von-restorff",
            title="Von Restorff Effect",
            description="Multiple similar objects? The one that differs is most likely to be remembered.",
            category="ux-laws",
            severity="low",
            law_or_principle="Von Restorff Effect (1933)",
            example_pass="Primary CTA visually distinct from secondary buttons. Error states in red.",
            example_fail="All buttons same color/size. No visual distinction between primary and secondary actions.",
        ),
        CheckItem(
            id="goal-gradient",
            title="Goal-Gradient Effect",
            description="Motivation increases as users get closer to completing a goal. Show progress.",
            category="ux-laws",
            severity="medium",
            law_or_principle="Goal-Gradlet Effect (Clark Hull, 1932)",
            example_pass="Progress bars on multi-step forms. 'You're 80% done!' Completion percentages.",
            example_fail="No progress indicators on long flows. Users don't know how many steps remain.",
        ),
        CheckItem(
            id="cognitive-load",
            title="Cognitive Load",
            description="Reduce extraneous cognitive load. Don't make users think about interface mechanics.",
            category="ux-laws",
            severity="high",
            law_or_principle="Cognitive Load Theory (Sweller, 1988)",
            example_pass="Clear labels. Obvious affordances. No 'mystery meat' navigation.",
            example_fail="Icon-only buttons without tooltips. Unclear form labels. Hidden gestures required.",
        ),
        CheckItem(
            id="doherty-threshold",
            title="Doherty Threshold",
            description="Productivity peaks when system responds within 400ms. Keep users in flow.",
            category="ux-laws",
            severity="high",
            law_or_principle="Doherty Threshold (1982)",
            example_pass="<200ms for interactions. Skeleton screens for loads. Optimistic UI updates.",
            example_fail="No loading feedback. 3+ second waits without progress. Synchronous UI blocks.",
        ),
        CheckItem(
            id="ocd",
            title="Occam's Razor",
            description="Among competing designs, choose the one with fewer assumptions. Simplicity wins.",
            category="ux-laws",
            severity="low",
            law_or_principle="Occam's Razor (13th century)",
            example_pass="Simple navigation. Clear copy. Remove non-essential elements.",
            example_fail="Feature overload. Redundant UI paths. Decoration over function.",
        ),
    ],
)

# ── Design System Checklist ──────────────────────────────────────────────────

design_system = CheckCategory(
    name="Design System",
    icon="🎨",
    description="Core components and tokens that make up a consistent design system.",
    items=[
        CheckItem(
            id="color-tokens",
            title="Color Token Architecture",
            description="Semantic color tokens (primary, secondary, success, warning, error, surface, text) with light/dark variants.",
            category="design-system",
            severity="critical",
            example_pass="--color-primary-500, --color-surface-default, --color-text-muted",
            example_fail="Hardcoded hex values throughout. No semantic naming. #3B82F6 in 47 places.",
        ),
        CheckItem(
            id="typography-scale",
            title="Type Scale",
            description="Defined type scale with 6-8 sizes, weights, and line-heights. Consistent across all components.",
            category="design-system",
            severity="high",
            example_pass="text-xs (12px), text-sm (14px), text-base (16px), text-lg (18px), text-xl (20px)...",
            example_fail="Random font sizes: 13px, 15px, 17px, 23px. No consistent scale.",
        ),
        CheckItem(
            id="spacing-scale",
            title="Spacing Scale",
            description="4px or 8px base unit scale. Consistent gaps, margins, and padding across components.",
            category="design-system",
            severity="high",
            example_pass="space-1 (4px), space-2 (8px), space-3 (12px), space-4 (16px), space-6 (24px)",
            example_fail="margin: 7px; gap: 13px; padding: 11px. Arbitrary values everywhere.",
        ),
        CheckItem(
            id="component-library",
            title="Component Library",
            description="Reusable, composable components with consistent APIs. Button, Input, Card, Modal, etc.",
            category="design-system",
            severity="critical",
            example_pass="<Button variant='primary' size='lg'> with consistent props across all components.",
            example_fail="Different button components in different pages. No shared component layer.",
        ),
        CheckItem(
            id="dark-mode",
            title="Dark Mode Support",
            description="Full dark mode via CSS custom properties or data attributes. Not just inverted colors.",
            category="design-system",
            severity="medium",
            example_pass="data-theme='dark' on root. All tokens have light and dark variants.",
            example_fail="Only some components dark. Hardcoded colors. White text on dark backgrounds.",
        ),
        CheckItem(
            id="responsive",
            title="Responsive Design Tokens",
            description="Breakpoint system with responsive utilities. Mobile-first approach.",
            category="design-system",
            severity="high",
            example_pass="sm (640px), md (768px), lg (1024px), xl (1280px) with consistent usage.",
            example_fail="Arbitrary breakpoints: 637px, 921px, 1103px. Desktop-first with !important overrides.",
        ),
        CheckItem(
            id="icon-system",
            title="Icon System",
            description="Consistent icon set (stroke-based or fill-based). Standardized sizing (16, 20, 24px).",
            category="design-system",
            severity="medium",
            example_pass="Lucide/Heroicons at 16/20/24px. CurrentColor fill. Consistent stroke width.",
            example_fail="Mixed icon styles. Some stroke, some fill. Inconsistent sizes. Custom + library mix.",
        ),
        CheckItem(
            id="radius-tokens",
            title="Border Radius Tokens",
            description="Consistent rounded corners across components. 3-4 radius levels (sm, md, lg, full).",
            category="design-system",
            severity="low",
            example_pass="rounded-sm (2px), rounded-md (6px), rounded-lg (8px), rounded-full (9999px)",
            example_fail="border-radius: 3px; border-radius: 7px; border-radius: 11px; random values.",
        ),
        CheckItem(
            id="shadow-system",
            title="Shadow/Elevation System",
            description="2-4 levels of elevation via shadows. Consistent z-index layering.",
            category="design-system",
            severity="low",
            example_pass="shadow-sm, shadow-md, shadow-lg, shadow-xl for cards, modals, dropdowns.",
            example_fail="Random shadow values. 47 different shadow definitions. No z-index system.",
        ),
        CheckItem(
            id="motion-tokens",
            title="Motion/Animation Tokens",
            description="Consistent duration and easing for all transitions. Respect prefers-reduced-motion.",
            category="design-system",
            severity="medium",
            example_pass="duration-150, duration-300, ease-out, ease-in-out. prefers-reduced-motion media query.",
            example_fail="animation: spin 3s linear infinite everywhere. No easing consistency. Motion sickness.",
        ),
    ],
)

# ── Frontend Engineering ─────────────────────────────────────────────────────

frontend = CheckCategory(
    name="Frontend Engineering",
    icon="⚙️",
    description="Code quality, architecture, and performance best practices.",
    items=[
        CheckItem(
            id="semantic-html",
            title="Semantic HTML",
            description="Use appropriate HTML elements: nav, main, article, section, aside, header, footer.",
            category="frontend",
            severity="high",
            example_pass="<nav> for navigation, <main> for primary content, <article> for self-contained content.",
            example_fail="<div class='nav'>, <div class='main'>, <span onclick='...'> acting as buttons.",
        ),
        CheckItem(
            id="a11y-keyboard",
            title="Keyboard Accessibility",
            description="All interactive elements reachable and operable via keyboard. Visible focus states.",
            category="frontend",
            severity="critical",
            example_pass="Tab order logical. Enter/Space activate. Escape closes modals. Focus visible.",
            example_fail="Focus trap without escape. Custom divs without tabindex. No focus indicators.",
        ),
        CheckItem(
            id="a11y-aria",
            title="ARIA Attributes",
            description="Proper ARIA labels, roles, and states for custom components. aria-label on icon buttons.",
            category="frontend",
            severity="high",
            example_pass="aria-label='Close menu', aria-expanded='true', role='navigation'",
            example_fail="Icon buttons with no accessible name. No aria-current on active nav items.",
        ),
        CheckItem(
            id="a11y-contrast",
            title="Color Contrast (WCAG AA)",
            description="Text contrast ratio ≥ 4.5:1 for normal text, ≥ 3:1 for large text. Test with axe or Lighthouse.",
            category="frontend",
            severity="critical",
            example_pass="All text passes WCAG AA. Gray-600+ on white. Dark mode text tested.",
            example_fail="Light gray text on white backgrounds (#999 on #fff = 2.5:1). Fails AA.",
        ),
        CheckItem(
            id="perf-lcp",
            title="Largest Contentful Paint < 2.5s",
            description="LCP under 2.5 seconds. Optimize images, fonts, and render-blocking resources.",
            category="frontend",
            severity="high",
            example_pass="LCP: 1.8s. Optimized hero image. Preloaded web fonts. Minimal render-blocking CSS.",
            example_fail="LCP: 6.2s. Uncompressed hero image (4MB). 12 web fonts loading synchronously.",
        ),
        CheckItem(
            id="perf-cls",
            title="Cumulative Layout Shift < 0.1",
            description="CLS under 0.1. Reserve space for images, ads, and dynamic content.",
            category="frontend",
            severity="high",
            example_pass="Width/height on images. Aspect-ratio boxes. No layout shifts on load.",
            example_fail="Images without dimensions. Ads pushing content. Web fonts causing FOIT/FOUT shifts.",
        ),
        CheckItem(
            id="perf-inp",
            title="Interaction to Next Paint < 200ms",
            description="INP under 200ms. Break up long tasks, use web workers for heavy computation.",
            category="frontend",
            severity="high",
            example_pass="Buttons respond < 50ms. Heavy work in requestIdleCallback or web worker.",
            example_fail="Click → 500ms nothing → UI updates. Synchronous sort of 10k items on click.",
        ),
        CheckItem(
            id="error-boundaries",
            title="Error Handling & Boundaries",
            description="Graceful error states. Error boundaries in React. User-friendly error messages.",
            category="frontend",
            severity="high",
            example_pass="Try/catch around async. 'Something went wrong' fallback UI. Retry buttons.",
            example_fail="Unhandled promise rejections. Blank screens. Raw error objects shown to users.",
        ),
        CheckItem(
            id="bundle-size",
            title="Bundle Size Budget",
            description="JavaScript bundle under 200KB gzipped for initial load. Code-split routes.",
            category="frontend",
            severity="medium",
            example_pass="Initial JS < 200KB gzipped. Dynamic imports for routes. Tree-shaking configured.",
            example_fail="1.2MB initial bundle. Single bundle for all routes. Lodash imported as full library.",
        ),
        CheckItem(
            id="ssr-ssg",
            title="Rendering Strategy",
            description="Appropriate rendering: SSG for static, SSR for dynamic, ISR for semi-static.",
            category="frontend",
            severity="medium",
            example_pass="Marketing pages SSG. Dashboard SSR. Product listings ISR with 60s revalidation.",
            example_fail="Everything client-side rendered. No SSR for SEO-critical pages. No caching strategy.",
        ),
    ],
)

# ── Interaction Design ────────────────────────────────────────────────────────

interaction = CheckCategory(
    name="Interaction Design",
    icon="🖱️",
    description="Micro-interactions, feedback, and interface behavior patterns.",
    items=[
        CheckItem(
            id="loading-states",
            title="Loading States",
            description="Every async action shows feedback. Skeleton screens preferred over spinners.",
            category="interaction",
            severity="high",
            example_pass="Skeleton for content areas. Button spinner + disabled during submission.",
            example_fail="Click button → nothing happens for 3 seconds → page changes. No feedback.",
        ),
        CheckItem(
            id="error-messages",
            title="Error Message Clarity",
            description="Error messages explain what happened and how to fix it. Near the relevant field.",
            category="interaction",
            severity="high",
            example_pass="'Password must be at least 8 characters with one number.' Below the password field.",
            example_fail="'Invalid input' or 'Error 400'. No indication of which field failed.",
        ),
        CheckItem(
            id="confirm-destructive",
            title="Confirm Destructive Actions",
            description="Destructive actions (delete, cancel, remove) require explicit confirmation.",
            category="interaction",
            severity="high",
            example_pass="'Are you sure? This will permanently delete...' with Cancel/Delete options.",
            example_fail="Click trash icon → item gone. No undo. No confirmation.",
        ),
        CheckItem(
            id="empty-states",
            title="Empty States",
            description="Empty lists/data should guide users to first action, not just show 'No results'.",
            category="interaction",
            severity="medium",
            example_pass="'No projects yet. Create your first project →' with illustration and CTA.",
            example_fail="'No results found.' Blank screen with text only.",
        ),
        CheckItem(
            id="form-validation",
            title="Form Validation Timing",
            description="Validate on blur for format rules, on submit for required fields. Never just on submit.",
            category="interaction",
            severity="medium",
            example_pass="Email format checked on blur. Required fields flagged after submit attempt.",
            example_fail="All errors only shown after full submit. Or inline validation on every keystroke (too early).",
        ),
        CheckItem(
            id="undo",
            title="Undo / Reversibility",
            description="Provide undo for non-destructive actions. 'Undo' toast/snackbar for 5-10 seconds.",
            category="interaction",
            severity="medium",
            example_pass="'Item deleted' toast with 'Undo' button. Email restored within 10 seconds.",
            example_fail="Permanent deletion with no recourse. 'Are you sure?' but no recovery path.",
        ),
        CheckItem(
            id="touch-targets",
            title="Touch Target Sizing",
            description="Minimum 44×44px touch targets on mobile. Adequate spacing between tap targets.",
            category="interaction",
            severity="high",
            example_pass="Buttons 48px tall. 8px+ gap between adjacent tap targets on mobile.",
            example_fail="20px tall buttons. Tap targets 4px apart. Accidental taps guaranteed.",
        ),
        CheckItem(
            id="focus-management",
            title="Focus Management",
            description="Focus moves to new content on navigation. Modals trap focus. Focus restored on close.",
            category="interaction",
            severity="high",
            example_pass="Modal opens → focus in modal. Close → focus back to trigger. Skip links present.",
            example_fail="Modal opens but focus stays behind. Can tab out of open modal. No skip links.",
        ),
    ],
)

# ── Content & Copy ────────────────────────────────────────────────────────────

content = CheckCategory(
    name="Content & Copy",
    icon="✍️",
    description="Writing, messaging, and content strategy for interfaces.",
    items=[
        CheckItem(
            id="clear-hierarchy",
            title="Clear Content Hierarchy",
            description="Headline → summary → details. Users scan in F-pattern. Front-load important info.",
            category="content",
            severity="high",
            example_pass="H1: action-oriented. Lead paragraph: key benefit. Details below fold.",
            example_fail="Wall of text. No headings. Most important info buried in paragraph 4.",
        ),
        CheckItem(
            id="action-oriented",
            title="Action-Oriented Labels",
            description="Buttons and links describe what happens. Not 'OK' or 'Submit' but 'Create account'.",
            category="content",
            severity="high",
            example_pass="'Save changes', 'Delete project', 'Send invitation', 'Upgrade plan'",
            example_fail="'OK', 'Submit', 'Go', 'Click here', 'More', 'Proceed'",
        ),
        CheckItem(
            id="consistent-voice",
            title="Consistent Voice & Tone",
            description="Same voice across all UI copy. Define tone variations (neutral, success, error).",
            category="content",
            severity="low",
            example_pass="Friendly but professional. 'We couldn't save your changes' not 'Error 500'.",
            example_fail="Mix of formal ('Operation completed') and casual ('Oops! Whoopsie!').",
        ),
        CheckItem(
            id="help-text",
            title="Contextual Help Text",
            description="Help text where users need it, not in a separate FAQ. Explain non-obvious fields.",
            category="content",
            severity="medium",
            example_pass="'This will be visible to all team members' below a display name field.",
            example_fail="Complex form with no help text. Users guessing what fields mean.",
        ),
        CheckItem(
            id="error-recovery",
            title="Error Recovery Copy",
            description="Errors tell users what happened AND what to do next. Never just 'Something went wrong'.",
            category="content",
            severity="high",
            example_pass="'Connection failed. Check your internet and try again.' with Retry button.",
            example_fail="'Error 500'. 'An error occurred'. 'Something went wrong. Try again later.'",
        ),
    ],
)

# ── Mobile & Responsive ──────────────────────────────────────────────────────

mobile = CheckCategory(
    name="Mobile & Responsive",
    icon="📱",
    description="Mobile-first patterns, responsive behavior, and touch interfaces.",
    items=[
        CheckItem(
            id="mobile-first",
            title="Mobile-First Approach",
            description="Design for smallest viewport first, then enhance. Not desktop with mobile overrides.",
            category="mobile",
            severity="high",
            example_pass="Base styles for mobile. @media (min-width: md) adds complexity.",
            example_fail="Desktop design with !important mobile hacks. Horizontal scroll on phones.",
        ),
        CheckItem(
            id="responsive-images",
            title="Responsive Images",
            description="srcset and sizes for different resolutions. Appropriate image formats (WebP, AVIF).",
            category="mobile",
            severity="medium",
            example_pass="<picture> with WebP/AVIF. srcset for 1x, 2x, 3x. Lazy loading below fold.",
            example_fail="Single 4000px image served to all devices. No lazy loading. PNG for photos.",
        ),
        CheckItem(
            id="safe-areas",
            title="Safe Area Support",
            description="respect env(safe-area-inset-*) for notched devices. No content under status bar.",
            category="mobile",
            severity="medium",
            example_pass="padding-top: env(safe-area-inset-top). Full-bleed nav respects notch.",
            example_fail="Content behind status bar. Bottom nav under home indicator. iOS letterboxing.",
        ),
        CheckItem(
            id="viewport-meta",
            title="Viewport Meta Tag",
            description="Proper viewport meta tag. width=device-width, initial-scale=1.",
            category="mobile",
            severity="high",
            example_pass='<meta name="viewport" content="width=device-width, initial-scale=1">',
            example_fail="No viewport meta. user-scalable=no (accessibility issue). Fixed width=1200.",
        ),
        CheckItem(
            id="bottom-nav",
            title="Thumb Zone Navigation",
            description="Primary navigation reachable by thumb. Bottom nav on mobile, not hamburger-only.",
            category="mobile",
            severity="medium",
            example_pass="Bottom tab bar for 3-5 primary actions. Less-used items in overflow menu.",
            example_fail="All navigation in hamburger menu. Top navigation requiring stretch to reach.",
        ),
    ],
)

# ── Categories list ───────────────────────────────────────────────────────────

all_categories: list[CheckCategory] = [
    ux_laws,
    design_system,
    frontend,
    interaction,
    content,
    mobile,
]


def get_all_items() -> list[CheckItem]:
    """Flatten all categories into a single list of items."""
    items = []
    for cat in all_categories:
        items.extend(cat.items)
    return items


def get_items_by_category(category_name: str) -> list[CheckItem]:
    """Get items for a specific category."""
    for cat in all_categories:
        if cat.name == category_name:
            return cat.items
    return []


def get_severity_counts() -> dict[str, int]:
    """Count items by severity."""
    counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for item in get_all_items():
        counts[item.severity] = counts.get(item.severity, 0) + 1
    return counts

"""Valoric — the schema→code generation platform.

Built with Reflex. Paste your schema, get a full-stack app.

Pages:
    /           → Marketing landing page (spacious, aspirational)
    /app        → Product tool (dense, focused compiler)
    /pricing    → Pricing tiers
    /ux-audit   → UX audit checklist
"""

import reflex as rx
from reflex_valoric.compiler.kernels import kernels_list
from reflex_valoric.state import ValoricState
from reflex_valoric.ui import index, landing_page, pricing_page
from reflex_valoric.ux_audit.ui import ux_audit_page


app = rx.App(
    theme=rx.theme(appearance="light"),
    style={
        "font_family": "Inter, system-ui, sans-serif",
    },
)

# Pages
app.add_page(landing_page, route="/", title="Valoric — Paste your schema. Get a full-stack app.")
app.add_page(pricing_page, route="/pricing", title="Valoric — Pricing")
app.add_page(
    ux_audit_page,
    route="/ux-audit",
    title="Valoric UX Audit — Score your product against UX laws & best practices",
    description="Interactive checklist covering UX laws, design system checks, frontend engineering, accessibility, and more.",
)
app.add_page(
    lambda: index(kernels_list()),
    route="/app",
    title="Valoric — SQL to TypeScript in seconds",
    description="Paste your schema. Get typed code. SQL, Prisma, OpenAPI, GraphQL — all supported.",
    on_load=ValoricState.on_load,
)

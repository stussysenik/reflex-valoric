"""Valoric — the schema→code generation platform.

Built with Reflex. Paste your schema, get a full-stack app.
"""

import reflex as rx
from reflex_valoric.compiler.kernels import kernels_list
from reflex_valoric.ui import index
from reflex_valoric.landing import landing_page
from reflex_valoric.pricing import pricing_page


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
    lambda: index(kernels_list()),
    route="/app",
    title="Valoric — SQL to TypeScript in seconds",
    description="Paste your schema. Get typed code. SQL, Prisma, OpenAPI, GraphQL — all supported.",
)

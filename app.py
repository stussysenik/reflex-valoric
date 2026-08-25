"""Valoric — the schema→code generation platform.

Built with Reflex. Paste your schema, get typed code.
"""

import reflex as rx
from reflex_valoric.compiler.kernels import kernels_list
from reflex_valoric.ui import index


app = rx.App(
    theme=rx.theme(appearance="light"),
    style={
        "font_family": "Inter, system-ui, sans-serif",
    },
)

# Add the main page
app.add_page(
    lambda: index(kernels_list()),
    route="/",
    title="Valoric — SQL to TypeScript in seconds",
    description="Paste your schema. Get typed code. SQL, Prisma, OpenAPI, GraphQL — all supported.",
)

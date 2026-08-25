import reflex as rx

config = rx.Config(
    app_name="reflex_valoric",
    app_module="app",
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
    ],
)

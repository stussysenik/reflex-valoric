import reflex as rx

config = rx.Config(
    app_name="reflex_valoric",
    # Load secrets (.env.local) into the backend process environment —
    # without this, distill's NVIDIA_API_CREDENTIALS is never visible server-side.
    env_file=".env.local",
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
    ],
)

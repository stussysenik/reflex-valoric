"""Export helpers — client-side file download."""

from __future__ import annotations

import json

import reflex as rx


def download_content(content: str, filename: str) -> rx.event.EventSpec:
    """Trigger a client-side file download via browser blob."""
    escaped_content = json.dumps(content)
    escaped_filename = json.dumps(filename)
    return rx.call_script(
        f"""(() => {{
            const blob = new Blob([{escaped_content}], {{type: 'text/plain'}});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = {escaped_filename};
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }})()"""
    )

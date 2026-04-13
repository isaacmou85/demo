from __future__ import annotations

LIGHT = {
    "bg": "#f4f6f8",
    "surface": "#ffffff",
    "text": "#1b1f24",
    "muted_text": "#5d6673",
    "border": "#dce2e8",
    "primary": "#1f6feb",
    "personal": "#12a594",
    "work": "#f59f00",
    "danger": "#d1242f",
}

DARK = {
    "bg": "#0f141b",
    "surface": "#18212d",
    "text": "#e6edf3",
    "muted_text": "#9fb0c3",
    "border": "#2a3a4f",
    "primary": "#58a6ff",
    "personal": "#34d3bf",
    "work": "#ffbf4d",
    "danger": "#ff7b72",
}


def palette_for(mode: str) -> dict[str, str]:
    return DARK if mode == "dark" else LIGHT

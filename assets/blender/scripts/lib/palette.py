"""Palette — mirrors websitehemsedal/src/styles/tokens.css (root AGENTS.md, art A).

glTF COLOR_0 vertex colors are LINEAR; CSS hex values are sRGB.
Always convert with hex_to_linear_rgba() before writing color attributes,
otherwise the browser render will not match the CSS tokens.
"""

def _srgb_channel_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_color: str) -> tuple:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (
        _srgb_channel_to_linear(r),
        _srgb_channel_to_linear(g),
        _srgb_channel_to_linear(b),
        1.0,
    )


# Hex values from src/styles/tokens.css — keep in sync (AGENTS.md rule 6).
PALETTE = {
    "snow": "#e8edf2",
    "rock": "#3a4250",
    "grass": "#2d4a3e",
    "pine": "#1e332a",
    "valley": "#1a2028",
    "fog": "#2a3542",
    "sky_top": "#1c2836",
    "sky_hor": "#4a6076",
    "accent": "#e8a54b",
    "wood": "#4a3428",
    "ceramic": "#b08d6a",
    "cocoa": "#683b39",
}


def color(name: str) -> tuple:
    """Linear RGBA tuple for a palette entry."""
    return hex_to_linear_rgba(PALETTE[name])


def mix(a: tuple, b: tuple, t: float) -> tuple:
    """Linear interpolation between two RGBA tuples, t clamped to [0, 1]."""
    t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(4))


# Frozen lake ice — world map: "pale ice blue (mix of snow and sky-hor)".
ICE = mix(color("snow"), color("sky_hor"), 0.5)

# Derived terrain tints (vision brief 2026-12-25, mood: "blend" — warm tops,
# cool blue valley). Mixes of core tokens, same pattern as ICE above.
# Warm alpenglow tint for high snow — snow warmed by the low sun.
ALPENGLOW = mix(color("snow"), color("accent"), 0.22)
# Cool blue shade for low, flat valley snow — shadowed snow in the valley.
SNOW_SHADE = mix(color("snow"), color("sky_hor"), 0.45)

# Steam wisps above the hot chocolate — near-white with a faint cool tint.
STEAM = mix(color("snow"), color("sky_hor"), 0.12)
# Worn ceramic rim — glaze rubbed lighter toward the snow color.
CERAMIC_WEAR = mix(color("ceramic"), color("snow"), 0.35)
# Stone lightened for the chimney/foundation — weathered grey.
STONE = mix(color("rock"), color("snow"), 0.25)

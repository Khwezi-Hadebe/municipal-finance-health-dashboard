"""Design tokens for the dashboard. Every colour used in the UI is defined here.

Palette: ice blue (60% main), ocean (30% secondary), aqua green (10% accent).
Change the hex values below and the CSS, the charts and the Streamlit theme follow.
`.streamlit/config.toml` repeats four of them because Streamlit reads its theme from
that file; a test checks that the two stay in sync.
"""

from __future__ import annotations

# Palette
ICE_50 = "#F5FAFD"
ICE_100 = "#E8F4FA"
ICE_200 = "#D3E9F4"
ICE_300 = "#B8D9EA"
OCEAN_300 = "#8FB5CC"
OCEAN_500 = "#2A6F97"
OCEAN_700 = "#164B6E"
OCEAN_900 = "#0B2A42"
AQUA_300 = "#7FEBCB"
AQUA_500 = "#1FCB9C"
AQUA_600 = "#119E7A"
AQUA_800 = "#0B5E49"

# Roles
BACKGROUND = ICE_100
SURFACE = ICE_50
TEXT_PRIMARY = OCEAN_900
TEXT_SECONDARY = "#46627A"
ACCENT = AQUA_500
BORDER = "rgba(11, 42, 66, 0.10)"
GRID = "rgba(11, 42, 66, 0.08)"

# Charts: the metro in focus uses the accent; the others share one muted ocean tint.
SERIES_FOCUS = AQUA_500
SERIES_FOCUS_EDGE = AQUA_600
SERIES_OTHER = OCEAN_300
NORM_BAND = "rgba(31, 203, 156, 0.14)"
NORM_LINE = AQUA_600

# Typography
FONT_HEADING = "Space Grotesk"
FONT_BODY = "Inter"
FONT_STACK = f"'{FONT_BODY}', system-ui, -apple-system, 'Segoe UI', sans-serif"
HEADING_STACK = f"'{FONT_HEADING}', '{FONT_BODY}', system-ui, sans-serif"
GOOGLE_FONTS_URL = (
    "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600"
    "&family=Space+Grotesk:wght@500;600;700&display=swap"
)

# Shape and motion
RADIUS_CARD = "18px"
RADIUS_HERO = "26px"
TRANSITION = "180ms ease-out"


def css() -> str:
    """The page stylesheet, built from the tokens above."""
    return f"""
<style>
@import url('{GOOGLE_FONTS_URL}');

html, body, [class*="css"], .stApp, .stMarkdown, button, input, select {{
    font-family: {FONT_STACK};
    color: {TEXT_PRIMARY};
}}
.stApp {{
    background:
        radial-gradient(1100px 520px at 92% -8%, rgba(31, 203, 156, 0.10), transparent 60%),
        radial-gradient(900px 600px at -10% 10%, rgba(42, 111, 151, 0.12), transparent 55%),
        {BACKGROUND};
}}
.block-container {{ padding-top: 3.2rem; padding-bottom: 4rem; max-width: 1280px; }}
[data-testid="stHeader"] {{ background: transparent; }}
h1, h2, h3, h4 {{ font-family: {HEADING_STACK}; color: {TEXT_PRIMARY}; letter-spacing: -0.01em; }}

.hero {{
    position: relative;
    overflow: hidden;
    border-radius: {RADIUS_HERO};
    padding: 2.2rem 2.4rem;
    margin-bottom: 1.6rem;
    color: {ICE_50};
    background: linear-gradient(135deg, {OCEAN_900} 0%, {OCEAN_700} 55%, {OCEAN_500} 100%);
    box-shadow: 0 18px 48px rgba(11, 42, 66, 0.28);
}}
.hero::after {{
    content: "";
    position: absolute;
    width: 360px; height: 360px; right: -90px; top: -150px;
    background: radial-gradient(circle, rgba(31, 203, 156, 0.45), transparent 65%);
    filter: blur(8px);
}}
.hero h1 {{ color: {ICE_50}; font-size: 2.3rem; margin: 0 0 0.4rem 0; font-weight: 600; }}
.hero p {{ color: {ICE_200}; font-size: 1.02rem; max-width: 760px; margin: 0; line-height: 1.55; }}
.hero .eyebrow {{
    display: inline-block; margin-bottom: 0.9rem; padding: 0.25rem 0.75rem;
    border-radius: 999px; font-size: 0.78rem; letter-spacing: 0.06em; text-transform: uppercase;
    color: {OCEAN_900}; background: {AQUA_300};
}}
.hero .meta {{ margin-top: 1.1rem; font-size: 0.85rem; color: {OCEAN_300}; }}

.kpi-grid {{
    display: grid; gap: 1rem; margin: 0.4rem 0 1.4rem 0;
    grid-template-columns: repeat(3, minmax(0, 1fr));
}}
@media (max-width: 900px) {{ .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
@media (max-width: 560px) {{ .kpi-grid {{ grid-template-columns: 1fr; }} }}
.kpi-card {{
    border-radius: {RADIUS_CARD};
    padding: 1.05rem 1.15rem 1rem 1.15rem;
    background: rgba(245, 250, 253, 0.72);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid {BORDER};
    box-shadow: 0 6px 22px rgba(11, 42, 66, 0.06);
    transition: transform {TRANSITION}, box-shadow {TRANSITION};
}}
.kpi-card:hover {{ transform: translateY(-3px); box-shadow: 0 12px 30px rgba(11, 42, 66, 0.12); }}
.kpi-label {{ font-size: 0.82rem; color: {TEXT_SECONDARY}; margin-bottom: 0.35rem; }}
.kpi-value {{
    font-family: {HEADING_STACK}; font-size: 1.75rem; font-weight: 600; color: {TEXT_PRIMARY};
    line-height: 1.15;
}}
.kpi-norm {{ font-size: 0.78rem; color: {TEXT_SECONDARY}; margin-top: 0.4rem; }}
.kpi-delta {{ font-size: 0.78rem; color: {TEXT_SECONDARY}; margin-top: 0.15rem; }}

.badge {{
    display: inline-flex; align-items: center; gap: 0.35rem; margin-top: 0.6rem;
    padding: 0.18rem 0.6rem; border-radius: 999px; font-size: 0.74rem; font-weight: 500;
}}
.badge-meets {{ background: rgba(31, 203, 156, 0.18); color: {AQUA_800}; }}
.badge-outside {{ background: {OCEAN_700}; color: {ICE_50}; }}
.badge-missing {{ background: {ICE_200}; color: {TEXT_SECONDARY}; }}
.badge-check {{ background: transparent; color: {OCEAN_700}; border: 1px dashed {OCEAN_500}; }}

.panel {{
    border-radius: {RADIUS_CARD};
    padding: 1.2rem 1.4rem;
    background: rgba(245, 250, 253, 0.6);
    border: 1px solid {BORDER};
    margin-bottom: 1rem;
}}
.panel p {{ margin: 0.2rem 0; color: {TEXT_SECONDARY}; line-height: 1.55; }}
.panel code {{
    background: {ICE_200}; color: {OCEAN_900}; padding: 0.1rem 0.35rem; border-radius: 6px;
}}
.section-note {{ color: {TEXT_SECONDARY}; font-size: 0.9rem; margin: -0.3rem 0 0.8rem 0; }}

.stTabs [data-baseweb="tab-list"] {{ gap: 0.4rem; border-bottom: 1px solid {BORDER}; }}
.stTabs [data-baseweb="tab"] {{
    border-radius: 12px 12px 0 0; padding: 0.55rem 1rem; color: {TEXT_SECONDARY};
    transition: background {TRANSITION}, color {TRANSITION};
}}
.stTabs [data-baseweb="tab"]:hover {{ background: {ICE_200}; color: {TEXT_PRIMARY}; }}
.stTabs [aria-selected="true"] {{ color: {TEXT_PRIMARY}; }}
.stTabs [data-baseweb="tab-highlight"] {{ background: {ACCENT}; height: 3px; border-radius: 3px; }}

[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, {OCEAN_900} 0%, {OCEAN_700} 100%);
}}
[data-testid="stSidebar"] * {{ color: {ICE_100}; }}

a {{ color: {OCEAN_500}; }}
a:hover {{ color: {AQUA_600}; }}

@media (max-width: 640px) {{
    .hero {{ padding: 1.5rem 1.3rem; }}
    .hero h1 {{ font-size: 1.7rem; }}
}}
@media (prefers-reduced-motion: reduce) {{
    .kpi-card, .stTabs [data-baseweb="tab"] {{ transition: none; }}
    .kpi-card:hover {{ transform: none; }}
}}
</style>
"""

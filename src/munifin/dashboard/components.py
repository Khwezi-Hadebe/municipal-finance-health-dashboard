"""Small HTML building blocks for the dashboard. Every bit of text is escaped."""

from __future__ import annotations

from html import escape

from munifin.indicators import Indicator, Status

BADGE_CLASSES = {
    Status.MEETS: ("badge-meets", "✓"),
    Status.OUTSIDE: ("badge-outside", "!"),
    Status.NOT_REPORTED: ("badge-missing", "○"),
    Status.CHECK_DATA: ("badge-check", "?"),
}


def status_badge(status: Status) -> str:
    css_class, icon = BADGE_CLASSES[status]
    return (
        f'<span class="badge {css_class}"><span aria-hidden="true">{icon}</span>'
        f"{escape(status.value)}</span>"
    )


def hero(eyebrow: str, title: str, body: str, meta: str) -> str:
    return (
        '<section class="hero">'
        f'<span class="eyebrow">{escape(eyebrow)}</span>'
        f"<h1>{escape(title)}</h1>"
        f"<p>{escape(body)}</p>"
        f'<div class="meta">{escape(meta)}</div>'
        "</section>"
    )


def kpi_card(item: Indicator, value: float | None, previous: float | None) -> str:
    """One indicator for one metro and year: value, norm, status and change on last year."""
    status = item.assess(value)
    shown = item.format(value) if status is not Status.CHECK_DATA else "Check data"
    return (
        '<div class="kpi-card">'
        f'<div class="kpi-label">{escape(item.label)}</div>'
        f'<div class="kpi-value">{escape(shown)}</div>'
        f'<div class="kpi-norm">Norm: {escape(item.norm_text)}</div>'
        f'<div class="kpi-delta">{escape(change_text(item, value, previous))}</div>'
        f"{status_badge(status)}"
        "</div>"
    )


def kpi_grid(cards: list[str]) -> str:
    return '<div class="kpi-grid">' + "".join(cards) + "</div>"


def change_text(item: Indicator, value: float | None, previous: float | None) -> str:
    """Describe the change since last year in words, or say why there is none."""
    if (
        value is None
        or previous is None
        or not (item.is_plausible(value) and item.is_plausible(previous))
    ):
        return "No comparable figure for last year"
    difference = value - previous
    if item.unit == "days":
        amount = f"{abs(difference):,.0f} days"
    else:
        amount = f"{abs(difference) * 100:.1f} percentage points"
    if amount.startswith(("0 ", "0.0 ")):  # too small to show at this precision
        return "Unchanged on last year"
    direction = "Up" if difference > 0 else "Down"
    return f"{direction} {amount} on last year"


def panel(title: str, paragraphs: list[str]) -> str:
    """A soft card with a heading and plain paragraphs (escaped)."""
    body = "".join(f"<p>{escape(text)}</p>" for text in paragraphs)
    return f'<div class="panel"><h4>{escape(title)}</h4>{body}</div>'


def empty_state(title: str, body: str, commands: list[str]) -> str:
    code = "".join(f"<p><code>{escape(command)}</code></p>" for command in commands)
    return f'<div class="panel"><h4>{escape(title)}</h4><p>{escape(body)}</p>{code}</div>'

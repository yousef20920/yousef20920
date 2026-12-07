"""Generates assets/trace.svg: an animated profiler-style timeline for the profile README."""
from pathlib import Path

W, H = 840, 260
X0, X1 = 150, 820           # timeline area
TOP, ROW = 70, 38           # first track y, track spacing
CYCLE = 12                  # seconds per loop
SWEEP = 0.75                # fraction of the cycle the playhead takes to cross

TRACKS = ["main thread", "cuda stream 0", "agents", "me"]

# (track, start, end, label, color) with start/end as 0..1 of the timeline
BARS = [
    (0, 0.00, 0.22, "read a paper", "#38bdf8"),
    (0, 0.24, 0.48, "prototype", "#38bdf8"),
    (0, 0.50, 0.62, "it works?", "#f59e0b"),
    (0, 0.64, 1.00, "rewrite it properly", "#38bdf8"),
    (1, 0.08, 0.20, "matmul", "#22c55e"),
    (1, 0.22, 0.33, "softmax", "#22c55e"),
    (1, 0.35, 0.58, "int8 gemv", "#22c55e"),
    (1, 0.62, 0.74, "sync", "#ef4444"),
    (1, 0.78, 0.96, "flux trace", "#22c55e"),
    (2, 0.18, 0.40, "codev agent 1", "#a78bfa"),
    (2, 0.42, 0.56, "file claim", "#f472b6"),
    (2, 0.58, 0.86, "codev agent 2", "#a78bfa"),
    (3, 0.00, 0.10, "coffee", "#d6a36b"),
    (3, 0.12, 0.44, "debugging", "#64748b"),
    (3, 0.46, 0.54, "coffee", "#d6a36b"),
    (3, 0.56, 0.80, "debugging", "#64748b"),
    (3, 0.82, 1.00, "ship", "#22c55e"),
]


def pct(x: float) -> str:
    return f"{x * 100:.2f}%"


def bar_css(i: int, start: float, end: float) -> str:
    t0, t1 = start * SWEEP, end * SWEEP
    return (
        f"@keyframes g{i}{{0%,{pct(t0)}{{transform:scaleX(0)}}"
        f"{pct(t1)},93%{{transform:scaleX(1);opacity:1}}100%{{transform:scaleX(1);opacity:0}}}}"
        f".b{i}{{animation:g{i} {CYCLE}s linear infinite}}"
        f"@keyframes l{i}{{0%,{pct(t1)}{{opacity:0}}{pct(t1 + 0.01)},93%{{opacity:1}}100%{{opacity:0}}}}"
        f".l{i}{{animation:l{i} {CYCLE}s linear infinite}}"
    )


def main() -> None:
    span = X1 - X0
    css = [
        "text{font-family:'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace}",
        ".bar{transform-box:fill-box;transform-origin:left center}",
        f"@keyframes sweep{{0%{{transform:translateX(0)}}{pct(SWEEP)},100%{{transform:translateX({span}px)}}}}",
        f".head{{animation:sweep {CYCLE}s linear infinite}}",
        "@keyframes blink{50%{opacity:0}}.cursor{animation:blink 1s step-end infinite}",
    ]
    body = []
    for i, (track, s, e, label, color) in enumerate(BARS):
        css.append(bar_css(i, s, e))
        x, w = X0 + s * span, (e - s) * span - 3
        y = TOP + track * ROW
        body.append(
            f'<rect class="bar b{i}" x="{x:.1f}" y="{y}" width="{w:.1f}" height="24" rx="3" fill="{color}"/>'
            f'<text class="l{i}" x="{x + 6:.1f}" y="{y + 16}" font-size="11" fill="#0b1220">{label}</text>'
        )

    tracks = "".join(
        f'<text x="20" y="{TOP + i * ROW + 16}" font-size="12" fill="#94a3b8">{name}</text>'
        f'<line x1="{X0}" y1="{TOP + i * ROW + 30}" x2="{X1}" y2="{TOP + i * ROW + 30}" stroke="#1e293b"/>'
        for i, name in enumerate(TRACKS)
    )
    ticks = "".join(
        f'<line x1="{X0 + k * span / 8:.1f}" y1="56" x2="{X0 + k * span / 8:.1f}" y2="{TOP + len(TRACKS) * ROW}" stroke="#1e293b" stroke-dasharray="2 4"/>'
        for k in range(9)
    )
    bottom = TOP + len(TRACKS) * ROW

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>{''.join(css)}</style>
<rect width="{W}" height="{H}" rx="10" fill="#0b1220"/>
<text x="20" y="34" font-size="14" fill="#e2e8f0">$ flux profile --user yousef<tspan class="cursor" fill="#38bdf8"> _</tspan></text>
<text x="{X1}" y="34" font-size="11" fill="#64748b" text-anchor="end">where the time goes</text>
{ticks}{tracks}{''.join(body)}
<g class="head"><line x1="{X0}" y1="56" x2="{X0}" y2="{bottom}" stroke="#f8fafc" stroke-width="1.5" opacity="0.8"/></g>
<text x="20" y="{H - 14}" font-size="11" fill="#475569">recorded with Flux &#183; github.com/yousef20920</text>
</svg>
"""
    out = Path(__file__).resolve().parent.parent / "assets" / "trace.svg"
    out.parent.mkdir(exist_ok=True)
    out.write_text(svg)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

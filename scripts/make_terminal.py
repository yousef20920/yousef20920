"""Generates assets/terminal.svg: an animated terminal session that introduces me."""
from pathlib import Path

W = 820
LINE_H = 24
TOP = 62
CHAR_W = 8.6           # approx width of one 14px monospace character
TYPE_SPEED = 0.06      # seconds per typed character
CYCLE = 22             # seconds per loop

# (kind, text): "cmd" lines are typed, "out" lines appear at once, "gap" adds a pause
SESSION = [
    ("cmd", "whoami"),
    ("out", "yousef. i like knowing how things work one layer down."),
    ("gap", 0.6),
    ("cmd", "history | grep worked-on"),
    ("out", "  cloud routers and gpu packet classification at cisco"),
    ("out", "  audio + video deepfake detection research"),
    ("out", "  profilers, recommenders, and tools for ai coding agents"),
    ("gap", 0.6),
    ("cmd", "cat ~/interests"),
    ("out", "  gpu kernels  .  inference  .  ml systems  .  local llms"),
    ("gap", 0.6),
    ("cmd", "echo $STATUS"),
    ("out", "  currently: m.s. at georgia tech, building things on weekends"),
]


def pct(t: float) -> str:
    return f"{t / CYCLE * 100:.2f}%"


def main() -> None:
    css = [
        "text{font-family:'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace;font-size:14px}",
        "@keyframes blink{50%{opacity:0}}",
    ]
    body = []
    t = 0.8
    row = 0
    end_hold = CYCLE - 0.8

    for i, (kind, value) in enumerate(SESSION):
        if kind == "gap":
            t += value
            continue
        y = TOP + row * LINE_H
        if kind == "cmd":
            n = len(value)
            dur = n * TYPE_SPEED
            dist = 22 + n * CHAR_W
            # A background-colored cover slides right in steps, one character at a time.
            css.append(
                f"@keyframes c{i}{{0%,{pct(t)}{{transform:translateX(0);animation-timing-function:steps({n})}}"
                f"{pct(t + dur)},100%{{transform:translateX({dist:.0f}px)}}}}"
                f".c{i}{{animation:c{i} {CYCLE}s linear infinite}}"
            )
            css.append(
                f"@keyframes v{i}{{0%,{pct(t - 0.01)}{{opacity:0}}{pct(t)},{pct(end_hold)}{{opacity:1}}100%{{opacity:0}}}}"
                f".v{i}{{animation:v{i} {CYCLE}s linear infinite}}"
            )
            body.append(
                f'<g class="v{i}"><text x="24" y="{y}" fill="#22c55e">~</text>'
                f'<text x="40" y="{y}" fill="#38bdf8">$</text>'
                f'<text x="58" y="{y}" fill="#e2e8f0">{value}</text>'
                f'<rect class="c{i}" x="56" y="{y - 16}" width="{W}" height="22" fill="#0b1220"/></g>'
            )
            t += dur + 0.35
        else:
            css.append(
                f"@keyframes v{i}{{0%,{pct(t)}{{opacity:0}}{pct(t + 0.05)},{pct(end_hold)}{{opacity:1}}100%{{opacity:0}}}}"
                f".v{i}{{animation:v{i} {CYCLE}s linear infinite}}"
            )
            body.append(f'<text class="v{i}" x="24" y="{y}" fill="#94a3b8">{value}</text>')
            t += 0.25
        row += 1

    assert t < end_hold - 2, f"session too long for cycle: {t:.1f}s"

    y = TOP + row * LINE_H
    css.append(
        f"@keyframes cur{{0%,{pct(t)}{{opacity:0}}{pct(t + 0.01)},{pct(end_hold)}{{opacity:1}}100%{{opacity:0}}}}"
        f".cur{{animation:cur {CYCLE}s linear infinite}}.cur rect{{animation:blink 1s step-end infinite}}"
    )
    body.append(
        f'<g class="cur"><text x="24" y="{y}" fill="#22c55e">~</text>'
        f'<text x="40" y="{y}" fill="#38bdf8">$</text>'
        f'<rect x="58" y="{y - 14}" width="9" height="18" fill="#e2e8f0"/></g>'
    )

    h = y + 30
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">
<style>{''.join(css)}</style>
<rect width="{W}" height="{h}" rx="10" fill="#0b1220"/>
<rect width="{W}" height="32" rx="10" fill="#111a2e"/><rect y="22" width="{W}" height="10" fill="#111a2e"/>
<circle cx="20" cy="16" r="6" fill="#ef4444"/><circle cx="40" cy="16" r="6" fill="#f59e0b"/><circle cx="60" cy="16" r="6" fill="#22c55e"/>
<text x="{W / 2}" y="21" fill="#64748b" text-anchor="middle" style="font-size:12px">yousef@github: ~</text>
{''.join(body)}
</svg>
"""
    out = Path(__file__).resolve().parent.parent / "assets" / "terminal.svg"
    out.parent.mkdir(exist_ok=True)
    out.write_text(svg)
    print(f"wrote {out} ({t:.1f}s of typing)")


if __name__ == "__main__":
    main()

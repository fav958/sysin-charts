"""
SysIN-branded chart from SysIN R&D report data (OWID style), for Musa Obed's X posts.

Usage:
  python3 make_report_chart.py spec.json --out charts/2026-11/2026-11-30-some-chart.png

The spec is a JSON file. Every number in it must be copied from a SysIN report page.

Common fields:
  "type":     "line" | "hbar" | "columns"
  "title":    headline that states the finding; words in *asterisks* are drawn in SysIN indigo
  "subtitle": what is measured, units and years
  "unit":     {"prefix": "₦", "suffix": "%", "decimals": 1}   (all optional)
  "source":   e.g. "SysIN Insights, Financial Inclusion Report 2026 (World Bank Global Findex)."
  "note":     optional short note shown under the source

type "line"     (a trend over time, 1–3 series):
  "series": [{"name": "Has an account", "points": {"2011": 29.7, "2014": 44.4}}, ...]
type "hbar"     (ranking or comparison across categories, up to 15 bars, sorted largest first; set "sort": false to keep the given order, first bar on top):
  "bars": [{"label": "Lagos", "value": 12.3, "highlight": true}, ...]
type "columns"  (a few groups, e.g. two survey rounds or 3–6 categories, up to 3 series):
  "groups": ["2012/13", "2023/24"],
  "series": [{"name": "Men", "values": [100, 200]}, {"name": "Women", "values": [80, 150]}]

Prints the numbers it drew as JSON, so the post text can quote the same figures.
"""
import argparse, glob, json, os, sys, textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import matplotlib.ticker as mt
from matplotlib import font_manager as fm

try:
    plt.rcParams["text.parse_math"] = False   # so "$" and "₦" never trigger math mode
except KeyError:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
INDIGO, LIGHT, NAVY = "#4343D6", "#8B8CE8", "#0F142B"
INK, MUTED, FAINT, GRID, PALE = "#0F142B", "#5B5F6E", "#8A8E9C", "#D9DBE2", "#C9CAF3"
SERIES_COLORS = [INDIGO, LIGHT, NAVY]

for f in glob.glob("/usr/share/fonts/**/*.[ot]tf", recursive=True):
    if "Lora" in f or "Inter" in f:
        try:
            fm.fontManager.addfont(f)
        except Exception:
            pass
SERIF, SANS = "Lora", "Inter"
W = H = 8
DPI = 200


def fmt(v, unit, short=False):
    p, s = unit.get("prefix", ""), unit.get("suffix", "")
    d = unit.get("decimals", 1)
    a = abs(v)
    if not s and a >= 1e12:
        txt = f"{v/1e12:.{2 if short else 2}f}tn"
    elif not s and a >= 1e9:
        txt = f"{v/1e9:.{1 if short else 2}f}bn"
    elif not s and a >= 1e6:
        txt = f"{v/1e6:.{0 if short else 1}f}m"
    elif not s and a >= 1e4:
        txt = f"{v:,.0f}"
    else:
        txt = f"{v:,.{0 if short and v == int(v) else d}f}"
    return f"{'-' if v < 0 else ''}{p}{txt.lstrip('-')}{s}"


def header(fig, spec):
    r = fig.canvas.get_renderer()
    y = 0.915
    for line in textwrap.wrap(spec["title"], width=30, break_on_hyphens=False)[:3]:
        x = 0.06
        for i, part in enumerate(line.split("*")):
            if not part:
                continue
            t = fig.text(x, y, part, fontsize=25, family=SERIF, color=INDIGO if i % 2 else INK, va="baseline")
            x += t.get_window_extent(renderer=r).width / (W * DPI)
        y -= 0.05
    y -= 0.008
    for line in textwrap.wrap(spec.get("subtitle", ""), width=62)[:2]:
        fig.text(0.06, y, line, fontsize=12.5, family=SANS, color=MUTED, va="baseline")
        y -= 0.027
    logo = mpimg.imread(os.path.join(HERE, "assets", "sysin-logo.png"))
    lw = 0.26
    lh = lw * logo.shape[0] / logo.shape[1]
    lax = fig.add_axes([0.94 - lw, 0.94 - lh, lw, lh])
    lax.imshow(logo)
    lax.set_axis_off()
    return y - 0.035


def footer(fig, spec):
    r = fig.canvas.get_renderer()
    fig.add_artist(plt.Line2D([0.06, 0.94], [0.1, 0.1], color=GRID, lw=1))
    t0 = fig.text(0.06, 0.072, "Data source: ", fontsize=10.5, fontweight="bold", family=SANS, color=FAINT, va="baseline")
    x1 = 0.06 + t0.get_window_extent(renderer=r).width / (W * DPI)
    fig.text(x1, 0.072, textwrap.shorten(spec["source"], 95), fontsize=10.5, family=SANS, color=FAINT, va="baseline")
    fig.text(0.06, 0.048, ("Chart by SysIN Insights. " + spec.get("note", "")).strip(), fontsize=10.5,
             family=SANS, color=FAINT, va="baseline")
    fig.text(0.94, 0.022, "Sysinafrica.com // nigeriamacromonitor.com", fontsize=10.5, family=SANS,
             color=INDIGO, fontweight="bold", va="baseline", ha="right")


def style(ax):
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_family(SANS); lab.set_fontsize(12); lab.set_color(MUTED)
    ax.tick_params(length=0, pad=8)
    for s in ax.spines.values():
        s.set_visible(False)


def value_axis(ax, lo, hi, unit, axis="y"):
    loc = mt.MaxNLocator(nbins=5, steps=[1, 2, 2.5, 5, 10])
    ticks = [t for t in loc.tick_values(lo, hi) if lo <= t <= hi]
    labels = [fmt(t, unit, short=True) if t else "0" for t in ticks]
    if axis == "y":
        ax.set_yticks(ticks); ax.set_yticklabels(labels)
        for t in ticks:
            ax.axhline(t, color=GRID, lw=1, ls=(0, (4, 4)), zorder=0)
    else:
        ax.set_xticks(ticks); ax.set_xticklabels(labels)
        for t in ticks:
            ax.axvline(t, color=GRID, lw=1, ls=(0, (4, 4)), zorder=0)


def draw_line(fig, ax, spec, unit):
    series = spec["series"][:3]
    allx = sorted({int(x) for s in series for x in s["points"]})
    allv = [v for s in series for v in s["points"].values()]
    lo = min(0, min(allv))
    hi = max(allv) * 1.18
    ax.set_ylim(lo, hi)
    span = allx[-1] - allx[0]
    ax.set_xlim(allx[0] - span * 0.03, allx[-1] + span * (0.34 if len(series) > 1 else 0.12))
    ends = []
    for i, s in enumerate(series):
        pts = sorted((int(x), v) for x, v in s["points"].items())
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        c = SERIES_COLORS[i]
        if len(series) == 1:
            ax.fill_between(xs, ys, lo, color=c, alpha=0.07, lw=0, zorder=1)
        ax.plot(xs, ys, color=c, lw=3.2, zorder=3, solid_capstyle="round")
        ax.scatter(xs, ys, s=46, color=c, edgecolor="white", linewidth=1.6, zorder=4)
        # label first values: above the point, or below it if another series starts just above
        others = [sorted((int(k), v) for k, v in o["points"].items())[0][1] for o in series if o is not s]
        clash = any(0 < o - ys[0] < (hi - lo) * 0.12 for o in others)
        off = -(hi - lo) * 0.035 if clash else (hi - lo) * 0.035
        ax.text(xs[0], ys[0] + off, fmt(ys[0], unit), fontsize=11.5, family=SANS,
                color=c, ha="center", va="top" if clash else "bottom", fontweight="bold")
        ends.append([xs[-1], ys[-1], s["name"], c])
    # end labels, nudged apart so they never overlap
    ends.sort(key=lambda e: e[1])
    gap = (hi - lo) * 0.075
    for j in range(1, len(ends)):
        if ends[j][1] - ends[j - 1][1] < gap:
            ends[j][1] = ends[j - 1][1] + gap
    for x, yv, name, c in ends:
        real = [s for s in series if s["name"] == name][0]
        last = sorted((int(k), v) for k, v in real["points"].items())[-1][1]
        label = f"{fmt(last, unit)}" + (f"  {name}" if len(series) > 1 else "")
        ax.text(x + span * 0.025, yv, label, fontsize=12, family=SANS, color=c, fontweight="bold", va="center")
    value_axis(ax, lo, hi, unit)
    ax.set_xticks(allx)
    ax.axhline(lo, color="#B5B8C2", lw=1.2)
    return {s["name"]: s["points"] for s in series}


def draw_hbar(fig, ax, spec, unit):
    bars = sorted(spec["bars"][:15], key=lambda b: b["value"]) if spec.get("sort", True) else list(reversed(spec["bars"][:15]))
    labels = [b["label"] for b in bars]
    vals = [b["value"] for b in bars]
    any_hi = any(b.get("highlight") for b in bars)
    colors = [INDIGO if (b.get("highlight") or not any_hi) else PALE for b in bars]
    ypos = range(len(bars))
    ax.barh(ypos, vals, color=colors, height=0.68, zorder=2)
    hi = max(vals) * 1.16
    lo = min(0, min(vals) * 1.16)
    ax.set_xlim(lo, hi)
    for y, v, b in zip(ypos, vals, bars):
        ax.text(v + (hi - lo) * 0.012, y, fmt(v, unit), va="center", fontsize=11.5, family=SANS,
                color=INK if b.get("highlight") else MUTED, fontweight="bold" if b.get("highlight") else "normal")
    ax.set_yticks(list(ypos)); ax.set_yticklabels(labels)
    ax.set_xticks([])
    ax.axvline(0, color="#B5B8C2", lw=1.2)
    style(ax)
    for lab, b in zip(ax.get_yticklabels(), bars):
        if b.get("highlight"):
            lab.set_color(INK); lab.set_fontweight("bold")
    return {b["label"]: b["value"] for b in bars}


def draw_columns(fig, ax, spec, unit):
    groups, series = spec["groups"], spec["series"][:3]
    n = len(series)
    width = 0.72 / n
    allv = [v for s in series for v in s["values"]]
    hi = max(allv) * 1.2
    lo = min(0, min(allv) * 1.2)
    ax.set_ylim(lo, hi)
    for i, s in enumerate(series):
        xs = [g + (i - (n - 1) / 2) * width for g in range(len(groups))]
        ax.bar(xs, s["values"], width=width * 0.92, color=SERIES_COLORS[i], zorder=2, label=s["name"])
        for x, v in zip(xs, s["values"]):
            ax.text(x, v + (hi - lo) * 0.015, fmt(v, unit), ha="center", va="bottom", fontsize=11.5,
                    family=SANS, color=INK, fontweight="bold")
    ax.set_xticks(range(len(groups))); ax.set_xticklabels(groups)
    value_axis(ax, lo, hi, unit)
    ax.axhline(0, color="#B5B8C2", lw=1.2)
    if n > 1:
        leg = ax.legend(loc="upper left", frameon=False, prop={"family": SANS, "size": 11.5}, ncol=n)
        for t in leg.get_texts():
            t.set_color(MUTED)
    return {s["name"]: dict(zip(groups, s["values"])) for s in series}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    unit = spec.get("unit", {})
    fig = plt.figure(figsize=(W, H), dpi=DPI, facecolor="white")
    plot_top = header(fig, spec)
    left = 0.27 if spec["type"] == "hbar" else 0.12
    ax = fig.add_axes([left, 0.17, 0.94 - left - (0.04 if spec["type"] == "hbar" else 0), plot_top - 0.17])
    drawn = {"line": draw_line, "hbar": draw_hbar, "columns": draw_columns}[spec["type"]](fig, ax, spec, unit)
    style(ax)
    footer(fig, spec)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    fig.savefig(a.out, dpi=DPI, facecolor="white")
    print(json.dumps({"out": a.out, "type": spec["type"], "data": drawn}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

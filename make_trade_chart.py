"""
SysIN-branded trade chart from OEC data (OWID-style), for Musa Obed's X posts.

Usage:
  python3 make_trade_chart.py --hs4 20801 --name "cashews and brazil nuts" \
      --title "Nigeria's *cashew* exports have tripled since 2010" \
      --out charts/2026-11/2026-11-30-cashews.png

- Words wrapped in *asterisks* in --title are drawn in SysIN indigo.
- Pulls Nigeria's exports of one HS4 product from the OEC API (BACI, HS 1992),
  2005-2024, plus the top buying countries in the latest year.
- Prints the data it used as JSON, so the post text can quote the same numbers.
"""
import argparse, glob, json, os, sys, textwrap, urllib.request

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib import font_manager as fm

HERE = os.path.dirname(os.path.abspath(__file__))
API = "https://api-v2.oec.world/tesseract/data.jsonrecords"
INDIGO, LIGHT, INK, MUTED, FAINT, GRID = "#4343D6", "#8B8CE8", "#0F142B", "#5B5F6E", "#8A8E9C", "#D9DBE2"

for f in glob.glob("/usr/share/fonts/**/*.[ot]tf", recursive=True):
    if "Lora" in f or "Inter" in f:
        try:
            fm.fontManager.addfont(f)
        except Exception:
            pass
SERIF, SANS = "Lora", "Inter"


def oec(params):
    q = "&".join(f"{k}={v}" for k, v in params.items())
    import subprocess
    out = subprocess.run(["curl", "-s", "-m", "60", f"{API}?{q}"], capture_output=True, text=True, check=True).stdout
    return json.loads(out)["data"]


def fmt_usd(v):
    return f"${v/1e9:.2f}bn" if v >= 1e9 else f"${v/1e6:.0f}m" if v >= 1e7 else f"${v/1e6:.1f}m"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hs4", required=True)
    ap.add_argument("--name", required=True, help="product name, lowercase, as used in the post")
    ap.add_argument("--title", required=True)
    ap.add_argument("--subtitle", default=None)
    ap.add_argument("--start", type=int, default=2005)
    ap.add_argument("--end", type=int, default=2024)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    years = ",".join(str(y) for y in range(a.start, a.end + 1))
    series = oec({"cube": "trade_i_baci_a_92", "measures": "Trade+Value", "drilldowns": "Year",
                  "Exporter+Country": "afnga", "HS4": a.hs4, "Year": years})
    series = sorted(((int(r["Year"]), r["Trade Value"]) for r in series), key=lambda x: x[0])
    if len(series) < 5:
        sys.exit("Not enough years of data for this product; pick another.")
    buyers = oec({"cube": "trade_i_baci_a_92", "measures": "Trade+Value", "drilldowns": "Importer+Country",
                  "Exporter+Country": "afnga", "HS4": a.hs4, "Year": str(series[-1][0])})
    buyers = sorted(((r["Importer Country"], r["Trade Value"]) for r in buyers), key=lambda x: -x[1])[:3]

    xs = [y for y, _ in series]
    ys = [v / 1e6 for _, v in series]
    peak_y, peak_v = max(series, key=lambda s: s[1])
    first_y, first_v = series[0]
    last_y, last_v = series[-1]

    W = H = 8
    fig = plt.figure(figsize=(W, H), dpi=200, facecolor="white")
    r = fig.canvas.get_renderer()

    # Title (wrapped), with *highlighted* words in indigo
    lines = textwrap.wrap(a.title, width=30)[:3]
    y = 0.915
    for line in lines:
        x = 0.06
        parts = line.split("*")
        for i, p in enumerate(parts):
            if not p:
                continue
            t = fig.text(x, y, p, fontsize=25, family=SERIF, color=INDIGO if i % 2 else INK, va="baseline")
            x += t.get_window_extent(renderer=r).width / (W * 200)
        y -= 0.05
    sub = a.subtitle or f"Value of Nigeria's exports of {a.name}, in US dollars, {xs[0]}–{xs[-1]}."
    y -= 0.008
    for line in textwrap.wrap(sub, width=62)[:2]:
        fig.text(0.06, y, line, fontsize=12.5, family=SANS, color=MUTED, va="baseline")
        y -= 0.027
    plot_top = y - 0.035

    logo = mpimg.imread(os.path.join(HERE, "assets", "sysin-logo.png"))
    lw = 0.26
    lh = lw * logo.shape[0] / logo.shape[1]
    lax = fig.add_axes([0.94 - lw, 0.94 - lh, lw, lh])
    lax.imshow(logo)
    lax.set_axis_off()

    ax = fig.add_axes([0.12, 0.17, 0.82, plot_top - 0.17])
    ymax = max(ys) * 1.28
    ax.set_xlim(xs[0] - 0.6, xs[-1] + 0.6)
    ax.set_ylim(0, ymax)
    ax.fill_between(xs, ys, color=INDIGO, alpha=0.07, zorder=1, linewidth=0)
    ax.plot(xs, ys, color=INDIGO, lw=3.2, zorder=3, solid_capstyle="round")
    for (yy, vv) in [(peak_y, peak_v), (last_y, last_v), (first_y, first_v)]:
        ax.scatter([yy], [vv / 1e6], s=70, color=INDIGO, edgecolor="white", linewidth=2, zorder=4)

    import matplotlib.ticker as mt
    loc = mt.MaxNLocator(nbins=5, steps=[1, 2, 2.5, 5, 10])
    ax.yaxis.set_major_locator(loc)
    ticks = [t for t in loc.tick_values(0, ymax) if 0 <= t <= ymax]
    ax.set_yticks(ticks)
    ax.set_yticklabels(["0" if t == 0 else (f"${t/1000:g}bn" if t >= 1000 else f"${t:g}m") for t in ticks])
    for t in ticks:
        ax.axhline(t, color=GRID, lw=1, ls=(0, (4, 4)), zorder=0)
    ax.axhline(0, color="#B5B8C2", lw=1.2)
    step = 5 if len(xs) > 12 else 2
    xt = [x for x in xs if (x - xs[0]) % step == 0]
    if xs[-1] not in xt:
        xt.append(xs[-1])
    ax.set_xticks(xt)
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_family(SANS); lab.set_fontsize(12); lab.set_color(MUTED)
    ax.tick_params(length=0, pad=8)
    for s in ax.spines.values():
        s.set_visible(False)

    def note(xp, yp, head, body, ha):
        ax.text(xp, yp, head, fontsize=12, fontweight="bold", family=SANS, color=INDIGO, ha=ha, va="baseline")
        ax.text(xp, yp - ymax * 0.05, body, fontsize=12, family=SANS, color=INK, ha=ha, va="baseline")

    if peak_y != last_y and xs[-1] - peak_y <= 5:
        # Peak close to the end: one combined note to the left of the peak, clear of the line
        ax.text(peak_y - 0.4, peak_v / 1e6, f"Peak: {fmt_usd(peak_v)} in {peak_y}", fontsize=12,
                fontweight="bold", family=SANS, color=INDIGO, ha="right", va="center")
        ax.text(peak_y - 0.4, peak_v / 1e6 - ymax * 0.06, f"{last_y}: {fmt_usd(last_v)} (vs {fmt_usd(first_v)} in {first_y})".replace("$", r"\$"),
                fontsize=12, family=SANS, color=INK, ha="right", va="center")
    else:
        if peak_y != last_y:
            ha = "left" if peak_y < (xs[0] + xs[-1]) / 2 else "right"
            note(peak_y + (0.3 if ha == "left" else -0.3), peak_v / 1e6 + ymax * 0.1,
                 f"Peak: {fmt_usd(peak_v)}", f"in {peak_y}", ha)
        note(xs[-1], max(ys[-5:]) + ymax * 0.12,
             f"{last_y}: {fmt_usd(last_v)}", f"vs {fmt_usd(first_v)} in {first_y}", "right")

    # Top buyers box (bottom right of plot)
    by = ymax * 0.97 if peak_y == last_y else ymax * 0.97
    bx = xs[0] + 0.2 if not (peak_y < (xs[0] + xs[-1]) / 2) else xs[0] + (xs[-1] - xs[0]) * 0.36
    ax.text(bx, by, f"Top buyers, {last_y}", fontsize=11.5, fontweight="bold", family=SANS, color=MUTED, va="top")
    for i, (c, v) in enumerate(buyers):
        ax.text(bx, by - ymax * 0.055 * (i + 1), f"{c}: {fmt_usd(v)}", fontsize=11.5, family=SANS, color=MUTED, va="top")

    fig.add_artist(plt.Line2D([0.06, 0.94], [0.1, 0.1], color=GRID, lw=1))
    t0 = fig.text(0.06, 0.072, "Data source: ", fontsize=10.5, fontweight="bold", family=SANS, color=FAINT, va="baseline")
    x1 = 0.06 + t0.get_window_extent(renderer=r).width / (W * 200)
    fig.text(x1, 0.072, "OEC (BACI, HS 1992), partner-reported trade. Values in current US$.",
             fontsize=10.5, family=SANS, color=FAINT, va="baseline")
    fig.text(0.06, 0.048, "Chart by SysIN Insights.", fontsize=10.5, family=SANS, color=FAINT, va="baseline")
    fig.text(0.94, 0.022, "Sysinafrica.com // nigeriamacromonitor.com", fontsize=10.5, family=SANS,
             color=INDIGO, fontweight="bold", va="baseline", ha="right")

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    fig.savefig(a.out, dpi=200, facecolor="white")
    print(json.dumps({"out": a.out, "series_usd": dict(series), "first": [first_y, first_v],
                      "peak": [peak_y, peak_v], "latest": [last_y, last_v],
                      "top_buyers_latest": buyers}, indent=1))


if __name__ == "__main__":
    main()

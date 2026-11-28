import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, Rectangle
import glob

# Fonts
for f in glob.glob("/usr/share/fonts/**/*.[ot]tf", recursive=True):
    if any(k in f for k in ["Lora", "Inter"]):
        try:
            fm.fontManager.addfont(f)
        except Exception:
            pass
SERIF = "Lora"
SANS = "Inter"

INDIGO = "#4343D6"   # banked (SysIN brand indigo)
AMBER = "#8B8CE8"    # unbanked (light SysIN indigo)
INK = "#0F142B"     # SysIN navy
MUTED = "#5B5F6E"
FAINT = "#8A8E9C"
GRID = "#D9DBE2"
NAVY = "#0F142B"

# Data: SysIN Insights, Financial Inclusion Report 2026 (World Bank Global Findex 2025)
years = [2011, 2014, 2017, 2021, 2024]
banked = [27.5, 44.7, 43.4, 55.4, 84.4]
unbanked = [65.1, 55.9, 65.8, 67.0, 48.9]

W = H = 8  # inches, 200 dpi -> 1600 x 1600
fig = plt.figure(figsize=(W, H), dpi=200, facecolor="white")

# ---- Header -------------------------------------------------------------
def colored_line(y, parts, size, weight="bold", family=SERIF):
    """Draw a line of text made of (text, color) parts, left-aligned at x=0.06."""
    x = 0.06
    r = fig.canvas.get_renderer()
    for text, color in parts:
        t = fig.text(x, y, text, fontsize=size, fontweight=weight, family=family,
                     color=color, va="baseline", ha="left")
        bb = t.get_window_extent(renderer=r)
        x += bb.width / (W * 200)
    return x

colored_line(0.915, [("Banked", INDIGO), (" Nigerians now", INK)], 25)
colored_line(0.865, [("outnumber the ", INK), ("unbanked", AMBER)], 25)

fig.text(0.06, 0.822, "Adults aged 15+ with and without an account at a bank or",
         fontsize=12.5, family=SANS, color=MUTED, va="baseline")
fig.text(0.06, 0.796, "mobile-money provider, in millions. Survey years only.",
         fontsize=12.5, family=SANS, color=MUTED, va="baseline")

# SysIN Insights logo (top right)
import matplotlib.image as mpimg
logo = mpimg.imread("/mnt/user-data/uploads/2c03852e-image.png")
lw = 0.30; lh = lw * logo.shape[0] / logo.shape[1]
ax_logo = fig.add_axes([0.94 - lw, 0.935 - lh, lw, lh])
ax_logo.imshow(logo)
ax_logo.set_axis_off()

# ---- Plot ---------------------------------------------------------------
ax = fig.add_axes([0.12, 0.18, 0.82, 0.58])
ax.set_xlim(2009.8, 2025.2)
ax.set_ylim(0, 95)

for y in range(0, 100, 20):
    ax.axhline(y, color=GRID, lw=1, ls=(0, (4, 4)), zorder=0)
ax.axhline(0, color="#B5B8C2", lw=1.2, zorder=1)

ax.plot(years, unbanked, color=AMBER, lw=3.2, zorder=3, solid_capstyle="round")
ax.plot(years, banked, color=INDIGO, lw=3.2, zorder=3, solid_capstyle="round")
# markers at observed survey years, with a white ring
ax.scatter(years, unbanked, s=70, color=AMBER, edgecolor="white", linewidth=2, zorder=4)
ax.scatter(years, banked, s=70, color=INDIGO, edgecolor="white", linewidth=2, zorder=4)

ax.set_yticks(range(0, 100, 20))
ax.set_yticklabels(["0"] + [f"{v}M" for v in range(20, 100, 20)])
ax.set_xticks(years)
for lab in ax.get_xticklabels() + ax.get_yticklabels():
    lab.set_family(SANS)
    lab.set_fontsize(12)
    lab.set_color(MUTED)
ax.tick_params(length=0, pad=8)
for s in ax.spines.values():
    s.set_visible(False)

# Direct labels and annotations (text stays in text inks; colored lead word carries identity)
def ann(xy, xytext, bold, rest, color, ha="left"):
    ax.annotate("", xy=xy, xytext=xytext,
                arrowprops=dict(arrowstyle="-|>", color=FAINT, lw=1.1,
                                connectionstyle="arc3,rad=-0.25", shrinkA=2, shrinkB=7,
                                mutation_scale=10))

# Unbanked peak, 2021
ax.text(2015.2, 82.0, "Without an account", color=AMBER, fontsize=12.5,
        fontweight="bold", family=SANS, ha="left", va="baseline")
ax.text(2015.2, 77.2, "peaked at 67.0 million in 2021", color=INK, fontsize=12.5,
        family=SANS, ha="left", va="baseline")
ann((2021, 67.0), (2019.3, 76.0), "", "", AMBER)

# Banked 2024
ax.text(2015.6, 91.0, "", fontsize=1)
ax.text(2024.0, 91.5, "With an account: 84.4 million", color=INDIGO, fontsize=12.5,
        fontweight="bold", family=SANS, ha="right", va="baseline")
ax.text(2024.0, 86.9, "in 2024, three times 2011", color=INK, fontsize=12.5,
        family=SANS, ha="right", va="baseline")

# Early labels on the lines
ax.text(2011.3, 69.5, "65.1M without", color=MUTED, fontsize=11, family=SANS, ha="left")
ax.text(2011.3, 20.5, "27.5M with", color=MUTED, fontsize=11, family=SANS, ha="left")

# Crossing note
ax.text(2018.4, 30.0, "Between 2021 and 2024, the lines", color=MUTED, fontsize=11.5,
        family=SANS, ha="left")
ax.text(2018.4, 25.6, "crossed for the first time in the data:", color=MUTED, fontsize=11.5,
        family=SANS, ha="left")
ax.text(2018.4, 21.2, "63.3% of adults now hold an account", color=MUTED, fontsize=11.5,
        family=SANS, ha="left")
ax.annotate("", xy=(2021.74, 62.5), xytext=(2022.2, 34.0),
            arrowprops=dict(arrowstyle="-|>", color=FAINT, lw=1.1,
                            connectionstyle="arc3,rad=0.25", shrinkA=2, shrinkB=4,
                            mutation_scale=10))

# ---- Footer -------------------------------------------------------------
fig.add_artist(plt.Line2D([0.06, 0.94], [0.1, 0.1], color=GRID, lw=1))

r = fig.canvas.get_renderer()
t0 = fig.text(0.06, 0.072, "Data source: ", fontsize=10.5, fontweight="bold", family=SANS, color=FAINT, va="baseline")
x1 = 0.06 + t0.get_window_extent(renderer=r).width / (W * 200)
fig.text(x1, 0.072, "SysIN Insights, Financial Inclusion Report 2026 (World Bank Global",
         fontsize=10.5, family=SANS, color=FAINT, va="baseline")
fig.text(0.06, 0.048, "Findex 2025). Nigeria was surveyed in the five years shown.",
         fontsize=10.5, family=SANS, color=FAINT, va="baseline")
fig.text(0.94, 0.022, "Sysinafrica.com // nigeriamacromonitor.com", fontsize=10.5,
         family=SANS, color=INDIGO, fontweight="bold", va="baseline", ha="right")
fig.savefig("/home/claude/charts/sysin_banked_vs_unbanked_v2.png", dpi=200, facecolor="white")
print("ok")

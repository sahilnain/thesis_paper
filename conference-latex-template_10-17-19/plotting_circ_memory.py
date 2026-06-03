import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

# ---- SPM models (bytes) from the circular-kernel derivations ----
spm_baseline = lambda L: L**2 + 30*L + 224     # A=16(L+14), B=L(L+14)
spm_improved = lambda L: 8*L                    # A=B=4L

Ls = np.array([16, 64, 128, 256, 512, 1024, 2048])
base_b = spm_baseline(Ls).astype(float)
impr_b = spm_improved(Ls).astype(float)
factor = base_b / impr_b

# Memory limitation: baseline saturates the SPM at L=336
L_LIMIT = 336
CAP = float(spm_baseline(L_LIMIT))             # bytes

KiB = 1024.0
base_k, impr_k, cap_k = base_b/KiB, impr_b/KiB, 128

def fmt(b):
    if b < KiB:          return f"{b:.0f} B"
    if b < KiB*KiB:      return f"{b/KiB:.1f} KiB"
    return f"{b/KiB/KiB:.2f} MiB"

# ---- style ----
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["DejaVu Serif"],
    "mathtext.fontset": "dejavuserif", "font.size": 10.5,
    "axes.linewidth": 0.8, "axes.labelsize": 11,
    "xtick.labelsize": 9.5, "ytick.labelsize": 9.5, "legend.fontsize": 8.8,
})
C_BASE, C_BASE_OVER, C_IMPR, C_LIM, C_HI = "#C8552E", "#A32D2D", "#1D9E75", "#444441", "#7A2A12"

fig, ax = plt.subplots(figsize=(7.6, 4.7))
x = np.arange(len(Ls)); w = 0.38

# baseline bars (hatch + darker edge when above capacity)
for i, (xi, v) in enumerate(zip(x, base_k)):
    over = base_b[i] > CAP
    ax.bar(xi - w/2, v, w, color=C_BASE,
           edgecolor=(C_BASE_OVER if over else "none"),
           hatch=("///" if over else None), linewidth=1.1, zorder=3)
imp_bars = ax.bar(x + w/2, impr_k, w, color=C_IMPR, zorder=3)
base_bars = ax.bar(x - w/2, base_k, w, color="none", zorder=0)  # for label loop reuse

# value labels
for xi, v, b in zip(x, base_k, base_b):
    ax.text(xi - w/2, v*1.12, fmt(b), ha="center", va="bottom", fontsize=7.6, color=C_BASE_OVER if b>CAP else C_BASE)
for xi, v, b in zip(x, impr_k, impr_b):
    ax.text(xi + w/2, v*1.12, fmt(b), ha="center", va="bottom", fontsize=7.6, color=C_IMPR)

# # improvement factor above each group
# for xi, f, vb in zip(x, factor, base_k):
#     ax.annotate(f"{f:.0f}\u00d7", (xi, vb*2.6), ha="center", va="bottom",
#                 fontsize=8.4, color="#5F5E5A")

# emphasise the L=1024 improvement
i1024 = list(Ls).index(1024)
ax.annotate(f"{factor[i1024]:.0f}\u00d7 smaller",
            xy=(x[i1024]+w/2, impr_k[i1024]), xytext=(x[i1024]+0.05, base_k[i1024]*2.5),
            fontsize=9.2, color=C_HI, fontweight="bold", ha="center", va="center",
            arrowprops=dict(arrowstyle="->", color=C_HI, lw=1.3, connectionstyle="arc3,rad=-0.25"))

# memory limitation line
ax.axhline(cap_k, color=C_LIM, linestyle=(0,(6,3)), lw=1.6, zorder=4)
ax.text(2.0, cap_k*1.15, f"SPM capacity \u2248 {cap_k:.0f} KiB  ($L{{=}}336$)",
        ha="center", va="bottom", fontsize=8.4, color=C_LIM)

ax.set_yscale("log")
ax.set_xticks(x); ax.set_xticklabels([str(v) for v in Ls])
ax.set_xlabel(r"Vector length $L$")
ax.set_ylabel("SPM consumption (KiB)")
ax.set_ylim(0.08, 4000)
ax.grid(True, axis="y", which="major", color="#000000", alpha=0.08, lw=0.7)
ax.set_axisbelow(True)
ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)

legend_handles = [
    Patch(facecolor=C_BASE, label=r"Baseline"),
    # Patch(facecolor=C_BASE, hatch="///", edgecolor=C_BASE_OVER, label="Baseline (exceeds capacity)"),
    Patch(facecolor=C_IMPR, label=r"Improved"),
    Line2D([0],[0], color=C_LIM, linestyle=(0,(6,3)), lw=1.6, label="Memory limit"),
]
ax.legend(handles=legend_handles, loc="upper left", frameon=True, framealpha=1.0,
          edgecolor="#bbbbbb", borderpad=0.6)

fig.tight_layout()
fig.savefig("./circular_memory_comparison.pdf", bbox_inches="tight")
fig.savefig("./circular_memory_comparison.png", dpi=300, bbox_inches="tight")
print("cap_KiB", round(cap_k,1))
for L,b,i,f in zip(Ls, base_b, impr_b, factor):
    print(L, int(b), int(i), round(f,1))
print("saved")
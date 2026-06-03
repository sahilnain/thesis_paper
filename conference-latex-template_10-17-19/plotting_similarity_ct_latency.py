import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
 
# ---------------------------------------------------------------
# Data / models
# ---------------------------------------------------------------
L = np.array([16, 32, 64, 128, 256, 512, 1024, 2048], dtype=float)
 
# Configuration time: saturated plateau (~1121 cycles), assumed equal across mappings.
CT = np.full_like(L, 1121.0)
 
# Execution-time models (cycles)
et_baseline = 11.0 * L / 32.0 + 11.0      # paper baseline mapping
et_muladder = L / 8.0 + 13.0              # improved (mul-adder), profiled overhead
def et_chain(x):                          # chaining: x*(L/8+18) - 5
    return x * (L / 8.0 + 18.0) - 5.0
 
# Total latency in CYCLES (units cancel for %; convert to ms only for display)
tot_base_cyc  = CT + et_baseline
tot_mul_cyc   = CT + et_muladder
tot_chain_cyc = {x: CT + et_chain(x) for x in (2, 4, 8)}
 
CLK_MHZ = 650.0
cyc_to_ms = lambda c: c / (CLK_MHZ)   # cycles / (MHz * 1e3) -> ms
 
lat_baseline = cyc_to_ms(et_baseline)
lat_muladder = cyc_to_ms(et_muladder)
lat_chain    = {x: cyc_to_ms(tot_chain_cyc[x]) for x in (2, 4, 8)}
 
# Configuration-time percentage (computed in cycles -> clock-independent)
ctp_muladder = CT / tot_mul_cyc * 100.0
ctp_chain    = {x: CT / tot_chain_cyc[x] * 100.0 for x in (2, 4, 8)}
 
# ---------------------------------------------------------------
# Improvement percentages (latency reduction vs. baseline) at a chosen L
# ---------------------------------------------------------------
def improvement_pct(ref, val):
    """Percent latency reduction of val relative to ref (positive = faster)."""
    return (ref - val) / ref * 100.0
 
L_MARK = 1024
iM = int(np.where(L == L_MARK)[0][0])
 
# mul-adder is single-vector; chaining is amortized per vector (total / x)
imp_mul = improvement_pct(et_baseline[iM], et_muladder[iM])
imp_chain_pv = {x: improvement_pct(tot_base_cyc[iM], tot_chain_cyc[x][iM] / x)
                for x in (2, 4, 8)}
 
print(f"Improvement vs. baseline at L={L_MARK}:")
print(f"  mul-adder              : {imp_mul:5.1f}%")
for x in (2, 4, 8):
    print(f"  chaining x{x} (per vector): {imp_chain_pv[x]:5.1f}%")
 
# ---------------------------------------------------------------
# Style (academic)
# ---------------------------------------------------------------
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["DejaVu Serif"],
    "mathtext.fontset": "dejavuserif",
    "font.size": 10.5,
    "axes.linewidth": 0.8,
    "axes.labelsize": 11,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "legend.fontsize": 8.6,
    "lines.linewidth": 1.6,
    "lines.markersize": 5,
})
 
C_BASE = "#5F5E5A"
C_MUL  = "#185FA5"
C_CH   = {2: "#5DCAA5", 4: "#1D9E75", 8: "#0F6E56"}
MK_CH  = {2: "^", 4: "D", 8: "v"}
C_IMP  = "#993C1D"   # accent for improvement annotation
 
fig, axL = plt.subplots(figsize=(7.2, 4.5))
axR = axL.twinx()
axL.set_zorder(axR.get_zorder() + 1)
axL.patch.set_visible(False)
 
# ---- Left axis: total latency in ms (solid lines, filled markers) ----
axL.plot(L, lat_baseline, color=C_BASE, marker="o", solid_capstyle="round", zorder=5)
axL.plot(L, lat_muladder, color=C_MUL,  marker="s", solid_capstyle="round", zorder=5)
 
# ---- Right axis: CT% (dashed lines, open markers) ----
axR.plot(L, ctp_muladder, color=C_MUL, linestyle=(0, (5, 2)),
         marker="s", markerfacecolor="white", markeredgewidth=1.1, zorder=4)
for x in (2, 4, 8):
    axR.plot(L, ctp_chain[x], color=C_CH[x], linestyle=(0, (5, 2)),
             marker=MK_CH[x], markerfacecolor="white", markeredgewidth=1.1, zorder=4)
 
# ---- Improvement annotation at L = 1024 ----
axL.axvline(L_MARK, color="#000000", alpha=0.12, lw=0.9, zorder=1)
yb, ym = lat_baseline[iM], lat_muladder[iM]
axL.annotate("", xy=(L_MARK, ym), xytext=(L_MARK, yb),
             arrowprops=dict(arrowstyle="<|-|>", color=C_IMP, lw=1.5,
                             shrinkA=0, shrinkB=0), zorder=6)
axL.annotate(f"mul-adder\n{imp_mul:.1f}% faster",
             xy=(L_MARK, 0.5 * (yb + ym)), xytext=(L_MARK * 0.62, 0.0033),
             fontsize=8.4, color=C_IMP, ha="center", va="center",
             arrowprops=dict(arrowstyle="-", color=C_IMP, lw=0.8,
                             connectionstyle="arc3,rad=-0.2"), zorder=7)
 
# improvement summary box (per-vector latency reduction vs. baseline)
# box_lines = [r"$L\,{=}\,1024$ latency vs. baseline",
#              f"mul-adder:  {imp_mul:.0f}%",
#              f"chaining $x{{=}}2$:  {imp_chain_pv[2]:.0f}%  /vec",
#              f"chaining $x{{=}}4$:  {imp_chain_pv[4]:.0f}%  /vec",
#              f"chaining $x{{=}}8$:  {imp_chain_pv[8]:.0f}%  /vec"]
# axL.text(0.985, 0.035, "\n".join(box_lines), transform=axL.transAxes,
#          fontsize=8.0, ha="right", va="bottom", linespacing=1.5,
#          bbox=dict(boxstyle="round,pad=0.45", fc="white", ec="#bbbbbb", lw=0.8))
 
# ---- Axes formatting ----
axL.set_xscale("log", base=2)
axL.set_xticks(L)
axL.set_xticklabels([f"{int(v)}" for v in L])
axL.set_xlabel(r"Vector length $L$")
axL.set_ylabel("Execution Time (ET) (us)")
axL.set_xlim(L.min() * 0.85, L.max() * 1.15)
axL.set_yscale("log", base=10)
axL.set_ylim(0.01, 10.0)
axL.grid(True, which="major", axis="both", color="#000000", alpha=0.08, linewidth=0.7)
axL.set_axisbelow(True)
 
axR.set_ylabel("Configuration time (CT) (% of total)")
axR.set_ylim(30, 100)
axR.spines["top"].set_visible(False)
axL.spines["top"].set_visible(False)
 
# ---- Legends ----
kernel_handles = [
    Line2D([0], [0], color=C_BASE, marker="o", linestyle="-", label="Baseline(ET)"),
    Line2D([0], [0], color=C_MUL,  marker="s", linestyle="-", label="Mul-adder(ET, CT %)"),
    Line2D([0], [0], color=C_CH[2], marker=MK_CH[2], linestyle=(0, (5, 2)), label=r"2 chaining (CT %)"),
    Line2D([0], [0], color=C_CH[4], marker=MK_CH[4], linestyle=(0, (5, 2)), label=r"4 chaining (CT %)"),
    Line2D([0], [0], color=C_CH[8], marker=MK_CH[8], linestyle=(0, (5, 2)), label=r"8 chaining (CT %)"),
]
leg1 = axL.legend(handles=kernel_handles, loc="center left", ncol=1,
                  frameon=True, framealpha=1.0, edgecolor="#bbbbbb",
                  borderpad=0.6, handlelength=2.2)
leg1.get_frame().set_facecolor("white")
axL.add_artist(leg1)
 
# # Legend 2: line style -> which axis
# style_handles = [
#     Line2D([0], [0], color="#444441", linestyle="-", label="Total latency (left)"),
#     Line2D([0], [0], color="#444441", linestyle=(0, (5, 2)),
#            marker="s", markerfacecolor="white", markeredgewidth=1.0, label="Config % (right)"),
# ]
# leg2 = axL.legend(handles=style_handles, loc="center left", frameon=True,
#                   framealpha=1.0, edgecolor="#bbbbbb", borderpad=0.6, handlelength=2.6)
# leg2.get_frame().set_facecolor("white")
 
fig.tight_layout()
fig.savefig("./kernel_latency_ctpct.pdf", bbox_inches="tight")
fig.savefig("./kernel_latency_ctpct.png", dpi=300, bbox_inches="tight")
print("saved")
 
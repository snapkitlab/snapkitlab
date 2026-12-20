"""Generate crisp publication-grade PNG charts from 100% verified Experiment 01 measurements."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

out_dir = Path(__file__).parent / "charts"
out_dir.mkdir(parents=True, exist_ok=True)

# Clean dark-slate visual system matching developer blogs & high contrast readability
BG = "#0F172A"
CARD = "#1E293B"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
GRID = "#334155"
BLUE = "#38BDF8"
GREEN = "#34D399"
AMBER = "#FBBF24"
RED = "#F87171"
PURPLE = "#A78BFA"


def style_axes(ax, font_family):
    ax.set_facecolor(CARD)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(GRID)
    ax.tick_params(colors=TEXT, labelsize=10)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontfamily(font_family)


def make_chart1_distributions(lang="en"):
    font = "Microsoft YaHei" if lang == "zh" else "DejaVu Sans"
    plt.rcParams["font.sans-serif"] = [font, "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=160)
    fig.patch.set_facecolor(BG)
    style_axes(ax, font)

    if lang == "en":
        labels = [
            "1. Sequential\n(+1 step)",
            "2. Bursts of 100\n(spaced by 2^22)",
            "3. Spaced by 2^22\n(aligned to 256)",
            "4. Spaced by 2^22\n(offset +1)",
        ]
        title = "100,000 Unique 19-Digit IDs After Native JSON.parse()"
        subtitle = "Uniqueness checks pass on Distribution #4 (100,000 unique, 0 duplicates) — while 100% of IDs are wrong"
        leg_unique = "Unique IDs Remaining"
        leg_exact = "Exact Matches vs Original"
        ylabel = "Record Count (out of 100,000)"
        callout = "0 Duplicates!\n0 Exact Matches!"
        footer = "Measured on Node.js v24.14.0 (V8 13.6) | Reproducible: github.com/snapkitlab/snapkitlab/tree/main/experiments/01-19-digit-id-precision"
    else:
        labels = [
            "1. 连续递增\n(+1 步长)",
            "2. 每 100 条一组\n(组间差 2^22)",
            "3. 间隔 2^22\n(起点对齐 256)",
            "4. 间隔 2^22\n(起点偏移 +1)",
        ]
        title = "10 万个不同 19 位 ID 经原生 JSON.parse() 后的 4 种分布实测"
        subtitle = "第 4 组「唯一值 100,000、重复率为 0」能骗过所有去重校验，但 10 万个订单号全部出错"
        leg_unique = "解析后唯一值数量"
        leg_exact = "与原始整数完全一致数"
        ylabel = "记录条数（共 100,000 条）"
        callout = "0 重复！\n但 0 条正确！"
        footer = "实测环境：Node.js v24.14.0 (V8 13.6) | 完整复现脚本：github.com/snapkitlab/snapkitlab/tree/main/experiments/01-19-digit-id-precision"

    unique_vals = [392, 1000, 100000, 100000]
    exact_vals = [391, 1000, 100000, 0]

    x = np.arange(len(labels))
    w = 0.36
    bars1 = ax.bar(x - w / 2, unique_vals, w, label=leg_unique, color=BLUE, edgecolor="none", zorder=3)
    bars2 = ax.bar(x + w / 2, exact_vals, w, label=leg_exact, color=[AMBER, AMBER, GREEN, RED], edgecolor="none", zorder=3)

    ax.grid(axis="y", color=GRID, linestyle="--", alpha=0.5, zorder=0)
    ax.set_ylim(0, 118000)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10.5, fontweight="bold", color=TEXT)
    ax.set_ylabel(ylabel, fontsize=10.5, color=MUTED, labelpad=10)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{int(v):,}"))

    for bar, val in zip(bars1, unique_vals):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 2200, f"{val:,}", ha="center", va="bottom",
                color=BLUE, fontsize=10, fontweight="bold", fontfamily=font)

    for idx, (bar, val) in enumerate(zip(bars2, exact_vals)):
        col = RED if idx == 3 else (GREEN if idx == 2 else AMBER)
        ax.text(bar.get_x() + bar.get_width() / 2, val + 2200, f"{val:,}", ha="center", va="bottom",
                color=col, fontsize=10, fontweight="bold", fontfamily=font)

    # Highlight Distribution #4 trap
    ax.annotate(
        callout,
        xy=(3 + w / 2, 10000),
        xytext=(3 + w / 2, 50000),
        ha="center",
        color=RED,
        fontsize=11,
        fontweight="bold",
        fontfamily=font,
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#450A0A", edgecolor=RED, linewidth=1.6),
        arrowprops=dict(arrowstyle="->", color=RED, lw=1.8),
        zorder=5,
    )

    fig.text(0.06, 0.93, title, color=TEXT, fontsize=15, fontweight="bold", fontfamily=font)
    fig.text(0.06, 0.885, subtitle, color=MUTED, fontsize=10.2, fontfamily=font)
    fig.text(0.06, 0.025, footer, color=MUTED, fontsize=8.5, fontfamily=font)

    legend_handles = [
        mpatches.Patch(color=BLUE, label=leg_unique),
        mpatches.Patch(color=GREEN, label=leg_exact),
        mpatches.Patch(color=RED, label="0% Exact (Silent Corruption)" if lang == "en" else "0% 准确（全量静默错误）"),
    ]
    ax.legend(handles=legend_handles, loc="upper left", frameon=True, facecolor=BG, edgecolor=GRID,
              labelcolor=TEXT, fontsize=9.5)

    plt.subplots_adjust(left=0.11, right=0.96, top=0.82, bottom=0.17)
    fname = "chart1_four_distributions_zh.png" if lang == "zh" else "chart1_four_distributions.png"
    fig.savefig(out_dir / fname, dpi=160, facecolor=BG)
    plt.close(fig)


def make_chart2_benchmark(lang="en"):
    font = "Microsoft YaHei" if lang == "zh" else "DejaVu Sans"
    plt.rcParams["font.sans-serif"] = [font, "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    fig, ax = plt.subplots(figsize=(11, 5.8), dpi=160)
    fig.patch.set_facecolor(BG)
    style_axes(ax, font)

    if lang == "en":
        labels = [
            "Native JSON.parse\n(BROKEN: 392/100k unique)",
            "Naive Regex (no-colon note)\n(BROKEN: misses arrays + throws on ':')",
            "Single-pass Lexer + JSON.parse\n(PASS: 100,000/100k exact)",
            "JSON.parse reviver (context.source)\n(PASS: 100,000/100k exact)",
        ]
        title = "100,000-Row (11.61 MB) JSON Parsing Benchmark on Node.js v24.14.0"
        subtitle = "Median of 7 timed runs (after 2 warmup runs) — single-pass lexer runs 2.95x faster than context.source reviver"
        xlabel = "Median Parse Time (ms) — Lower Is Faster"
        badge = "2.95x faster\nthan reviver"
        footer = "win32 x64, Node.js v24.14.0 (V8 13.6) | Plain decimal 19-digit IDs + array IDs | Reproducible script in repo"
    else:
        labels = [
            "原生 JSON.parse\n（翻车：仅剩 392/10万 唯一值）",
            "简单正则（删备注冒号后）\n（翻车：漏防数组 + 遇冒号抛异常）",
            "单遍字符串感知词法扫描 + JSON.parse\n（全绿：10万/10万 全部精确）",
            "JSON.parse reviver (context.source)\n（全绿：10万/10万 全部精确）",
        ]
        title = "10 万行订单 JSON（11.61 MB）四种 JS 解析方案真实耗时与准确率"
        subtitle = "Node.js v24.14.0 热身 2 轮 + 正式测 7 轮中位数：单遍词法扫描比原生 context.source reviver 快 2.95 倍"
        xlabel = "中位解析耗时（ms）— 越短越快"
        badge = "比 reviver\n快 2.95 倍"
        footer = "实测环境：win32 x64, Node.js v24.14.0 (V8 13.6) | 10 万行含顶层与数组 19 位 ID | 完整压测脚本见仓库"

    medians = [36.1, 48.0, 103.4, 305.5]
    colors = [RED, AMBER, GREEN, BLUE]
    y = np.arange(len(labels))

    bars = ax.barh(y, medians, height=0.56, color=colors, edgecolor="none", zorder=3)
    ax.invert_yaxis()
    ax.grid(axis="x", color=GRID, linestyle="--", alpha=0.5, zorder=0)
    ax.set_xlim(0, 365)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10, fontweight="bold", color=TEXT)
    ax.set_xlabel(xlabel, fontsize=10.5, color=MUTED, labelpad=10)

    for bar, val, col in zip(bars, medians, colors):
        ax.text(val + 6, bar.get_y() + bar.get_height() / 2, f"{val:.1f} ms",
                va="center", ha="left", color=col, fontsize=11, fontweight="bold", fontfamily=font)

    ax.annotate(
        badge,
        xy=(95, 1.70),
        xytext=(215, 1.45),
        ha="center",
        color=GREEN,
        fontsize=11,
        fontweight="bold",
        fontfamily=font,
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#064E3B", edgecolor=GREEN, linewidth=1.6),
        arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.8),
        zorder=5,
    )

    fig.text(0.05, 0.925, title, color=TEXT, fontsize=14.5, fontweight="bold", fontfamily=font)
    fig.text(0.05, 0.875, subtitle, color=MUTED, fontsize=9.8, fontfamily=font)
    fig.text(0.05, 0.025, footer, color=MUTED, fontsize=8.5, fontfamily=font)

    plt.subplots_adjust(left=0.35, right=0.95, top=0.81, bottom=0.16)
    fname = "chart2_js_benchmark_zh.png" if lang == "zh" else "chart2_js_benchmark.png"
    fig.savefig(out_dir / fname, dpi=160, facecolor=BG)
    plt.close(fig)


def make_chart3_business_checklist():
    font = "DejaVu Sans"
    plt.rcParams["font.sans-serif"] = [font]

    fig, ax = plt.subplots(figsize=(11, 6.4), dpi=160)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.axis("off")

    fig.text(0.05, 0.92, "Two Orders Differed by 1 Digit — What Happened Across Every Stage",
             color=TEXT, fontsize=15, fontweight="bold", fontfamily=font)
    fig.text(0.05, 0.875, r"Tracking 1869745231982731264 (\$129.99) vs 1869745231982731265 (\$249.50) from JSON to Excel",
             color=MUTED, fontsize=10.5, fontfamily=font)

    rows = [
        ("1. Raw JSON / CSV File", "1869745231982731264  vs  1869745231982731265", "INTACT", GREEN, "#064E3B"),
        ("2. Browser JSON.parse()", "Both display 1869745231982731300 (store ...264)", "COLLIDED", RED, "#450A0A"),
        ("3. pandas read_json + 1 null", "Even dtype='string' / 'Int64' -> identical values", "CORRUPTED", RED, "#450A0A"),
        ("4. SheetJS .xlsx (numeric)", "sheet1.xml: <v>1869745231982731300</v> (both)", "CORRUPTED", RED, "#450A0A"),
        ("5. SheetJS .xlsx (string)", "sheet1.xml: t='str' preserves ...264 & ...265", "SAFE", GREEN, "#064E3B"),
    ]

    y_start = 0.75
    step = 0.135
    for idx, (stage, detail, status, fg, bg_pill) in enumerate(rows):
        y = y_start - idx * step
        rect = mpatches.FancyBboxPatch((0.04, y - 0.045), 0.92, 0.105,
                                       boxstyle="round,pad=0.012", facecolor=CARD, edgecolor=GRID, linewidth=1.2)
        ax.add_patch(rect)
        ax.text(0.065, y + 0.012, stage, color=TEXT, fontsize=11.5, fontweight="bold", va="center", fontfamily=font)
        ax.text(0.065, y - 0.022, detail, color=MUTED, fontsize=9.8, va="center", fontfamily=font)

        pill = mpatches.FancyBboxPatch((0.80, y - 0.024), 0.14, 0.056,
                                       boxstyle="round,pad=0.008", facecolor=bg_pill, edgecolor=fg, linewidth=1.4)
        ax.add_patch(pill)
        ax.text(0.87, y + 0.004, status, color=fg, fontsize=10, fontweight="bold", ha="center", va="center", fontfamily=font)

    fig.text(0.05, 0.055,
             "Rule of Thumb: Treat >15-digit order IDs as TEXT at every boundary (JSON quotes, pandas json.loads -> object/Int64, Excel t='str').",
             color=BLUE, fontsize=10, fontweight="bold", fontfamily=font)
    fig.text(0.05, 0.022,
             "Verified on Node.js v24.14.0, Python 3.11.9, pandas 3.0.2 & xlsx 0.18.5 | Reproducible scripts: github.com/snapkitlab/snapkitlab",
             color=MUTED, fontsize=8.5, fontfamily=font)

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(out_dir / "chart3_pipeline_stages.png", dpi=160, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    make_chart1_distributions("en")
    make_chart1_distributions("zh")
    make_chart2_benchmark("en")
    make_chart2_benchmark("zh")
    make_chart3_business_checklist()
    print("Generated 5 charts in:", out_dir)
    for p in sorted(out_dir.glob("*.png")):
        print(f"  {p.name}: {p.stat().st_size:,} bytes")

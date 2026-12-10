import csv
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DEFECT_FILE = BASE_DIR / "docs" / "Defect_Log.csv"

OUTPUT_DIR = BASE_DIR / "docs" / "diagrams"

OUTPUT_FILE = OUTPUT_DIR / "Pareto_Chart.png"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# READ DEFECT DATA
# ==========================================

def load_defects():

    if not DEFECT_FILE.exists():
        raise FileNotFoundError(
            "Defect_Log.csv file not found."
        )

    categories = []

    with open(
        DEFECT_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        if "Category" not in (reader.fieldnames or []):
            raise ValueError("Category column not found.")

        for row in reader:

            category = (row.get("Category") or "").strip()

            if category:
                categories.append(category)

    return categories


# ==========================================
# GENERATE PARETO CHART
# ==========================================

def generate_pareto_chart():

    categories = load_defects()

    if not categories:
        print("No defect records available.")
        return

    defect_counts = Counter(categories)

    sorted_defects = sorted(
        defect_counts.items(),
        key=lambda item: (-item[1], item[0])
    )

    labels = [item[0] for item in sorted_defects]
    frequencies = [item[1] for item in sorted_defects]

    total_defects = sum(frequencies)

    cumulative_percentages = []

    running_total = 0

    for frequency in frequencies:

        running_total += frequency

        cumulative_percentages.append(
            running_total / total_defects * 100
        )

    # ======================================
    # CHART DESIGN
    # ======================================

    fig, ax1 = plt.subplots(figsize=(13, 8))

    fig.patch.set_facecolor("#F8FAFC")
    ax1.set_facecolor("#FFFFFF")

    bars = ax1.bar(
        labels,
        frequencies,
        color="#2563EB",
        edgecolor="#1E40AF",
        width=0.55
    )

    ax1.set_xlabel(
        "Defect Categories",
        fontsize=12,
        fontweight="bold"
    )

    ax1.set_ylabel(
        "Number of Defects",
        color="#2563EB",
        fontsize=12,
        fontweight="bold"
    )

    ax1.set_ylim(0, max(frequencies) * 1.35)

    ax1.set_yticks(
        range(0, max(frequencies) + 1)
    )

    ax1.grid(
        axis="y",
        linestyle="--",
        alpha=0.3
    )

    ax1.bar_label(
        bars,
        padding=5,
        fontweight="bold"
    )

    # ======================================
    # CUMULATIVE PERCENTAGE LINE
    # ======================================

    ax2 = ax1.twinx()

    ax2.plot(
        labels,
        cumulative_percentages,
        color="#DC2626",
        marker="o",
        markersize=8,
        linewidth=2.5,
        label="Cumulative Percentage"
    )

    ax2.set_ylabel(
        "Cumulative Percentage",
        color="#DC2626",
        fontsize=12,
        fontweight="bold"
    )

    ax2.set_ylim(0, 110)

    ax2.yaxis.set_major_formatter(
        PercentFormatter(xmax=100)
    )

    for index, percentage in enumerate(
        cumulative_percentages
    ):

        ax2.annotate(
            f"{percentage:.1f}%",
            (index, percentage),
            textcoords="offset points",
            xytext=(0, 10),
            ha="center",
            fontweight="bold",
            color="#DC2626"
        )

    # ======================================
    # 80 PERCENT REFERENCE LINE
    # ======================================

    ax2.axhline(
        y=80,
        color="#16A34A",
        linestyle="--",
        linewidth=1.5,
        label="80% Reference"
    )

    # ======================================
    # TITLE AND FOOTER
    # ======================================

    fig.suptitle(
        "PARETO ANALYSIS",
        fontsize=22,
        fontweight="bold",
        color="#0F172A"
    )

    ax1.set_title(
        "Hospital Management System | Q03 - Improve Usability",
        fontsize=13,
        pad=18
    )

    fig.text(
        0.5,
        0.025,
        f"Total Recorded Defects: {total_defects} | "
        "BBAT104 - Fundamentals of TQM",
        ha="center",
        fontsize=10,
        color="#475569"
    )

    ax2.legend(loc="upper left")

    plt.setp(
        ax1.get_xticklabels(),
        rotation=20,
        ha="right"
    )

    plt.tight_layout(
        rect=[0, 0.06, 1, 0.94]
    )

    # ======================================
    # SAVE CHART
    # ======================================

    plt.savefig(
        OUTPUT_FILE,
        dpi=300,
        bbox_inches="tight"
    )

    print("\nPARETO ANALYSIS COMPLETED")
    print("-" * 45)

    for label, frequency, percentage in zip(
        labels,
        frequencies,
        cumulative_percentages
    ):

        print(
            f"{label}: {frequency} defect(s) | "
            f"Cumulative: {percentage:.2f}%"
        )

    print("-" * 45)

    print(f"Total Defects: {total_defects}")
    print(f"Chart Saved: {OUTPUT_FILE}")

    plt.show()

    plt.close(fig)


# ==========================================
# MAIN EXECUTION
# ==========================================

if __name__ == "__main__":
    generate_pareto_chart()
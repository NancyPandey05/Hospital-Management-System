from pathlib import Path
import matplotlib.pyplot as plt


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "docs" / "diagrams"

OUTPUT_FILE = OUTPUT_DIR / "Fishbone_Diagram.png"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# POTENTIAL ROOT CAUSES
# ==========================================

CAUSES = [
    (
        "USER INTERFACE",
        [
            "Complex navigation",
            "Inconsistent layouts",
            "Unclear controls"
        ]
    ),
    (
        "CONFIGURATION",
        [
            "Theme handling errors",
            "Incorrect appearance settings",
            "Settings persistence issues"
        ]
    ),
    (
        "BUSINESS LOGIC",
        [
            "Incorrect calculations",
            "Incomplete validation",
            "Workflow inconsistencies"
        ]
    ),
    (
        "DATABASE",
        [
            "Incorrect queries",
            "Data inconsistency",
            "Storage path errors"
        ]
    ),
    (
        "TESTING",
        [
            "Incomplete test coverage",
            "Untested edge cases",
            "Insufficient regression testing"
        ]
    ),
    (
        "ENVIRONMENT",
        [
            "Dependency issues",
            "Packaging errors",
            "Display compatibility"
        ]
    )
]


# ==========================================
# GENERATE FISHBONE DIAGRAM
# ==========================================

def generate_fishbone():

    fig, ax = plt.subplots(figsize=(18, 10))

    fig.patch.set_facecolor("#F8FAFC")

    ax.set_xlim(0, 19)
    ax.set_ylim(-6, 6)
    ax.axis("off")

    # Main horizontal spine

    ax.annotate(
        "",
        xy=(15.2, 0),
        xytext=(0.8, 0),
        arrowprops={
            "arrowstyle": "->",
            "color": "#0F172A",
            "lw": 3
        }
    )

    # Main quality problem

    ax.text(
        17,
        0,
        "SOFTWARE\nQUALITY &\nUSABILITY\nISSUES",
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color="white",
        bbox={
            "boxstyle": "round,pad=0.8",
            "facecolor": "#DC2626",
            "edgecolor": "#991B1B"
        }
    )

    positions = [5, 9.5, 14]

    colors = [
        "#2563EB",
        "#0891B2",
        "#7C3AED",
        "#16A34A",
        "#EA580C",
        "#475569"
    ]

    # ======================================
    # DRAW SIX MAIN CAUSE BRANCHES
    # ======================================

    for index, (category, causes) in enumerate(CAUSES):

        upper_branch = index < 3

        direction = 1 if upper_branch else -1

        x = positions[index % 3]

        end_x = x - 3.5
        end_y = direction * 3.6

        color = colors[index]

        # Main diagonal branch

        ax.plot(
            [x, end_x],
            [0, end_y],
            color=color,
            linewidth=2.8
        )

        # Category heading

        ax.text(
            end_x,
            direction * 4.45,
            category,
            ha="center",
            va="center",
            fontsize=12,
            fontweight="bold",
            color="white",
            bbox={
                "boxstyle": "round,pad=0.5",
                "facecolor": color,
                "edgecolor": color
            }
        )

        # Individual potential causes

        for cause_index, cause in enumerate(causes):

            fraction = 0.25 + cause_index * 0.25

            branch_x = x + (end_x - x) * fraction

            branch_y = end_y * fraction

            ax.plot(
                [branch_x - 1.6, branch_x],
                [branch_y, branch_y],
                color=color,
                linewidth=1.5
            )

            ax.text(
                branch_x - 0.15,
                branch_y + 0.18,
                cause,
                ha="right",
                va="bottom",
                fontsize=9,
                color="#334155"
            )

    # ======================================
    # TITLE AND FOOTER
    # ======================================

    fig.suptitle(
        "ISHIKAWA (FISHBONE) DIAGRAM",
        fontsize=24,
        fontweight="bold",
        color="#0F172A",
        y=0.97
    )

    ax.set_title(
        "Hospital Management System | Q03 - Improve Usability",
        fontsize=14,
        color="#475569",
        pad=15
    )

    fig.text(
        0.5,
        0.045,
        "Potential Root Cause Analysis | "
        "BBAT104 - Fundamentals of TQM",
        ha="center",
        fontsize=11,
        color="#475569"
    )

    plt.tight_layout(
        rect=[0.02, 0.07, 0.98, 0.92]
    )

    # ======================================
    # SAVE DIAGRAM
    # ======================================

    plt.savefig(
        OUTPUT_FILE,
        dpi=300,
        bbox_inches="tight"
    )

    print("\nFISHBONE DIAGRAM GENERATED SUCCESSFULLY")
    print("-" * 50)
    print(f"Root Cause Categories: {len(CAUSES)}")
    print(f"Potential Causes: {sum(len(c) for _, c in CAUSES)}")
    print(f"Saved Location: {OUTPUT_FILE}")
    print("-" * 50)

    plt.show()

    plt.close(fig)


# ==========================================
# MAIN EXECUTION
# ==========================================

if __name__ == "__main__":
    generate_fishbone()
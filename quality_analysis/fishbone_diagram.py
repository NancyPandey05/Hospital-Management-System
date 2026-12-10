from pathlib import Path
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = BASE_DIR / "docs" / "diagrams" / "Fishbone_Diagram.png"

CAUSES = [
    ("PEOPLE", [
        "Data entry mistakes",
        "Limited user familiarity",
        "Incorrect record selection"
    ]),
    ("PROCESS", [
        "Incomplete testing",
        "Inconsistent workflows",
        "Insufficient documentation"
    ]),
    ("SOFTWARE CODE", [
        "Theme handling errors",
        "Incorrect calculations",
        "Incomplete input validation"
    ]),
    ("INFRASTRUCTURE", [
        "Database storage issues",
        "Dependency compatibility",
        "Executable packaging issues"
    ])
]

fig, ax = plt.subplots(figsize=(18, 9))
fig.patch.set_facecolor("#F8FAFC")

ax.set_xlim(0, 20)
ax.set_ylim(-6, 6)
ax.axis("off")

ax.annotate(
    "",
    xy=(16, 0),
    xytext=(0.5, 0),
    arrowprops=dict(arrowstyle="->", lw=3, color="#0F172A")
)

ax.text(
    18, 0,
    "SOFTWARE\nQUALITY &\nUSABILITY\nISSUES",
    ha="center",
    va="center",
    fontsize=14,
    fontweight="bold",
    color="white",
    bbox=dict(boxstyle="round,pad=0.7", facecolor="#DC2626")
)

colors = ["#2563EB", "#7C3AED", "#16A34A", "#EA580C"]

for i, (category, causes) in enumerate(CAUSES):

    direction = 1 if i < 2 else -1
    x = [7, 14][i % 2]
    end_x = x - 4
    end_y = direction * 3.8
    color = colors[i]

    ax.plot(
        [x, end_x],
        [0, end_y],
        color=color,
        linewidth=3
    )

    ax.text(
        end_x,
        direction * 4.7,
        category,
        ha="center",
        fontsize=13,
        fontweight="bold",
        color="white",
        bbox=dict(
            boxstyle="round,pad=0.5",
            facecolor=color
        )
    )

    for j, cause in enumerate(causes):

        fraction = 0.25 + j * 0.25

        bx = x - 4 * fraction
        by = end_y * fraction

        ax.plot(
            [bx - 2.5, bx],
            [by, by],
            color=color,
            linewidth=1.5
        )

        ax.text(
            bx - 2.5,
            by + 0.18,
            cause,
            fontsize=10,
            color="#334155",
            va="bottom"
        )

fig.suptitle(
    "ISHIKAWA (FISHBONE) DIAGRAM",
    fontsize=24,
    fontweight="bold"
)

ax.set_title(
    "Hospital Management System | Q03 - Improve Usability",
    fontsize=14
)

fig.text(
    0.5, 0.04,
    "Potential Root Causes | BBAT104 - Fundamentals of TQM",
    ha="center",
    fontsize=11
)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

plt.tight_layout(rect=[0, 0.07, 1, 0.93])

plt.savefig(
    OUTPUT_FILE,
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)

print("Fishbone Diagram updated successfully!")
print("Categories: People, Process, Software Code, Infrastructure")
print(f"Saved: {OUTPUT_FILE}")

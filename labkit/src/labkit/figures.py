"""The two figures of every report, in one style. Pass results in; nothing is computed here."""

from collections.abc import Sequence

import matplotlib.pyplot as plt
from matplotlib.axes import Axes

from labkit.stats import Difference

INK, QUIET, GRID, SURFACE = "#191919", "#666666", "#e4e4e4", "#ffffff"
BLUE = "#257de0"
STYLE = {
    "figure.facecolor": SURFACE,
    "figure.dpi": 120,
    "savefig.bbox": "tight",
    "axes.facecolor": SURFACE,
    "axes.edgecolor": GRID,
    "axes.labelcolor": QUIET,
    "axes.titlecolor": INK,
    "axes.titlelocation": "left",
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.titlepad": 14,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.axisbelow": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "xtick.color": QUIET,
    "ytick.color": INK,
    "ytick.left": False,
    "font.size": 10,
}


def use_style() -> None:
    plt.rcParams.update(STYLE)


def _rows(count: int) -> Axes:
    return plt.subplots(figsize=(7, 1.3 + 0.55 * count), layout="constrained")[1]


def gains(differences: Sequence[Difference], smallest_effect: float, title: str, metric="AUROC") -> Axes:
    """Did it help? Each variation minus the baseline, against the gain that would matter."""
    axes = _rows(len(differences))
    for row, each in enumerate(differences):
        axes.plot([each.low, each.high], [row, row], color=BLUE, linewidth=2, solid_capstyle="round")
        axes.plot(each.value, row, "o", color=BLUE, markersize=9, markeredgecolor=SURFACE, markeredgewidth=2)
        axes.annotate(
            f"{each.value:+.3f}",
            (each.value, row),
            (0, 9),
            textcoords="offset points",
            ha="center",
            color=INK,
        )
    axes.axvline(0, color=INK, linewidth=1)
    axes.axvline(smallest_effect, color=QUIET, linewidth=1.5, dashes=(6, 4))
    axes.annotate(
        f"worth having: {smallest_effect:+g}",
        (smallest_effect, 1),
        (4, 2),
        xycoords=("data", "axes fraction"),
        textcoords="offset points",
        color=QUIET,
        fontsize=9,
    )
    axes.set_yticks(range(len(differences)), [each.name for each in differences])
    axes.set_ylim(len(differences) - 0.5, -0.6)
    axes.set_xlabel(f"Gain in {metric} over the baseline (dot: estimate, line: 95% interval)")
    axes.grid(axis="x")
    axes.set_title(title)
    return axes


def seed_spread(by_seed: dict[str, dict[str, float]], title: str, metric="AUROC") -> Axes:
    """Is it luck? One dot for each seed, with a tick at the mean."""
    axes = _rows(len(by_seed))
    for row, seeds in enumerate(by_seed.values()):
        values = list(seeds.values())
        axes.plot(values, [row] * len(values), "o", color=BLUE, markersize=8, markeredgecolor=SURFACE)
        mean = sum(values) / len(values)
        axes.plot([mean, mean], [row - 0.28, row + 0.28], color=INK, linewidth=2)
    axes.set_yticks(range(len(by_seed)), list(by_seed))
    axes.set_ylim(len(by_seed) - 0.5, -0.5)
    axes.set_xlabel(f"{metric} (dot: one seed, bar: mean)")
    axes.grid(axis="x")
    axes.set_title(title)
    return axes

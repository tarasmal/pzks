from __future__ import annotations

import os
from collections import defaultdict
from typing import Dict, List, Tuple

import matplotlib.pyplot as plt


def plot_vector_schedule_to_file(
    sim,
    out_path: str = "out/lab5_vector_schedule.png",
    title: str = "Lab 5 — Vector system schedule",
) -> None:
    rows: Dict[str, List[Tuple[int, int, str]]] = defaultdict(list)

    for op in sim.scheduled:
        pool, unit = op.unit_label.split(":", 1)

        if pool == "ADD/SUB":
            p_label = "P1 (ADD/SUB)"
        elif pool == "MUL/DIV":
            idx = int("".join(ch for ch in unit if ch.isdigit()) or "0")
            p_label = f"P{2 + idx} (MUL/DIV)"
        else:
            p_label = "PF (FUNC)"

        rows[p_label].append((op.start, op.end, f"{op.out} = {op.op}"))

    p_order = sorted(
        rows.keys(),
        key=lambda s: (
            0 if s.startswith("P1") else
            1 if s.startswith("P2") else
            2 if s.startswith("P3") else 9
        )
    )

    fig, ax = plt.subplots(figsize=(12, max(3, 0.6 * len(p_order) + 1)))

    y_pos = {p: i for i, p in enumerate(p_order)}
    height = 0.35

    for p in p_order:
        for (start, end, label) in sorted(rows[p], key=lambda x: (x[0], x[1])):
            ax.text(
                start + (end - start) / 2,
                y_pos[p],
                label,
                ha="center",
                va="center",
                fontsize=8,
                color="black",
            )
            ax.barh(
                y=y_pos[p],
                width=end - start,
                left=start,
                height=height,
            )

    ax.set_yticks([y_pos[p] for p in p_order])
    ax.set_yticklabels(p_order)
    ax.set_xlabel("Time")
    ax.set_title(
        f"{title}\n"
        f"T1 = {sim.t1}, Tp = {sim.tp}, "
        f"S = {sim.speedup:.3f}, E = {sim.efficiency:.3f}"
    )
    ax.grid(True, axis="x", linestyle="--", linewidth=0.5)

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close(fig)
    print(f"[OK] Schedule saved to: {out_path}")

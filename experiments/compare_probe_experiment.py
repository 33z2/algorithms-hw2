"""Compare separate chaining and linear probing on the same deterministic keys."""

import csv
import math
from pathlib import Path
from xml.sax.saxutils import escape

from src.hash_table import HashTable

CAPACITY = 4093
LOAD_FACTORS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8)
CSV_FIELDS = (
    "capacity",
    "items",
    "load_factor",
    "chaining_successful_probes",
    "linear_successful_probes",
    "chaining_unsuccessful_probes",
    "linear_unsuccessful_probes",
)


def measure(load_factor: float, capacity: int = CAPACITY) -> dict[str, float | int]:
    if type(capacity) is not int:
        raise TypeError("capacity must be an integer")
    if capacity <= 0:
        raise ValueError("capacity must be positive")
    if not math.isfinite(load_factor) or not 0 <= load_factor < 1:
        raise ValueError("load_factor must be between 0 and 1")

    item_count = round(load_factor * capacity)
    if item_count >= capacity:
        raise ValueError("linear probing requires at least one empty slot")
    chains: list[list[str]] = [[] for _ in range(capacity)]
    slots: list[str | None] = [None] * capacity
    keys = [f"key-{number}" for number in range(item_count)]

    for key in keys:
        hash_value, _ = HashTable.hash_trace(key)
        chains[hash_value % capacity].append(key)
        index = hash_value % capacity
        while slots[index] is not None:
            index = (index + 1) % capacity
        slots[index] = key

    chaining_successful = sum(
        position + 1
        for chain in chains
        for position, _ in enumerate(chain)
    )
    linear_successful = 0
    for key in keys:
        hash_value, _ = HashTable.hash_trace(key)
        index = hash_value % capacity
        probes = 1
        while slots[index] != key:
            index = (index + 1) % capacity
            probes += 1
        linear_successful += probes

    chaining_unsuccessful = 0
    linear_unsuccessful = 0
    for number in range(capacity):
        key = f"miss-{number}"
        hash_value, _ = HashTable.hash_trace(key)
        index = hash_value % capacity
        chaining_unsuccessful += len(chains[index])
        probes = 1
        while slots[index] is not None:
            index = (index + 1) % capacity
            probes += 1
        linear_unsuccessful += probes

    actual_load = item_count / capacity
    successful_count = item_count if item_count else 1
    return {
        "capacity": capacity,
        "items": item_count,
        "load_factor": actual_load,
        "chaining_successful_probes": chaining_successful / successful_count,
        "linear_successful_probes": linear_successful / successful_count,
        "chaining_unsuccessful_probes": chaining_unsuccessful / capacity,
        "linear_unsuccessful_probes": linear_unsuccessful / capacity,
    }


def write_svg(results: list[dict[str, float | int]], path: Path) -> None:
    width, height = 800, 480
    left, right, top, bottom = 75, 30, 35, 65
    plot_width = width - left - right
    plot_height = height - top - bottom
    max_x = max(float(row["load_factor"]) for row in results)
    max_y = math.ceil(
        max(
            float(row[field])
            for row in results
            for field in (
                "chaining_successful_probes",
                "linear_successful_probes",
                "chaining_unsuccessful_probes",
                "linear_unsuccessful_probes",
            )
        )
        * 1.1
    )

    def point(row: dict[str, float | int], field: str) -> str:
        x = left + float(row["load_factor"]) / max_x * plot_width
        y = top + plot_height - float(row[field]) / max_y * plot_height
        return f"{x:.1f},{y:.1f}"

    series = (
        ("chaining_successful_probes", "Chaining successful", "#1f77b4"),
        ("linear_successful_probes", "Linear successful", "#17becf"),
        ("chaining_unsuccessful_probes", "Chaining unsuccessful", "#d62728"),
        ("linear_unsuccessful_probes", "Linear unsuccessful", "#ff7f0e"),
    )
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        "<title>Hash table collision strategy comparison</title>",
        '<rect width="100%" height="100%" fill="white"/>',
    ]
    for tick in range(max_y + 1):
        y = top + plot_height - tick / max_y * plot_height
        lines.append(
            f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" '
            'stroke="#ddd"/>'
        )
        lines.append(
            f'<text x="{left-12}" y="{y+4:.1f}" text-anchor="end">{tick}</text>'
        )
    lines.extend(
        (
            f'<line x1="{left}" y1="{top}" x2="{left}" y2="{height-bottom}" '
            'stroke="black"/>',
            f'<line x1="{left}" y1="{height-bottom}" x2="{width-right}" '
            f'y2="{height-bottom}" stroke="black"/>',
            f'<text x="{left + plot_width/2:.1f}" y="{height-18}" '
            'text-anchor="middle">Load factor</text>',
            f'<text x="18" y="{top + plot_height/2:.1f}" '
            'text-anchor="middle" transform="rotate(-90 18 '
            f'{top + plot_height/2:.1f})">Probes per search</text>',
        )
    )
    for index, (field, label, color) in enumerate(series):
        coordinates = " ".join(point(row, field) for row in results)
        lines.append(
            f'<polyline points="{coordinates}" fill="none" stroke="{color}" '
            'stroke-width="2"/>'
        )
        legend_y = top + 18 + index * 20
        lines.append(
            f'<line x1="{width-250}" y1="{legend_y}" x2="{width-225}" '
            f'y2="{legend_y}" stroke="{color}" stroke-width="2"/>'
        )
        lines.append(
            f'<text x="{width-218}" y="{legend_y+4}">{escape(label)}</text>'
        )
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_experiment(
    output_dir: Path = Path(__file__).parent,
) -> list[dict[str, float | int]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    results = [measure(load_factor) for load_factor in LOAD_FACTORS]
    with (output_dir / "comparison.csv").open(
        "w", newline="", encoding="utf-8"
    ) as output:
        writer = csv.DictWriter(
            output, fieldnames=CSV_FIELDS, lineterminator="\n"
        )
        writer.writeheader()
        for row in results:
            writer.writerow(
                {
                    key: (
                        f"{value:.4f}"
                        if isinstance(value, float)
                        else value
                    )
                    for key, value in row.items()
                }
            )
    write_svg(results, output_dir / "comparison.svg")
    return results


if __name__ == "__main__":
    run_experiment()

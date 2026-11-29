"""Compare separate-chaining probe counts with their uniform-hashing estimates."""

import csv
import math
from pathlib import Path
from xml.sax.saxutils import escape

from src.hash_table import HashTable

CAPACITY = 4093
LOAD_FACTORS = (0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0)
CSV_FIELDS = (
    "capacity",
    "items",
    "load_factor",
    "measured_successful_probes",
    "theoretical_successful_probes",
    "measured_unsuccessful_probes",
    "theoretical_unsuccessful_probes",
)


def measure(load_factor: float, capacity: int = CAPACITY) -> dict[str, float | int]:
    """Measure successful and unsuccessful chain traversals at one load factor."""
    item_count = round(load_factor * capacity)
    buckets: list[list[str]] = [[] for _ in range(capacity)]

    for number in range(item_count):
        key = f"key-{number}"
        value, _ = HashTable.hash_trace(key)
        buckets[value % capacity].append(key)

    successful_probes = sum(
        position + 1
        for bucket in buckets
        for position, _ in enumerate(bucket)
    )
    unsuccessful_probes = 0
    for number in range(capacity):
        key = f"miss-{number}"
        value, _ = HashTable.hash_trace(key)
        unsuccessful_probes += len(buckets[value % capacity])

    actual_load = item_count / capacity
    return {
        "capacity": capacity,
        "items": item_count,
        "load_factor": actual_load,
        "measured_successful_probes": successful_probes / item_count,
        "theoretical_successful_probes": (
            1 + (item_count - 1) / (2 * capacity) if item_count else 0.0
        ),
        "measured_unsuccessful_probes": unsuccessful_probes / capacity,
        "theoretical_unsuccessful_probes": actual_load,
    }


def write_svg(results: list[dict[str, float | int]], path: Path) -> None:
    width, height = 800, 480
    left, right, top, bottom = 75, 30, 35, 65
    plot_width = width - left - right
    plot_height = height - top - bottom
    max_x = max(float(row["load_factor"]) for row in results)
    max_y = max(
        float(row[field])
        for row in results
        for field in (
            "measured_successful_probes",
            "theoretical_successful_probes",
            "measured_unsuccessful_probes",
            "theoretical_unsuccessful_probes",
        )
    )
    max_y = math.ceil(max_y * 1.1)

    def point(row: dict[str, float | int], field: str) -> str:
        x = left + float(row["load_factor"]) / max_x * plot_width
        y = top + plot_height - float(row[field]) / max_y * plot_height
        return f"{x:.1f},{y:.1f}"

    series = (
        ("measured_successful_probes", "Measured successful", "#1f77b4"),
        ("theoretical_successful_probes", "Theory successful", "#1f77b4"),
        ("measured_unsuccessful_probes", "Measured unsuccessful", "#d62728"),
        ("theoretical_unsuccessful_probes", "Theory unsuccessful", "#d62728"),
    )
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        "<title>Separate chaining probe counts</title>",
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
        dash = ' stroke-dasharray="6 4"' if "theoretical" in field else ""
        coordinates = " ".join(point(row, field) for row in results)
        lines.append(
            f'<polyline points="{coordinates}" fill="none" stroke="{color}" '
            f'stroke-width="2"{dash}/>'
        )
        legend_y = top + 18 + index * 20
        lines.append(
            f'<line x1="{width-250}" y1="{legend_y}" x2="{width-225}" '
            f'y2="{legend_y}" stroke="{color}" stroke-width="2"{dash}/>'
        )
        lines.append(
            f'<text x="{width-218}" y="{legend_y+4}">{escape(label)}</text>'
        )

    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_experiment(output_dir: Path = Path(__file__).parent) -> list[dict[str, float | int]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    results = [measure(load_factor) for load_factor in LOAD_FACTORS]
    csv_path = output_dir / "results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as output:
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
    write_svg(results, output_dir / "results.svg")
    return results


if __name__ == "__main__":
    run_experiment()

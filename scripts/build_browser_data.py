"""Bundle the public CSVs for the browser, including when opened via file://."""

import argparse
import csv
import json
from pathlib import Path


def read_daily(path):
    with path.open(newline="") as file:
        rows = csv.reader(file)
        next(rows)
        for date, mean, low, high, observed, total, missing, temp, humidity, wind in rows:
            yield [
                date,
                *[float(value) if value else None for value in (mean, low, high)],
                int(observed),
                int(total),
                int(missing),
                *[float(value) if value else None for value in (temp, humidity, wind)],
            ]


def read_hourly(path):
    with path.open(newline="") as file:
        for row in csv.DictReader(file):
            value = row["pm2_5"]
            yield [
                row["timestamp_utc"].replace(" ", "T"),
                float(value) if value and value.lower() not in {"nan", "na", "null"} else None,
            ]


def write_browser_data(directory):
    sources = {
        "daily": read_daily(directory / "serie-diaria.csv"),
        "hourly": read_hourly(directory / "exemplo-horario.csv"),
    }
    with (directory / "luanda-series.js").open("w", encoding="utf-8") as file:
        file.write("// Dados derivados dos CSV públicos. Gerado por scripts/build_browser_data.py.\n")
        file.write("window.luandaChartData = {\n")
        for key, rows in sources.items():
            file.write(f"  {key}: [\n")
            for row in rows:
                file.write(f"    {json.dumps(row, allow_nan=False)},\n")
            file.write("  ],\n")
        file.write("};\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, nargs="?", default=Path("assets/data"))
    write_browser_data(parser.parse_args().directory)

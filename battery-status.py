#!/usr/bin/env python
"""
Battery information collector for InfluxDB line protocol.

The script reads the sysfs entries for a given power_supply (default: BAT0)
and outputs a single line in InfluxDB format.
"""

from pathlib import Path
from typing import Tuple, Dict, Iterable


def read_first_line(path: Path) -> str | None:
    """Return the first line of *path*, or None if the file does not exist."""
    try:
        return path.read_text(encoding="utf-8").splitlines()[0]
    except Exception:
        return None


def read_items(base_dir: Path,
               items: Iterable[str],
               quote: bool = False) -> Dict[str, str]:
    result: Dict[str, str] = {}
    for item in items:
        val = read_first_line(base_dir / item)
        if val and val.strip():
            if quote:
                result[item] = f'"{val.strip()}"'
            else:
                result[item] = val.strip()
    return result


def collect_battery_info(measurement: str = "BAT0") -> Tuple[str,
                                                             Dict[str, str],
                                                             Dict[str, str]]:
    base_dir = Path("/sys/class/power_supply") / measurement

    # Tags
    tags = [
        "technology",
        "manufacturer",
        "model_name",
        "serial_number",
    ]
    tagdict = {k: v.replace(" ", r"\ ")
               for k, v in read_items(base_dir, tags).items()}

    # Fields
    str_fields = [
        "capacity_level",
        "status",
        "type",
    ]
    num_fields = [
        "alarm",
        "capacity",
        "charge_control_end_threshold",
        "cycle_count",
        "energy_full",
        "energy_full_design",
        "energy_now",
        "power_now",
        "present",
        "voltage_min_design",
        "voltage_now",
    ]
    str_dict = read_items(base_dir, str_fields, True)
    num_dict = read_items(base_dir, num_fields)

    return (measurement, tagdict, str_dict | num_dict)


if __name__ == "__main__":
    measurement, tags, fields = collect_battery_info()

    resultstr = (f"{measurement}"
                 f","
                 f"{','.join(f'{k}={v}' for k, v in tags.items())}"
                 f" "
                 f"{','.join(f'{k}={v}' for k, v in fields.items())}")
    print(resultstr)

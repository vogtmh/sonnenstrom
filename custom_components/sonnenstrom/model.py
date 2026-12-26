"""Power accounting and target allocation (independent of Home Assistant)."""

from dataclasses import dataclass
from datetime import datetime, time, timedelta
from math import floor


@dataclass(frozen=True)
class Load:
    key: str
    priority: int
    minimum: int
    maximum: int
    step: int
    threshold: int
    delay: int


def usable_energy(capacity: float, soc: float, minimum: float) -> float:
    return capacity * max(0, min(soc, 100) - minimum) / 100


def stepped(watts: float, minimum: int, maximum: int, step: int) -> int:
    if watts < minimum:
        return 0
    return minimum + floor((min(watts, maximum) - minimum) / step) * step


def daylight_budget(grid: float, varta: float, flexible: list[float]) -> float:
    # Export and charging are positive. Discharge is never counted as PV.
    return max(0, grid + min(varta, 0) + sum(flexible))


def allocate(
    loads: list[Load], budget: float, now: float, since: dict[str, float],
    previous: dict[str, int],
) -> dict[str, int]:
    targets: dict[str, int] = {}
    for load in sorted(loads, key=lambda item: (item.priority, item.key)):
        if budget >= load.threshold:
            started = since.setdefault(load.key, now)
        else:
            since.pop(load.key, None)
            started = None
        ready = previous.get(load.key, 0) > 0 or (
            started is not None and now - started >= load.delay
        )
        target = stepped(budget, load.minimum, load.maximum, load.step) if ready else 0
        if not target and previous.get(load.key, 0) > 0:
            since.pop(load.key, None)
        targets[load.key] = target
        budget -= target
    return targets


def clock_night(now: datetime, start: time, end: time) -> datetime | None:
    wall = now.time()
    if start == end:
        return None
    if start < end:
        return datetime.combine(now.date(), start, now.tzinfo) if start <= wall < end else None
    if wall >= start:
        date = now.date()
    elif wall < end:
        date = now.date() - timedelta(days=1)
    else:
        return None
    return datetime.combine(date, start, now.tzinfo)


def night_targets(keys: list[str], eligible: set[str], night: datetime, watts: int) -> dict[str, int]:
    if not keys or watts <= 0:
        return {}
    offset = night.date().toordinal() % len(keys)
    for key in keys[offset:] + keys[:offset]:
        if key in eligible:
            return {key: -watts}
    return {}

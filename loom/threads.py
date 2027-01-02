"""Reads a year of contributions from the public GitHub profile page."""
import datetime as dt
import re
import urllib.request

USER = "DicksonLegend"


def fetch(user=USER):
    """Return [(date, count), ...] in date order, or raise if the page looks wrong."""
    req = urllib.request.Request(
        f"https://github.com/users/{user}/contributions",
        headers={"User-Agent": "profile-loom"},
    )
    page = urllib.request.urlopen(req, timeout=30).read().decode()
    cells = {}
    for tag in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", page):
        date = re.search(r'data-date="([\d-]+)"', tag)
        cell = re.search(r'\bid="([\w-]+)"', tag)
        if date and cell:
            cells[cell[1]] = dt.date.fromisoformat(date[1])
    tips = dict(re.findall(r'<tool-tip[^>]*\bfor="([\w-]+)"[^>]*>([^<]*)', page))
    days = []
    for cell, date in cells.items():
        said = re.match(r"([\d,]+|No) contribution", tips.get(cell, ""))
        if not said:
            raise ValueError(f"no count found for {date}")
        days.append((date, 0 if said[1] == "No" else int(said[1].replace(",", ""))))
    if len(days) < 350:
        raise ValueError(f"only found {len(days)} days")
    return sorted(days)


if __name__ == "__main__":
    year = fetch()
    best = max(year, key=lambda d: d[1])
    print(f"{sum(n for _, n in year)} contributions, busiest day {best[0]} with {best[1]}")

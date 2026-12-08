"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path, encoding = "utf-8") as f:
        return json.load(f)

def normalize_city(city):
    if not city:
        return ""
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""

    if not experience:
        return None
    e = str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience",""))
    return y is not None and y <= 1

def _clean_url(url):
    if not url:
        return ""
    parts = urlsplit(url.strip())
    return f"{parts.scheme}://{parts.netloc}{parts.path}".rstrip("/").lower()

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        company = j.get("company", "").strip().lower()
        title = j.get("title", "").strip().lower()
        city = normalize_city(j.get("city", "")).lower()
        clean_u = _clean_url(j.get("url", ""))
        k = (company, title, city, clean_u)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    cleaned = [dict(j, city=normalize_city(j.get("city", ""))) for j in dedupe(jobs) if is_fresher(j)]
    return sorted(cleaned, key=lambda x: x.get("posted_on", ""), reverse=True)
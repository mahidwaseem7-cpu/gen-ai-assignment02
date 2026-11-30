"""
Clean the scraped Bano Qabil JSON before embedding (reduces retrieval noise and hallucination).

Removes:
  * 404 "Page Not Found" pages (broken LinkedIn links from the faculty page)
  * pages that contain only the site footer (login-gated student portal pages, /register)
  * pages that are only a loading screen (e.g. /interview-locations: "Loading interview locations...")
  * duplicate pages (same URL with/without trailing slash, or identical text)
and strips the navigation-menu lines that were scraped as text.

Usage:  python clean_kb.py [input.json] [output.json]
Then:   python banoqabil_rag.py banoqabil_kb_clean.json
"""
import json
import sys

NAV = {"Home", "About", "Students", "New", "Courses", "Faculty", "Campuses", "News", "Careers",
       "Contact & Complaints", "Student Portal", "Register", "Bano Qabil"}
FOOTER = "Alkhidmat Foundation Pakistan Initiative - Empowering"


def clean(records):
    kept, seen_urls, seen_text, dropped = [], set(), set(), []
    for r in records:
        url, title, text = r.get("url", ""), r.get("title", ""), (r.get("text") or "").strip()
        lines = [ln for ln in text.split("\n") if ln.strip() not in NAV]  # strip nav menu lines
        body = "\n".join(lines).strip()
        reason = None
        if title.startswith("Page Not Found") or body.startswith("404"):
            reason = "404 page"
        elif body.startswith(FOOTER) or len(body) < 40:
            reason = "footer-only / empty"
        elif "Loading" in body and len(body) < 300:
            reason = "loading screen"
        elif url.rstrip("/") in seen_urls:
            reason = "duplicate url"
        elif body in seen_text:
            reason = "duplicate text"
        if reason:
            dropped.append((reason, url))
            continue
        seen_urls.add(url.rstrip("/"))
        seen_text.add(body)
        kept.append({**r, "text": body})
    return kept, dropped


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "banoqabil_kb.json"
    dst = sys.argv[2] if len(sys.argv) > 2 else "banoqabil_kb_clean.json"
    with open(src, encoding="utf-8") as f:
        records = json.load(f)
    kept, dropped = clean(records)
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(kept, f, ensure_ascii=False, indent=2)
    print(f"{len(records)} pages -> {len(kept)} kept, {len(dropped)} dropped")
    for reason, url in dropped:
        print(f"  dropped ({reason}): {url}")
    print(f"Saved {dst}")

"""Private, deduplicated UK-remote ecommerce job matches and scheduled feed scanner.

Sources: Himalayas, Remotive and Jobicy public job APIs, plus configured official APIs.
External ChatGPT findings are explicitly user-imported; this module does not scrape LinkedIn.
"""
from __future__ import annotations

import hashlib
import time
from collections import Counter
import os
import html
import json
import re
import sqlite3
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, urlsplit, urlunsplit, parse_qsl, urlencode

import requests
from backend.job_profile import profile as career_profile, PROFILE_VERSION, eligibility, parse_hours, hours_label

SEARCH_TERMS = (
    "ecommerce", "ecommerce operations", "digital trading", "merchandising",
    "product data", "catalogue", "PIM", "Shopify", "BigCommerce", "Magento", "Akeneo",
    "marketplace", "SEO", "CRM", "digital marketing", "web analytics", "CRO",
    "website content", "CMS", "business systems", "implementation specialist",
    "merchant success", "customer onboarding", "technical account manager",
    "customer success", "product operations", "ecommerce consultant", "automation",
)
DESCRIPTION_LIMIT = 30000
SEED = (
    {
        "company": "Recruitment Juice", "title": "Digital Marketing Executive",
        "apply_url": "https://uk.linkedin.com/jobs/view/digital-marketing-executive-at-recruitment-juice-4486429677",
        "source": "ChatGPT report · LinkedIn", "hours": "20–40 hours/week, flexible",
        "employment_type": "Contract", "location": "UK remote", "score": 94,
        "reason": "Strong flexible-hours marketing fit; email, analytics, campaigns, AI skills.",
        "warning": "Salary not disclosed; confirm availability and whether a 20-hour contract is offered.",
        "confidence": "review", "posted": "2026-11-04", "salary": "",
    },
    {
        "company": "Clothes Cycle Limited", "title": "Website, CRM & Digital Analytics Specialist",
        "apply_url": "https://uk.linkedin.com/jobs/view/website-crm-digital-analytics-specialist-at-clothes-cycle-limited-4485677493",
        "source": "ChatGPT report · LinkedIn", "hours": "10–20 hours/week",
        "employment_type": "Part-time / freelance", "location": "London or remote", "score": 92,
        "reason": "Excellent Shopify, CRO, CRM, SEO and analytics fit; highly suitable hours.",
        "warning": "Listing mentions hybrid/flexible arrangements; confirm zero compulsory attendance.",
        "confidence": "review", "posted": "2026-11-03", "salary": "",
    },
    {
        "company": "Mammutmarsch", "title": "Junior Marketing Manager (m/f/d)",
        "apply_url": "https://join.com/companies/mammutmarschde/16935160-junior-marketing-manager-m-f-d",
        "source": "ChatGPT report · employer listing", "hours": "15–20 hours/week",
        "employment_type": "Freelance", "location": "UK remote", "score": 73,
        "reason": "Part-time UK remote marketing role; experience transferable from LoftyCards.",
        "warning": "Employer mentions occasional UK activities/travel; confirm whether fully remote is possible.",
        "confidence": "review", "posted": "2026-10-26", "salary": "",
    },
)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def key_for(company, title):
    def normal(s):
        return re.sub(r"[^a-z0-9]", "", s.lower())
    return hashlib.sha256((normal(company) + "|" + normal(title)).encode()).hexdigest()[:32]


class TextOnly(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.words = []

    def handle_data(self, data):
        self.words.append(data)


def plain(value, limit=3000):
    if not isinstance(value, str):
        return ""
    parser = TextOnly()
    parser.feed(value[:max(limit * 4, 30000)])
    return " ".join(html.unescape(" ".join(parser.words)).split())[:limit]


def hours_in(text):
    low, high = parse_hours(text, structured=True)
    return hours_label(low, high), low, high


def canonical_url(url):
    parsed = urlsplit(url)
    # Keep listing ID and unknown query parameters. Remove only recognised
    # tracking parameters, so two requisitions are never merged by title.
    query = sorted((key, value) for key, value in parse_qsl(parsed.query, keep_blank_values=True)
                   if not key.lower().startswith("utm_") and key.lower() not in {"fbclid", "gclid", "gh_src"})
    return urlunsplit((parsed.scheme.lower(), parsed.netloc.lower(), parsed.path.rstrip("/") or "/", urlencode(query), ""))


def listing_key(source, source_id, url):
    identity = f"{source.lower()}|{source_id}" if source_id else canonical_url(url)
    return hashlib.sha256(identity.encode()).hexdigest()[:32]


def metadata_for(row):
    metadata = dict(row.get("metadata") or {})
    if row.get("source") in ("Reed", "Adzuna"):
        metadata.setdefault("uk_market", True)
    if row.get("source") in ("Himalayas", "Remotive", "Jobicy"):
        metadata.setdefault("remote_label", True)
    return metadata


def score_row(row):
    description = row.get("description", "")
    # Old rows stored a parsed hours label, sometimes the incorrect decimal
    # suffix. Reparse the retained employer text first for those rows.
    raw_hours = row.get("hours_raw")
    if raw_hours is None:
        raw_hours = "" if parse_hours(description)[0] is not None else row.get("hours", "")
    metadata = metadata_for(row)
    metadata["description_quality"] = row.get("description_quality", "legacy_excerpt")
    result = career_profile(row.get("title", ""), description, row.get("employment_type", ""),
                            raw_hours, row.get("location", ""), metadata=metadata)
    if result:
        result["hours"] = hours_label(result["hours_min"], result["hours_max"]) or raw_hours
    return result


def valid_link(url):
    if not isinstance(url, str) or len(url) > 2000:
        return False
    try:
        p = urlparse(url)
        return p.scheme == "https" and bool(p.hostname) and not p.username and not p.password
    except ValueError:
        return False


def score_match(title, description, employment, hours, confidence):
    """Compatibility for older callers; uses the same CV + working-fit model."""
    report = career_profile(title, description, employment, hours)
    return report["score"] if report else None

def normalize(job):
    title = plain(job.get("title", ""))[:200]
    company = plain(job.get("company", ""))[:160]
    url = str(job.get("apply_url", ""))
    if not title or not company or not valid_link(url):
        return None
    raw = job.get("description", "")
    description = plain(raw, DESCRIPTION_LIMIT)
    employment = plain(job.get("employment_type", ""))[:120]
    hours = plain(job.get("hours", ""))[:120]
    source = plain(job.get("source", ""))[:120]
    source_id = plain(str(job.get("source_id") or ""), 200)
    row = {
        "key": listing_key(source, source_id, url), "company": company, "title": title,
        "apply_url": url, "canonical_url": canonical_url(url), "source": source,
        "source_id": source_id, "sources": [source], "hours_raw": hours,
        "employment_type": employment, "location": plain(job.get("location", ""))[:250],
        "description": description, "description_quality": job.get("description_quality", "full" if description else "missing"),
        "description_truncated": isinstance(raw, str) and len(raw) > DESCRIPTION_LIMIT,
        "metadata": metadata_for(job), "confidence": "review",
        "reason": plain(job.get("reason", ""))[:500] or "Review the listed responsibilities and working arrangements.",
        "warning": plain(job.get("warning", ""))[:500] or "Confirm availability and actual working terms directly.",
        "posted": str(job.get("posted") or "")[:10], "salary": plain(job.get("salary", ""))[:120],
        "expires": str(job.get("expires") or "")[:10], "manual_import": bool(job.get("manual_import")),
    }
    assessment = score_row(row)
    return {**row, **assessment} if assessment else None


def enrich(row):
    result = dict(row)
    if result.get("profile_version") != PROFILE_VERSION:
        assessment = score_row(result)
        if assessment:
            result.update(assessment)
        else:
            # Keep human decisions inspectable when the new eligibility policy
            # considers an older listing weak. Do not display obsolete scores.
            result.update(profile_version=PROFILE_VERSION, score=0, cv_score=0, lifestyle_score=0,
                          evidence_score=0, role_tags=[], role_family="Outside current role scope",
                          fit_evidence=["Insufficient relevant role evidence under the current profile."],
                          mismatches=["Outside current role scope"], unknowns=[], positive_factors=[],
                          remote_group="unknown", uk_group="unverified")
    return result


def merge_listing(previous, incoming):
    result = {**previous, **incoming, "key": previous["key"]}
    quality = {"missing":0, "summary":1, "excerpt":2, "full":3}
    old_description = previous.get("description", "")
    new_description = incoming.get("description", "")
    old_rank = quality.get(previous.get("description_quality"), 1)
    new_rank = quality.get(incoming.get("description_quality"), 1)
    if old_description and (not new_description or old_rank > new_rank or
                            len(old_description) > len(new_description) * 1.5):
        for key in ("description", "description_quality", "description_truncated"):
            if key in previous:
                result[key] = previous[key]
    for field in ("hours_raw", "employment_type", "location", "salary", "posted", "expires"):
        if not incoming.get(field) and previous.get(field):
            result[field] = previous[field]
    # Preserve explicitly imported notes even if an API later discovers the job.
    if previous.get("manual_import") or "ChatGPT" in previous.get("source", ""):
        result["manual_import"] = True
        for field in ("reason", "warning", "hours_raw"):
            if previous.get(field):
                result[field] = previous[field]
    result["sources"] = sorted(set(previous.get("sources") or [previous.get("source", "")]) |
                               set(incoming.get("sources") or [incoming.get("source", "")]))
    result["metadata"] = {**metadata_for(previous), **metadata_for(incoming)}
    if not result.get("hours_raw") and previous.get("manual_import") and previous.get("hours"):
        result["hours_raw"] = previous["hours"]
    result["identity_urls"] = sorted(set(previous.get("identity_urls",[])) | set(incoming.get("identity_urls",[])) |
                                      {canonical_url(previous["apply_url"]), canonical_url(incoming["apply_url"])})
    identities = [tuple(x) for x in previous.get("source_identities",[]) + incoming.get("source_identities",[])]
    identities += [(item.get("source",""),item.get("source_id","")) for item in (previous,incoming) if item.get("source_id")]
    result["source_identities"] = sorted(set(identities))
    return {**result, **score_row(result)}


def seed_rows():
    return [enrich({**item, "key": key_for(item["company"], item["title"]), "manual_import": True}) for item in SEED]


class MatchStore:
    def __init__(self, path):
        self.path = Path(path)

    def connect(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(self.path, timeout=15)
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE IF NOT EXISTS job_matches (
          key TEXT PRIMARY KEY, data TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'new',
          first_seen TEXT NOT NULL, last_seen TEXT NOT NULL
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS job_scans (
          id INTEGER PRIMARY KEY AUTOINCREMENT, started TEXT NOT NULL,
          finished TEXT, status TEXT NOT NULL, added INTEGER NOT NULL DEFAULT 0,
          reviewed INTEGER NOT NULL DEFAULT 0, details TEXT NOT NULL DEFAULT ''
        )""")
        columns = {c["name"] for c in db.execute("PRAGMA table_info(job_scans)")}
        for name, definition in (
            ("existing", "INTEGER NOT NULL DEFAULT 0"),
            ("saved_seen", "INTEGER NOT NULL DEFAULT 0"),
            ("sources_json", "TEXT NOT NULL DEFAULT '[]'"),
        ):
            if name not in columns:
                db.execute(f"ALTER TABLE job_scans ADD COLUMN {name} {definition}")
        stamp = now()
        for item in seed_rows():
            db.execute(
                "INSERT OR IGNORE INTO job_matches (key,data,state,first_seen,last_seen) VALUES(?,?,?,?,?)",
                (item["key"], json.dumps(item), "new", stamp, stamp),
            )
        db.commit()
        return db

    def list(self):
        with self.connect() as db:
            limit = (datetime.now(timezone.utc) - timedelta(days=45)).isoformat(timespec="seconds")
            rows = db.execute(
                "SELECT * FROM job_matches WHERE state != 'dismissed' AND (last_seen >= ? OR state='saved')",
                (limit,),
            ).fetchall()
            latest = db.execute("SELECT * FROM job_scans ORDER BY id DESC LIMIT 1").fetchone()
            history = db.execute("SELECT * FROM job_scans ORDER BY id DESC LIMIT 12").fetchall()
            def scan_record(r):
                d = dict(r)
                try:
                    d["sources"] = json.loads(d.pop("sources_json") or "[]")
                except (json.JSONDecodeError, TypeError):
                    d["sources"] = []
                return d
            visible = []
            for r in rows:
                item = enrich(json.loads(r["data"]))
                item["key"] = r["key"]
                item["description"] = item.get("description", "")[:1800]
                item["expired"] = bool(item.get("expires") and item["expires"] < datetime.now(timezone.utc).date().isoformat())
                if item["expired"] and r["state"] != "saved":
                    continue
                visible.append({**item, "state": r["state"], "first_seen": r["first_seen"], "last_seen": r["last_seen"]})
            visible.sort(key=lambda row: (row.get("score", 0), row["first_seen"], row["key"]), reverse=True)
            return {
                "matches": visible,
                "total_retained": db.execute("SELECT count(*) FROM job_matches").fetchone()[0],
                "scan": scan_record(latest) if latest else None,
                "history": [scan_record(r) for r in history],
                "total_saved": db.execute("SELECT count(*) FROM job_matches WHERE state='saved'").fetchone()[0],
                "total_dismissed": db.execute("SELECT count(*) FROM job_matches WHERE state='dismissed'").fetchone()[0],
            }

    def get(self, key):
        with self.connect() as db:
            row = db.execute("SELECT * FROM job_matches WHERE key=?", (key,)).fetchone()
            return ({**enrich(json.loads(row["data"])), "state": row["state"]} if row else None)

    def state(self, key, state):
        if state not in ("dismissed", "saved", "new"):
            raise ValueError("Invalid action.")
        with self.connect() as db:
            row = db.execute("UPDATE job_matches SET state=? WHERE key=?", (state, key))
            if row.rowcount != 1:
                raise LookupError("Match not found.")
            db.commit()

    @staticmethod
    def upsert(db, candidate, stamp, lookup):
        # Existing keys are immutable. Build identity indexes once per batch,
        # including old rows which predate source IDs.
        identity = canonical_url(candidate["apply_url"])
        source_key = (candidate.get("source", ""), candidate.get("source_id", ""))
        present = lookup["url"].get(identity) or (lookup["source"].get(source_key) if source_key[1] else None)
        if present is None:
            present = lookup["key"].get(candidate["key"])
        if present:
            previous = json.loads(present["data"])
            merged = merge_listing({**previous, "key": present["key"]}, candidate)
            db.execute("UPDATE job_matches SET data=?,last_seen=? WHERE key=?",
                       (json.dumps(merged), stamp, present["key"]))
            state = present["state"]
            row = {"key": present["key"], "data": json.dumps(merged), "state": state}
        else:
            db.execute("INSERT INTO job_matches (key,data,state,first_seen,last_seen) VALUES(?,?,?,?,?)",
                       (candidate["key"], json.dumps(candidate), "new", stamp, stamp))
            state = None
            row = {"key": candidate["key"], "data": json.dumps(candidate), "state": "new"}
        lookup["url"][identity] = row
        if source_key[1]:
            lookup["source"][source_key] = row
        lookup["key"][row["key"]] = row
        persisted = json.loads(row["data"])
        for url in persisted.get("identity_urls", []):
            lookup["url"][url] = row
        for alias in persisted.get("source_identities", []):
            lookup["source"][tuple(alias)] = row
        return state

    @staticmethod
    def identity_index(db):
        index = {"url": {}, "source": {}, "key": {}}
        for row in db.execute("SELECT key,data,state FROM job_matches"):
            item = json.loads(row["data"])
            index["key"][row["key"]] = row
            if valid_link(item.get("apply_url")):
                index["url"][canonical_url(item["apply_url"])] = row
            for url in item.get("identity_urls",[]):
                index["url"][url] = row
            if item.get("source_id"):
                index["source"][(item.get("source", ""), item["source_id"])] = row
            for identity in item.get("source_identities",[]):
                index["source"][tuple(identity)] = row
        return index

    def import_external(self, rows):
        """Import compact user-provided findings without crawling third-party sites."""
        added = existing = skipped = 0
        stamp = now()
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            lookup = self.identity_index(db)
            for row in rows:
                if not isinstance(row, dict):
                    skipped += 1
                    continue
                source = plain(row.get("source", ""))[:80] or "ChatGPT search"
                posted = str(row.get("posted", ""))[:10]
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", posted):
                    posted = ""
                candidate = normalize({
                    "title": row.get("title", ""), "company": row.get("company", ""),
                    "apply_url": row.get("apply_url", ""),
                    "source": "ChatGPT import · " + source,
                    "location": row.get("location", ""), "salary": row.get("salary", ""),
                    "posted": posted, "employment_type": row.get("employment_type", ""),
                    "hours": row.get("hours", ""),
                    "description": row.get("description") or row.get("summary", ""),
                    "description_quality": "full" if row.get("description") else "summary", "manual_import": True,
                    "reason": str(row.get("reason", ""))[:300],
                    "warning": str(row.get("warning", ""))[:300] or
                               "Imported from an external search. Verify the original listing is live and confirm its terms.",
                })
                if not candidate:
                    skipped += 1
                    continue
                state = self.upsert(db, candidate, stamp, lookup)
                if state is None:
                    added += 1
                else:
                    existing += 1
            db.commit()
        return {"added": added, "existing": existing, "skipped": skipped}

    def begin(self):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            running = db.execute(
                "SELECT started FROM job_scans WHERE status='running' ORDER BY id DESC LIMIT 1"
            ).fetchone()
            if running and running["started"] > (datetime.now(timezone.utc) - timedelta(minutes=30)).isoformat():
                raise RuntimeError("A scan is already running.")
            if running:
                db.execute("UPDATE job_scans SET status='failed',finished=?,details=? WHERE status='running'",
                           (now(), "Previous scan expired."))
            cur = db.execute("INSERT INTO job_scans (started,status) VALUES (?,'running')", (now(),))
            db.commit()
            return cur.lastrowid

    def recent_source_attempt(self, name, run_id, hours):
        cutoff = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat(timespec="seconds")
        with self.connect() as db:
            rows = db.execute("SELECT sources_json FROM job_scans WHERE id != ? AND started >= ?", (run_id,cutoff))
            for row in rows:
                try:
                    details = json.loads(row["sources_json"] or "[]")
                except (TypeError, ValueError):
                    continue
                if any(item.get("name") == name and item.get("status") not in ("not_configured","deferred") for item in details):
                    return True
        return False

    def finish(self, run_id, candidates, errors, sources_ok, source_details=None):
        added = 0
        existing = 0
        saved_seen = 0
        stamp = now()
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            lookup = self.identity_index(db)
            details_by_source = {row["name"]: row for row in source_details or []}
            for item in candidates:
                state = self.upsert(db, item, stamp, lookup)
                info = details_by_source.get(item.get("source", "").split(" · ")[0])
                if state is None:
                    added += 1
                    if info is not None:
                        info["added"] = info.get("added", 0) + 1
                else:
                    existing += 1
                    saved_seen += state == "saved"
                    if info is not None:
                        info["updated"] = info.get("updated", 0) + 1
            status = ("failed" if not sources_ok else "partial" if errors else "success")
            db.execute(
                "UPDATE job_scans SET finished=?,status=?,added=?,reviewed=?,details=?,"
                "existing=?,saved_seen=?,sources_json=? WHERE id=?",
                (stamp, status, added, len(candidates), "; ".join(errors)[:1000],
                 existing, saved_seen, json.dumps(source_details or []), run_id),
            )
            db.commit()
        return {"status": status, "added": added, "reviewed": len(candidates),
                "existing": existing, "saved_seen": saved_seen,
                "sources": source_details or [], "errors": errors}


class FeedResult(list):
    """Keep completed pages when a later request fails; record coverage limits."""
    def __init__(self, seconds):
        super().__init__()
        self.deadline = time.monotonic() + seconds
        self.raw = 0
        self.evaluated = 0
        self.rejected = Counter()
        self.requests = 0
        self.issues = []
        self.limited = False

    def fetch(self, url, *, extra_headers=None, **kwargs):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            self.limited = True
            return None
        self.requests += 1
        try:
            response = requests.get(url, timeout=min(10, max(1, remaining)), allow_redirects=False,
                                    headers={"User-Agent": "RyanFitterPrivateJobScout/1.0 (+https://ryanfitter.co.uk)", **(extra_headers or {})},
                                    **kwargs)
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, ValueError, TypeError) as error:
            detail = type(error).__name__
            if isinstance(error, requests.HTTPError) and error.response is not None:
                detail += f" (HTTP {error.response.status_code})"
            self.issues.append(detail)
            return None

    def rows(self, payload, key):
        if not isinstance(payload, dict) or not isinstance(payload.get(key), list):
            self.issues.append("Unexpected response format")
            return []
        rows = payload[key]
        self.raw += len(rows)
        return rows

    def add(self, job):
        self.evaluated += 1
        if not isinstance(job, dict) or not job.get("title") or not job.get("company") or not valid_link(job.get("apply_url")):
            self.rejected["Missing identity or valid listing URL"] += 1
            return
        allowed, reason = eligibility(str(job["title"]), plain(job.get("description"), DESCRIPTION_LIMIT))
        if not allowed:
            self.rejected[reason] += 1
            return
        item = normalize(job)
        if item:
            self.append(item)
        else:
            self.rejected["Invalid listing"] += 1


def date_stamp(value):
    if isinstance(value, (int, float)):
        try:
            return datetime.fromtimestamp(value, timezone.utc).date().isoformat()
        except (ValueError, OverflowError, OSError):
            return ""
    value = str(value or "")[:10]
    return value if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) else ""


def too_old(value, days=45):
    return bool(value and value < (datetime.now(timezone.utc) - timedelta(days=days)).date().isoformat())


def known_foreign_location(location):
    # Broad Europe/EMEA, worldwide and missing geography remain discoverable.
    if re.search(r"\b(?:uk|united kingdom|great britain|worldwide|anywhere|europe|emea|global)\b", location, re.I):
        return False
    return bool(re.fullmatch(r"(?:remote\s*[-,]?\s*)?(?:usa?|united states|canada|australia|india|germany|france|brazil|mexico|philippines|spain|netherlands|poland)(?:\s*(?:only|remote))?", location.strip(), re.I) or re.search(r"(?:,|[-–])\s*(?:united states|usa|canada|australia|india|germany|france|spain|netherlands|poland|brazil|mexico|philippines)\s*$", location, re.I))


def salary_range(low, high, currency="GBP", period=""):
    numbers = [v for v in (low, high) if isinstance(v, (int, float))]
    if not numbers:
        return ""
    mark = {"GBP":"£","USD":"$","EUR":"€"}.get(currency, currency + " ")
    return mark + "–".join(f"{v:,.0f}" for v in dict.fromkeys(numbers)) + (f" / {period}" if period else "")


def himalayas_jobs():
    result = FeedResult(100)
    api_key = os.environ.get("HIMALAYAS_API_KEY","").strip()
    headers = {"Authorization":"Bearer "+api_key} if api_key else {}
    for term in SEARCH_TERMS:
        for page in (1, 2):
            payload = result.fetch("https://himalayas.app/jobs/api/search",
                                   params={"q": term, "country": "GB", "sort": "recent", "page": page},extra_headers=headers)
            if payload is None:
                break
            rows = result.rows(payload, "jobs")
            if not rows:
                break
            for row in rows:
                if not isinstance(row, dict):
                    result.rejected["Malformed listing"] += 1
                    continue
                restrictions = row.get("locationRestrictions")
                codes = None
                if isinstance(restrictions,list):
                    tokens = [str(c.get("alpha2") or c.get("name") or "").upper() if isinstance(c,dict) else str(c).upper() for c in restrictions]
                    codes = ["GB" if token in ("UK","GB","GREAT BRITAIN","UNITED KINGDOM") or token.startswith("UNITED KINGDOM OF ") else token for token in tokens if token]
                    if restrictions and not codes:
                        codes = None
                if codes and "GB" not in codes:
                    result.rejected["Explicit non-UK eligibility"] += 1
                    continue
                posted, expires = date_stamp(row.get("pubDate")), date_stamp(row.get("expiryDate"))
                if (expires and expires < datetime.now(timezone.utc).date().isoformat()) or too_old(posted):
                    result.rejected["Expired or outside age window"] += 1
                    continue
                zones = row.get("timezoneRestrictions") or []
                zone_values = {str(z).upper().replace("UTC","").replace(":00","") for z in zones if isinstance(z, (str,int,float))}
                numeric = {int(z) for z in zone_values if re.fullmatch(r"[+-]?\d+", z)}
                warning = "Confirm remote contract, working hours and UK employment or contracting terms."
                if numeric and not ({0,1} & numeric):
                    warning += " Listed timezones may exclude UK working hours; confirm overlap."
                result.add({"title":row.get("title"),"company":row.get("companyName"),"apply_url":row.get("applicationLink"),
                            "source":"Himalayas","source_id":row.get("guid"),"description":row.get("description",""),
                            "employment_type":row.get("employmentType"),"location":"UK-eligible remote (GB listed)" if codes else "Worldwide remote" if codes == [] else "",
                            "metadata":{"remote_label":True,"country_codes":codes,"timezone_conflict":bool(numeric and not ({0,1}&numeric))},
                            "warning":warning,"salary":salary_range(row.get("minSalary"),row.get("maxSalary"),str(row.get("currency") or ""),str(row.get("salaryPeriod") or "")),
                            "posted":posted,"expires":expires})
            if page == 2:
                result.limited = True
        if result.limited and time.monotonic() >= result.deadline or result.issues:
            break
    return result


def remotive_jobs():
    # One broad fetch per scan, then local evidence assessment; the public API
    # recommends <=4 daily fetches and blocks excessive per-minute requests.
    result = FeedResult(15)
    payload = result.fetch("https://remotive.com/api/remote-jobs")
    if payload is None:
        return result
    for row in result.rows(payload,"jobs"):
        if not isinstance(row,dict):
            result.rejected["Malformed listing"] += 1
            continue
        location = str(row.get("candidate_required_location") or "")
        posted = date_stamp(row.get("publication_date"))
        if known_foreign_location(location):
            result.rejected["Explicit non-UK eligibility"] += 1
            continue
        if too_old(posted):
            result.rejected["Outside age window"] += 1
            continue
        result.add({"title":row.get("title"),"company":row.get("company_name"),"apply_url":row.get("url"),
                    "source":"Remotive","source_id":row.get("id"),"description":row.get("description",""),
                    "employment_type":row.get("job_type"),"location":location,"salary":row.get("salary",""),
                    "posted":posted,"warning":"Confirm UK hiring eligibility, contracted hours and attendance."})
    return result


def jobicy_jobs():
    result = FeedResult(35)
    # Broad geography plus individual specialisms across categories.
    queries = [{"geo":"europe"},{"geo":"anywhere"}] + [{"tag":term} for term in
        ("shopify","ecommerce","product data","marketplace","merchant success","implementation specialist","customer success")]
    for query in queries:
        cursor = None
        for page in range(2):
            params = {"count":100, **query}
            if cursor:
                params["cursor"] = cursor
            payload = result.fetch("https://jobicy.com/api/jobs",params=params)
            if payload is None:
                break
            for row in result.rows(payload,"jobs"):
                if not isinstance(row,dict):
                    result.rejected["Malformed listing"] += 1
                    continue
                location = str(row.get("jobGeo") or "")
                if known_foreign_location(location):
                    result.rejected["Explicit non-UK eligibility"] += 1
                    continue
                employment = row.get("jobType","")
                if isinstance(employment,list):
                    employment = ", ".join(x for x in employment if isinstance(x,str))
                result.add({"title":row.get("jobTitle"),"company":row.get("companyName"),"apply_url":row.get("url"),
                            "source":"Jobicy","source_id":row.get("id"),"description":row.get("jobDescription") or row.get("jobExcerpt",""),
                            "description_quality":"full" if row.get("jobDescription") else "excerpt","employment_type":employment,
                            "location":location,"salary":salary_range(row.get("salaryMin"),row.get("salaryMax"),str(row.get("salaryCurrency") or ""),str(row.get("salaryPeriod") or "")),
                            "posted":date_stamp(row.get("pubDate")),"expires":date_stamp(row.get("expiryDate")),
                            "warning":"Confirm UK eligibility, contracted hours and actual remote arrangements."})
            cursor = payload.get("nextCursor") if isinstance(payload,dict) else None
            if not cursor:
                break
            if page == 1:
                result.limited = True
        if result.issues or time.monotonic() >= result.deadline:
            break
    return result


def reed_jobs():
    result = FeedResult(100)
    key = os.environ.get("REED_API_KEY","").strip()
    if not key:
        return result
    detailed = {}
    for term in SEARCH_TERMS:
        for page in range(2):
            payload = result.fetch("https://www.reed.co.uk/api/1.0/search", auth=(key,""),
                                   params={"keywords":term,"resultsToTake":50,"resultsToSkip":page*50})
            if payload is None:
                break
            rows = result.rows(payload,"results")
            for job in rows:
                if not isinstance(job,dict):
                    result.rejected["Malformed listing"] += 1
                    continue
                posted = date_stamp(job.get("date"))
                if too_old(posted):
                    result.rejected["Outside age window"] += 1
                    continue
                employment = "Part-time / full-time" if job.get("partTime") and job.get("fullTime") else "Part-time" if job.get("partTime") else "Full-time" if job.get("fullTime") else ""
                job_id = str(job.get("jobId") or "")
                details = detailed.get(job_id)
                if details is None and job_id.isdigit() and len(detailed) < 12 and eligibility(str(job.get("jobTitle") or ""),str(job.get("jobDescription") or ""))[0]:
                    fetched = result.fetch(f"https://www.reed.co.uk/api/1.0/jobs/{job_id}",auth=(key,""))
                    details = fetched if isinstance(fetched,dict) else {}
                    detailed[job_id] = details
                details = details or {}
                if date_stamp(details.get("expirationDate")) and date_stamp(details.get("expirationDate")) < datetime.now(timezone.utc).date().isoformat():
                    result.rejected["Expired listing"] += 1
                    continue
                result.add({"title":job.get("jobTitle"),"company":job.get("employerName"),"apply_url":job.get("jobUrl"),
                            "source":"Reed","source_id":job.get("jobId"),"description":details.get("jobDescription") or job.get("jobDescription",""),
                            "description_quality":"full" if details.get("jobDescription") else "excerpt","employment_type":str(details.get("jobType") or employment) + " " + str(details.get("contractType") or ""),"location":job.get("locationName",""),
                            "salary":salary_range(job.get("minimumSalary"),job.get("maximumSalary")),"posted":posted,
                            "warning":"Confirm actual working arrangements, contracted hours and UK eligibility."})
            if len(rows)<50:
                break
            if page == 1:
                result.limited = True
        if result.issues or time.monotonic() >= result.deadline:
            break
    return result


def adzuna_jobs():
    result = FeedResult(65)
    app_id, app_key = os.environ.get("ADZUNA_APP_ID","").strip(), os.environ.get("ADZUNA_APP_KEY","").strip()
    if not (app_id and app_key):
        return result
    for term in SEARCH_TERMS:
        for page in (1,2):
            payload = result.fetch(f"https://api.adzuna.com/v1/api/jobs/gb/search/{page}",
                params={"app_id":app_id,"app_key":app_key,"results_per_page":50,"max_days_old":30,"sort_by":"date","what":term})
            if payload is None:
                break
            rows = result.rows(payload,"results")
            for job in rows:
                if not isinstance(job,dict):
                    result.rejected["Malformed listing"] += 1
                    continue
                result.add({"title":job.get("title"),"company":(job.get("company") or {}).get("display_name"),"apply_url":job.get("redirect_url"),
                            "description":job.get("description",""),"description_quality":"excerpt","source":"Adzuna","source_id":job.get("id"),
                            "employment_type":" ".join(str(job.get(k) or "").replace("_"," ") for k in ("contract_type","contract_time")).strip(),
                            "location":(job.get("location") or {}).get("display_name",""),"salary":salary_range(job.get("salary_min"),job.get("salary_max")),
                            "posted":date_stamp(job.get("created")),"warning":"Confirm actual attendance requirements and weekly hours."})
            if len(rows)<50:
                break
            if page == 2:
                result.limited = True
        if result.issues or time.monotonic() >= result.deadline:
            break
    return result


# Public job boards verified against employers' own career listings.
DEFAULT_GREENHOUSE = {"commercetools":"commercetools","shipbobinc":"ShipBob","triplewhale":"Triple Whale",
                      "mirakl":"Mirakl","pacvue":"Pacvue","thgingenuity":"THG Ingenuity"}
DEFAULT_LEVER = {"pattern":"Pattern"}


def configured_boards(env, defaults):
    value = os.environ.get(env)
    if value is None:
        return defaults
    result = {}
    for item in value.split(","):
        slug, sep, name = item.partition("=")
        if sep and re.fullmatch(r"[A-Za-z0-9_-]{1,80}",slug) and name.strip():
            result[slug] = name.strip()[:120]
    return dict(list(result.items())[:12])


def employer_jobs():
    result = FeedResult(45)
    for slug, name in configured_boards("JOB_GREENHOUSE_BOARDS",DEFAULT_GREENHOUSE).items():
        payload = result.fetch(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs",params={"content":"true"})
        if payload is None:
            continue
        for row in result.rows(payload,"jobs"):
            if not isinstance(row,dict):
                result.rejected["Malformed listing"] += 1
                continue
            location = (row.get("location") or {}).get("name","")
            if known_foreign_location(location):
                result.rejected["Explicit non-UK eligibility"] += 1
                continue
            result.add({"title":row.get("title"),"company":name,"apply_url":row.get("absolute_url"),"source":"Direct employer · Greenhouse",
                        "source_id":f"{slug}/{row.get('id')}","description":row.get("content",""),"location":location,
                        "warning":"First-party career listing. Confirm contract terms and location eligibility."})
    for slug,name in configured_boards("JOB_LEVER_BOARDS",DEFAULT_LEVER).items():
        for page in range(2):
            payload = result.fetch(f"https://api.lever.co/v0/postings/{slug}",params={"mode":"json","limit":100,"skip":page*100})
            if payload is None:
                break
            if not isinstance(payload,list):
                result.issues.append("Unexpected Lever response format")
                break
            result.raw += len(payload)
            for row in payload:
                if not isinstance(row,dict):
                    result.rejected["Malformed listing"] += 1
                    continue
                category = row.get("categories") or {}
                location = category.get("location","")
                if known_foreign_location(location):
                    result.rejected["Explicit non-UK eligibility"] += 1
                    continue
                result.add({"title":row.get("text"),"company":name,"apply_url":row.get("hostedUrl"),"source":"Direct employer · Lever",
                            "source_id":f"{slug}/{row.get('id')}","description":row.get("descriptionPlain") or row.get("description",""),
                            "employment_type":category.get("commitment",""),"location":location,
                            "metadata":{"workplace":row.get("workplaceType")},"warning":"First-party career listing. Confirm contract terms and UK eligibility."})
            if len(payload)<100:
                break
            if page == 1:
                result.limited = True
    return result


def source_registry():
    return (
        ("Himalayas", himalayas_jobs, True),
        ("Remotive", remotive_jobs, True),
        ("Jobicy", jobicy_jobs, True),
        ("Reed", reed_jobs, bool(os.environ.get("REED_API_KEY"))),
        ("Adzuna", adzuna_jobs, bool(os.environ.get("ADZUNA_APP_ID") and os.environ.get("ADZUNA_APP_KEY"))),
        ("Direct employer", employer_jobs, bool(configured_boards("JOB_GREENHOUSE_BOARDS",DEFAULT_GREENHOUSE) or configured_boards("JOB_LEVER_BOARDS",DEFAULT_LEVER))),
    )


def scan(store, run_id=None):
    if run_id is None:
        run_id = store.begin()
    errors, source_details, matched = [], [], {}
    urls = {}
    sources_ok = 0
    for label, operation, configured in source_registry():
        if not configured:
            source_details.append({"name":label,"status":"not_configured","matched":0,"detail":"Source not configured."})
            continue
        spacing = {"Remotive":6,"Himalayas":1,"Jobicy":1}.get(label)
        if spacing and store.recent_source_attempt(label, run_id, hours=spacing):
            source_details.append({"name":label,"status":"deferred","matched":0,"detail":f"Public API request spacing ({spacing} hour(s))."})
            errors.append(label + ": deferred")
            continue
        try:
            rows = operation()
            stats = rows if isinstance(rows,FeedResult) else None
            issues = stats.issues if stats is not None else []
            limited = stats.limited if stats is not None else False
            status = "partial" if (issues or limited) and (rows or stats is not None and stats.raw) else "failed" if issues else "partial" if limited else "success"
            if status != "failed":
                sources_ok += 1
            distinct = {}
            duplicates = 0
            for item in rows:
                identity = canonical_url(item["apply_url"])
                key = urls.get(identity,item["key"])
                if key in matched:
                    duplicates += 1
                    matched[key] = merge_listing(matched[key],item)
                else:
                    matched[key] = item
                urls[identity] = key
                distinct[key] = item
            scores = [item["score"] for item in distinct.values()]
            detail = "; ".join(dict.fromkeys(issues))
            if limited:
                detail += ("; " if detail else "") + "Bounded search; further pages may exist."
            if status != "success":
                errors.append(f"{label}: {detail or status}")
            source_details.append({"name":label,"status":status,"raw":stats.raw if stats is not None else len(rows),
                "evaluated":stats.evaluated if stats is not None else len(rows),"rejected":sum(stats.rejected.values()) if stats is not None else 0,
                "rejection_reasons":dict(stats.rejected) if stats is not None else {},
                "matched":len(distinct),"duplicates":duplicates,"added":0,"updated":0,
                "verification":sum(bool(item.get("unknowns")) for item in distinct.values()),
                "highest":max(scores) if scores else None,"average":round(sum(scores)/len(scores),1) if scores else None,
                "requests":stats.requests if stats is not None else None,"detail":detail})
        except (requests.RequestException, ValueError, KeyError, TypeError) as error:
            detail = type(error).__name__
            if isinstance(error,requests.HTTPError) and error.response is not None:
                detail += f" (HTTP {error.response.status_code})"
            source_details.append({"name":label,"status":"failed","matched":0,"detail":detail})
            errors.append(f"{label}: {detail}")
    return store.finish(run_id,list(matched.values()),errors,sources_ok,source_details=source_details)

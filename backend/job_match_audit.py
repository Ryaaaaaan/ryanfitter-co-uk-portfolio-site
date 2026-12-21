"""Read-only score comparison. Never opens MatchStore or writes a jobs database.

Usage: python -m backend.job_match_audit --database /path/to/jobs.sqlite3
Optional --baseline-profile path to a trusted copy of the prior scorer.
Use --fixture for synthetic or explicitly supplied public listings.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import runpy
import sqlite3

from backend.job_matches import enrich, normalize, score_row, employer_jobs
from backend.job_profile import NEGATED_OFFICE, ONSITE_WEB, parse_hours


def band(value):
    if value is None:
        return "unavailable"
    return "90–100" if value >= 90 else "80–89" if value >= 80 else "70–79" if value >= 70 else "60–69" if value >= 60 else "<60"


def distribution(rows):
    return {metric: dict(Counter(band(row.get(metric)) for row in rows))
            for metric in ("score", "cv_score", "lifestyle_score", "evidence_score")}


def caps(row):
    """Reconstruct binding version-7 overall caps using its returned components."""
    if row.get("profile_version") != 7:
        return []
    score = round(.52 * row["cv_score"] + .48 * row["lifestyle_score"]) + row.get("source_adjustment", 0)
    tests = []
    if row.get("uk_group") == "worldwide":
        tests.append(("Worldwide 74",74))
    elif row.get("uk_group") == "unverified":
        tests.append(("Unknown UK 78",78))
    if row.get("cross_border_review"):
        tests.append(("Worldwide contractor 70",70))
    if row.get("uk_restricted"):
        tests.append(("Explicit restriction 20",20))
    if row.get("remote_status","").startswith("Hybrid"):
        days = row.get("office_days")
        tests.append(("Mandatory office " + str(days or "unknown"),{1:64,2:57,3:50,4:40,5:30}.get(days,54)))
    applied = []
    for name, ceiling in tests:
        if score > ceiling:
            applied.append(name)
            score = ceiling
    return applied


def baseline_score(row, previous, corrected=False):
    if previous is None:
        return row if "score" in row else {}
    description = row.get("description") or ("" if corrected else row.get("reason",""))
    warning = row.get("warning","")
    old_parser = previous.__globals__.get("_hours")
    try:
        if corrected:
            previous.__globals__["_hours"] = lambda text: parse_hours(text, structured=False)
            description = NEGATED_OFFICE.sub(" ", ONSITE_WEB.sub(" ",description))
            warning = ""
        return previous(row.get("title",""),description,row.get("employment_type",""),row.get("hours",""),
                        row.get("location",""),warning,row.get("source",""))
    finally:
        if corrected:
            previous.__globals__["_hours"] = old_parser


def compare(rows, previous=None, include_titles=False):
    old, revised, corrected, changes = [], [], [], []
    binding, states, sources, uk, old_uk = Counter(),Counter(),Counter(),Counter(),Counter()
    newly_eligible = newly_excluded = 0
    for row in rows:
        before = baseline_score(row,previous)
        only_bugs = baseline_score(row,previous,True) if previous else {}
        after = score_row(row) if "key" in row else normalize(row)
        after = after or {}
        old.append(before)
        corrected.append(only_bugs)
        revised.append(after)
        binding.update(caps(before))
        states[row.get("state","fixture")] += 1
        sources[row.get("source","unknown")] += 1
        uk[after.get("uk_group","excluded")] += 1
        old_uk[before.get("uk_group","excluded")] += 1
        newly_eligible += not before and bool(after)
        newly_excluded += bool(before) and not after
        a,b = before.get("score"),after.get("score")
        if a != b:
            item = {"source":row.get("source"),"role_family":after.get("role_family"),"old":a,
                    "bug_only":only_bugs.get("score"),"proposed":b,"delta":b-a if a is not None and b is not None else None}
            if include_titles:
                item.update(title=row.get("title"),company=row.get("company"))
            changes.append(item)
    changes.sort(key=lambda c: abs(c["delta"]) if c["delta"] is not None else 101,reverse=True)
    return {"retained_or_sampled":len(rows),"states":dict(states),"sources":dict(sources),
            "baseline_uk_groups":dict(old_uk),"proposed_uk_groups":dict(uk),"baseline":distribution(old),"bug_only":distribution(corrected),
            "proposed":distribution(revised),"binding_v7_caps":dict(binding),
            "newly_eligible":newly_eligible,"newly_excluded":newly_excluded,"representative_changes":changes[:15]}


def read_database(path):
    # SQLite opens the file read-only. No seed insertion, migration or refresh.
    uri = Path(path).resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(uri,uri=True) as db:
        db.row_factory = sqlite3.Row
        records = [{**json.loads(row["data"]),"key":row["key"],"state":row["state"],
                    "first_seen":row["first_seen"],"last_seen":row["last_seen"]}
                   for row in db.execute("SELECT * FROM job_matches")]
        history = []
        columns = {row["name"] for row in db.execute("PRAGMA table_info(job_scans)")}
        for row in db.execute("SELECT * FROM job_scans ORDER BY id DESC LIMIT 12"):
            item = {field:row[field] for field in ("started","finished","status","added","reviewed","existing","saved_seen") if field in columns}
            if "sources_json" in columns:
                try:
                    item["sources"] = [{k:s[k] for k in ("name","status","matched","raw","evaluated","rejected","duplicates","added","updated") if k in s}
                                       for s in json.loads(row["sources_json"] or "[]")]
                except (ValueError,TypeError):
                    item["sources"]=[]
            history.append(item)
        return records,history


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--database")
    group.add_argument("--fixture",type=Path)
    group.add_argument("--public-sample",action="store_true")
    parser.add_argument("--baseline-profile",type=Path)
    parser.add_argument("--include-titles",action="store_true",help="Only for user-authorised private review or public/synthetic fixtures")
    args = parser.parse_args()
    previous = runpy.run_path(str(args.baseline_profile))["profile"] if args.baseline_profile else None
    history = None
    extra = {}
    if args.database:
        records,history = read_database(args.database)
        cutoff = (datetime.now(timezone.utc)-timedelta(days=45)).isoformat(timespec="seconds")
        extra["recent_non_dismissed"] = sum(row["state"]!="dismissed" and row["last_seen"]>=cutoff for row in records)
        extra["stored_scores"] = distribution(records)
    elif args.fixture:
        records = json.loads(args.fixture.read_text())
    else:
        feed = employer_jobs()
        records = list(feed)
        extra["feed"] = {"raw":feed.raw,"evaluated":feed.evaluated,"rejected":dict(feed.rejected),"issues":feed.issues,"limited":feed.limited}
    result = compare(records,previous,args.include_titles)
    if history is not None:
        result["recent_scans"] = history
    result.update(extra)
    print(json.dumps(result,indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

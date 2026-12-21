# Private job discovery and matching

The authenticated board at `/admin/job-matches` helps prioritise vacancies for personal review. Saving copies the vacancy into the private application tracker. Dismissing retains the decision across scans. Neither action submits an application to an employer.

## Scores and evidence (profile version 8)

- **CV and experience fit** is based on the primary role specialism, relevant responsibilities, documented tools and seniority. A strong Shopify, merchandising, catalogue, PIM or marketplace specialism can score very well independently. Explicit essential requirements outside documented experience reduce CV fit.
- **Working arrangement fit** uses the configurable `WorkingPreferences` profile in `backend/job_profile.py`. Remote is strongly preferred. Office days, mandatory attendance and incompatible location restrictions lower suitability. Weekly hours of 15–20 are ideal, 10–14 attractive, 21–30 suitable, 31–35 lower priority. Full-time is a substantial compromise. Freelance and contractor roles remain eligible.
- **Evidence confidence** records description coverage, relevant responsibilities, actual remote evidence, contracted hours, geography and engagement evidence. Unknowns are shown for verification.
- **Opportunity score** combines CV (56%) and working fit (44%), gently moderates uncertain estimates toward 65 and applies strong penalties to confirmed office attendance and geographic incompatibility. A confirmed incompatible geographic restriction caps the score at 20. Worldwide, unverified UK eligibility and individual source identities carry no blanket ceiling or source penalty.

90–100 indicates exceptional potential; 80–89 strong; 70–79 promising; 60–69 material compromises; below 60 weaker fit. These bands describe a deterministic prioritisation estimate. They do not determine employment eligibility.

Descriptions, structured source metadata and scanner warnings are stored separately. Only listing evidence informs classification. UK market metadata does not establish the employer's headquarters, incorporation or payroll arrangements. Remote-labelled jobs are flagged for verification. Optional attendance, occasional attendance, hybrid, office-based and contradictory arrangements are distinguished. Travel distance is available as a separate sort using the user's chosen reference town/postcode; actual attendance location and journey feasibility require confirmation.

The profile uses documented ecommerce trading, merchandising, Shopify, Magento, BigCommerce, Akeneo, product data, multi-channel sales, eBay, SEO, CRM, analytics, conversion and website work. LoftyCards retail operations and LOPT software/project work support systems integration, inventory, automation and product delivery. Customer/merchant success, implementation and business systems roles require relevant commerce or technical context and are assessed as transferable experience. There is no claim of formal enterprise customer-success or specialist platform experience where evidence is absent.

## Discovery

The scanner queries official APIs and assesses titles together with descriptions and source evidence. Search queries include trading, Shopify, ecommerce operations, PIM, catalogue, marketplace, website, analytics, implementation, merchant/customer success, product operations and systems automation. Generic unrelated sales, engineering, executive, compliance and similar roles are excluded.

| Source | Strategy and bounds |
| --- | --- |
| [Himalayas](https://himalayas.app/docs/remote-jobs-api) | Individual keyword searches, GB including worldwide, recent order, up to two pages per term, bounded total time. Optional `HIMALAYAS_API_KEY` uses bearer authentication. Public limits may constrain coverage. |
| [Remotive](https://github.com/remotive-com/remote-jobs-api) | One broad public feed, local role assessment, six-hour minimum attempt spacing, original attribution/link. Public results may be delayed. |
| [Jobicy](https://jobicy.com/jobs-rss-feed) | Europe/worldwide queries and individual specialism tags across categories, up to 100 results per request and up to two cursor pages when supplied. |
| [Reed](https://www.reed.co.uk/developers/jobseeker) | Optional `REED_API_KEY`, keyword search and bounded pagination, limited detail enrichment. |
| [Adzuna](https://developer.adzuna.com/docs/search) | Optional `ADZUNA_APP_ID` and `ADZUNA_APP_KEY`, UK searches, bounded pagination, attribution. Snippets have lower evidence confidence. |
| [Greenhouse](https://docs.greenhouse.io/job-board) and [Lever](https://github.com/lever/postings-api) | Selected first-party public employer boards. Configure comma-separated `slug=Display Name` values using `JOB_GREENHOUSE_BOARDS` and `JOB_LEVER_BOARDS` (empty disables). No universal ATS search. |

All requests are bounded by per-source time/page limits. Responses are not comprehensive market coverage. HTTP failures and truncated search coverage are reported even if earlier pages produced matches. Credentials belong in root-only `/etc/ryanfitter-job-feeds.env`, outside Git. Indeed and LinkedIn have no authorised direct integration. Manual import remains available for user-provided HTTPS vacancy links and summaries, and does not crawl those services. Use employer listings to confirm details.

## Persistence and re-scoring

The existing SQLite tables and application tracker remain intact. New listing JSON records retain up to 30,000 characters of normalized description, quality, original hours, stable source record ID, canonical URL and source aliases. Richer retained evidence and manual notes survive poorer imports. Comparisons use the same retained evidence. Legacy excerpts cannot be reconstructed unless a later source supplies richer data.

Canonical URLs remove known tracking parameters only. Exact source IDs or canonical URLs deduplicate repeated records. Company/title alone no longer merges separate requisitions. Existing keys and saved/dismissed decisions are retained. Distinct URLs with no shared identity remain separate because they may be genuinely different vacancies. Previously merged records cannot be recovered automatically.

All retained rows can be compared with the read-only audit tool. The board re-scores legacy rows on access without writing human decisions or application records. The board includes recent non-dismissed rows and saved rows, with all eligible rows scored before sorting and filtering. Explicitly expired vacancies are hidden from the new board and flagged if saved. Missing from a single bounded scan alone does not establish expiry. No database schema change is required for the new JSON fields.

## Operations and diagnostics

GitHub Actions schedules Monday, Wednesday and Friday at 08:00 Europe/London, selecting the GMT/BST cron slot. There is a manual workflow and a post-deployment scan. The existing restricted OIDC/SSM workflow runs as the unprivileged private admin user on its website instance. Scan history reports raw results, evaluated and rejected counts, rejection categories, identity duplicates, newly added and updated rows, verification counts, score statistics, request counts, incomplete coverage and errors. Older runs cannot supply counters they did not record. Per-source added/updated counts are attributed to the selected record after cross-source deduplication. Rejected counts include geography and age prefilters, so raw and evaluated counts differ.

## Read-only comparison

Run on an authorised snapshot or readable private database, without opening the writable store:

```sh
git show 62a4b08:backend/job_profile.py > /tmp/job-profile-v7.py
python -m backend.job_match_audit --database /path/to/jobs.sqlite3 --baseline-profile /tmp/job-profile-v7.py
python -m backend.job_match_audit --fixture backend/tests/fixtures/job_match_calibration.json --baseline-profile /tmp/job-profile-v7.py
```

The audit opens SQLite in read-only mode and prints aggregate scores, source/state counts, UK groups, reconstructed binding caps and recent scan records. The optional bug-only comparison approximates the previous scoring model after warning, hours and negation fixes. Use `--include-titles` only for private authorised review or public/synthetic examples. `--public-sample` queries the selected first-party public boards. No user state is written.

See [JOB_MATCH_AUDIT.md](JOB_MATCH_AUDIT.md) for the baseline investigation and comparison. Deployment and any production data changes require separate approval.

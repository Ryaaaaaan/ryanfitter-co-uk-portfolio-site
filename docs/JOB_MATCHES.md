# Private UK remote ecommerce job scanner

## Using the board

- Sign in at https://ryanfitter.co.uk/admin/job-matches.
- The board shows CV fit, working-arrangement fit and overall heuristic scores, role/seniority tags, hours when supplied, source attribution and explicit remote/UK caveats. Relevance is a SORT option, not a filter. Filter separately by role focus, seniority or hours.
- **Save to applications** copies a vacancy into the private tracker at `/admin/jobs`. It is not an actual job application.
- **Not relevant** dismisses a vacancy; future scans will not show it again.
- Run scan now starts an in-process, nonblocking scan of configured feed APIs (requires your authenticated session + CSRF token). The page checks for completion while it is open.
- **Import job findings** accepts the compact `{"jobs":[...]}` JSON block from the scheduled ChatGPT search. It adds up to 25 current listings, validates HTTPS URLs, applies the same role-fit profile, deduplicates by company/title and preserves saved/dismissed choices. This is a user-operated import, not a site scan or automatic ChatGPT-to-site sync.
- The three named matches from the 11 November 2026 ChatGPT search are seeded on first access, with verified job listing links and caveats. This is a *one-off import*, not a live integration with ChatGPT automation output.

## Recurring scans

`.github/workflows/job-scan.yml` targets Monday, Wednesday and Friday at **08:00 Europe/London**. Separate 07:00 and 08:00 UTC cron entries cover BST and GMT; the workflow selects the slot from the current London UTC offset. It does not compare against the runner's actual start hour, so GitHub scheduling delays do not cause the scan to be skipped.

An extra scan occurs after a successful website deployment, as a health and freshness check. Manual workflow_dispatch is also available on GitHub.

GitHub Actions assumes the existing restricted GitHub OIDC deploy role and issues an SSM command *only to the website EC2 instance*. The scan itself executes as unprivileged `ryanfitter-admin`, not root. It writes to `/var/lib/ryanfitter-admin/jobs.sqlite3` alongside (but in separate tables from) the application records.

The scanner uses approved third-party JSON sources:
- [Himalayas Remote Jobs API](https://himalayas.app/docs/remote-jobs-api) — source attributed and external apply link left unchanged.
- [Remotive public jobs API](https://remotive.com/remote-jobs/api) — source attributed and original Remotive URL preserved.
- [Jobicy public jobs API](https://jobicy.com) — European or worldwide remote postings from a public API.
- **Reed Jobseeker API** (optional, requires a Reed developer key) — official search API; no unauthorised scraping.
- **Adzuna UK jobs API** (optional, requires personal-use app ID and app key) — official search API; adhere to its terms and tier limits.

Optional API credentials are configured on the host in root-only mode-0600 `/etc/ryanfitter-job-feeds.env`, outside Git. The scan health panel reports each source as success, error or not-configured, which can confirm whether a configured Reed key is being used. Never commit credentials or share them in chat.

**Indeed**: the current feed does not ingest Indeed results. Indeed's job-search APIs require partner access, and automated scraping is not authorized without express permission. Indeed also offers a Publisher JavaScript Plugin for displaying its search experience on publisher sites; that is an embedded Indeed search, not a feed that this board can independently score, deduplicate or save. Until an approved data integration is available, add Indeed vacancies manually from the employer/Indeed listing. Do not scrape Indeed.

First-party ATS feeds such as Greenhouse/Lever may be added later for explicitly selected employers. These do not provide a universal cross-employer search API.

LinkedIn, Indeed, YunoJuno and direct employer sites are not part of the website API scanner. The ChatGPT scheduled search already runs Monday, Wednesday and Friday at approximately 08:00 Europe/London and searches publicly accessible results, including LinkedIn and Indeed. Its output now includes a compact JSON import block for this private board. The import is a user-operated bridge; there is no direct webhook from the ChatGPT automation to the site. The scanner never automates or scrapes LinkedIn/Indeed pages.

## CV, lifestyle and seniority matching

Reviewed against the latest uploaded November 2026 CV, not a model-inferred profile:
- Direct experience includes ecommerce merchandising, catalogues and promotions across 25,000+ SKUs, Shopify, BigCommerce, Akeneo PIM, Magento, SEO, marketing, analytics, CRO, email/CRM, UX-led website redesigns and eBay.
- Strongest role tags: Ecommerce, Merchandising, Product data & PIM, Marketing, SEO, Analytics & CRO, CRM & email, UX and Marketplace. Feed queries now cover ecommerce/digital and online trading, ecommerce operations, merchandising/category management, product data/PIM, platform operations, SEO/marketing, CRM/email, web analytics/CRO, marketplace and website content; the same CV profile accepts relevant analyst, coordinator, executive, specialist and manager title variations.
- Specialist **UI design** has weaker demonstrated evidence than ecommerce UX work. Pure engineering or head-of-function roles are treated cautiously.
- Role tags are derived primarily from job titles, with specification fallback. Seniority labels are title-based: Head / director, Senior / lead, Managerial title, Junior / entry, Not stated. Managerial title does not prove people management.
- **CV fit (0–100)**: skills, role area, tools and seniority observed in the CV. Explicit essential requirements for recognised commerce platforms not evidenced in the CV receive a stronger deduction than an unstated requirement; this is an evidence gap, not proof the person lacks the skill.
- **Working fit (0–100)**: remote/hybrid/office evidence and hours relative to preferred 10–30 hours/week. Unstated hours or unclear work arrangements get a modest uncertainty deduction, keeping plausible roles above confirmed full-time or office-based mismatches. Remote-labelled listings remain unverified and receive a modest caution deduction. Ecommerce phrases “onsite merchandising” and “on-site search” are treated as website work, not physical attendance, unless separate office or attendance evidence is present. Compulsory office attendance is penalised; explicitly advertised flexible working and adjustments receive a modest positive marker.
- **Overall (0–100)**: blended work and CV fit, with caps for mandatory office attendance, geographical eligibility uncertainty and overseas contractor arrangements. These are transparent heuristic estimates, not actual employer eligibility or automated machine learning.
- **Listing priority (scoring version 4)**: the board defaults to adjusted overall match score, highest first. Other orders include straight-line distance from a chosen reference town/postcode, UK-listed roles first, CV match, working fit, newest and company. The nearest-location sort uses Postcodes.io place/postcode centroids; remote or unlocated listings stay visible after mapped locations. City and listing-source filters are built from the current results, and source filters can be combined. Worldwide claims receive a **−10 working-fit** adjustment and an **overall ceiling of 74**; unspecified UK eligibility gets a **−7 working-fit** adjustment and a **ceiling of 78**. Worldwide independent contractors remain capped at **70 overall**. Himalayas results receive an additional modest **−4 overall points** to avoid letting its broad source dominate. Explicit UK-location restrictions are prioritised, but no employer location or UK payroll is inferred from them.
- **UK market vs employer country**: Reed and Adzuna UK-market feeds count as UK-listed when the location is a UK place name, not as independently verified UK-incorporated companies. Himalayas search `country=GB` includes both worldwide listings and listings that explicitly include GB in their allowed applicant countries. The scanner differentiates these and warns about incompatible listed timezones. The provider API does **not** supply the employer's country of incorporation; never label a listing UK-owned or American-owned from source or salary alone. Existing saved/dismissed matches are re-scored on access without rewriting human decisions.
- Explicit accessibility / adjustments signals mean *only that words appear in a listing*. No personal diagnosis or sensitive medical details are stored or sent to the scanner.
- A remote-job-board category is **not proof of a home-working contract**. Always review the employer listing.
- Jobs are deduplicated by company and title; saved and dismissed decisions survive scans. Existing results without stored specifications are re-scored from the available role title and summary; those scores can be less precise.
- Listing dates and vacancy availability may be stale. No automatic employer applications are made.

## Scan health and audit history

The dashboard's **View scan health & history** panel reports:
- Last run, success/partial/failure, distinct matched jobs and new matches.
- How many scanned jobs were already known; how many of those had already been saved in your dashboard.
- Total saved and dismissed matches.
- Per-source statuses including success, error and not-configured, plus each source's matching results count.
- The last 12 scans.

`job_scans` is migrated in place with extra counters and JSON source statuses. Older historical runs display **—** where the original scanner did not record a metric. A zero returned count is not a failure if an API call succeeds; source API limits can affect coverage.

## Operational verification

- Frontend builds and backend authentication/scanner tests must pass in CI.
- Deployment checks anonymous access to both `/admin/job-matches` and `/admin/api/job-matches`.
- The scheduled scanner workflow must report successful SSM execution at least once before automatic scans can be considered operational.
- Authenticated save/dismiss and scan-now should be tested in a browser, since unit tests cannot substitute for Cognito browser flows.

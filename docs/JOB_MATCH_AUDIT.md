# Job discovery audit and calibration

## Production observations

The existing main-branch scorer is version 7. The latest inspected scheduled GitHub Actions execution on 18 December 2026 ([run 50315688436](https://github.com/Ryaaaaaan/ryanfitter-co-uk-portfolio-site/actions/runs/50315688436)) completed the actual SSM scan: 118 distinct reviewed, 11 new, 107 existing, zero previously saved encountered. Per-source matching counts before deduplication were Himalayas 62, Remotive 0, Jobicy 6, Reed 99. Adzuna was unconfigured. This is 167 source matches before the old company/title deduplication reduced them to 118 distinct candidates. The paired DST-slot run was skipped as expected. The twelve latest inspected scheduled workflow runs reported success; a successful workflow may have skipped the scan due to its GMT/BST slot.

The AWS session expired and an authorised read-only identity check could not proceed. Production retained vacancy counts, score/CV/working-fit distributions, UK eligibility distribution, actual binding ceilings, full source configuration and rejected listings are therefore unverified. No production database was accessed or modified. A successful API response with zero relevant matches cannot establish market coverage, especially because the old scanner did not record raw and rejection counts.

## Confirmed defects

- Generic source warnings were concatenated into employer text before remote classification.
- The old regex could match the suffix of decimal hours, e.g. 37.5 as 5.
- Overall caps of 74 for worldwide, 78 for unverified UK eligibility and 70 for worldwide contractors, plus a four-point Himalayas deduction, compressed results.
- Titles alone restricted discovery. Search terms and categories missed commerce platform and transferable operations roles.
- Initially scored text could be longer than the retained 1,800-character description, changing subsequent assessments.
- Company/title keys merged different requisitions; a database limit of 300 preceded re-scoring and filtering.
- City was missing from a React filter memo dependency.

## Controlled comparison

Twelve synthetic listings in the versioned fixture include direct specialist, uncertain, office-based, restricted and out-of-scope vacancies. Version 7 was run directly, then with the warning, decimal-hour and remote-negation fixes approximated while retaining its original scoring model. Version 8 uses the new role and preference model.

| Opportunity band | v7 | v7 bug-only approximation | v8 |
| --- | ---: | ---: | ---: |
| 90–100 | 0 | 0 | 3 |
| 80–89 | 0 | 0 | 4 |
| 70–79 | 1 | 4 | 1 |
| 60–69 | 1 | 2 | 0 |
| Below 60 | 6 | 2 | 2 |
| Excluded | 4 | 4 | 2 |

| Synthetic vacancy | v7 | Bug-only | v8 |
| --- | ---: | ---: | ---: |
| Shopify Specialist | 48 | 71 | 95 |
| Digital Merchandiser | 52 | 74 | 88 |
| Ecommerce Operations Specialist | 54 | 72 | 90 |
| Product Data Specialist | 54 | 68 | 85 |
| Merchant Success Manager | Excluded | Excluded | 81 |
| Implementation Specialist | Excluded | Excluded | 81 |
| Ecommerce Trading Manager (office) | 50 | 50 | 41 |

Version 8 CV bands: six 90–100, two 80–89, two 70–79 and two excluded. Working-fit bands: five 90–100, three 80–89, one 60–69, one below 60 and two excluded. Evidence confidence: four 90–100, three 80–89, two 60–69, one below 60 and two excluded. In the fixture, reconstructed binding v7 caps included two hybrid-unknown, one three-day office, one worldwide contractor and one explicit restriction. The fixture is deliberately constructed to exercise edge cases and does not represent the production score distribution.

## Live public employer sample, 21 December 2026

The official Greenhouse endpoints for Triple Whale, Mirakl and ShipBob returned 95 records. Final eligibility evaluation examined 59 after 36 explicit non-UK location exclusions; another 26 unrelated or executive titles and 29 insufficient-evidence records were rejected. Four remained, all UK-listed. No request errors or page bounds were reported in this sample.

| Role | v7 | v8 |
| --- | ---: | ---: |
| Customer Success Manager, Growth, EMEA | 71 | 78 |
| Senior Marketing Manager, Mirakl Ads | 68 | 72 |
| Merchant Success Manager | Excluded | 45 |
| Senior Merchant Success Manager | Excluded | 41 |

This small live sample yielded no 80+ results. Wider eligibility initially admitted compliance and physical warehouse support roles that mentioned merchant/catalogue systems; those false positives informed the final eligibility exclusions. Other employers, cities, niche titles and incidental keywords still require iterative review. The direct ATS feed is scoped to explicitly configured boards, and unavailable full descriptions, UK eligibility and working hours remain sources of uncertainty.

## Verification and rollout

- 171 backend tests passed, including 61 relevant job matching and authentication tests.
- TypeScript check and production frontend build passed.
- Mocked Chrome browser smoke passed for workspace, CMS, combined remote/evidence/city filters and saved board presentation.
- No production deployment, database re-scoring, merge or application submission.
- Run the read-only retained database comparison described in JOB_MATCHES.md once an authorised AWS session is available. Review score and source distributions and representative changes before approving deployment. Review optional credential quotas and first-party source selection. Existing lazy re-scoring and JSON storage require no schema migration, but preserve the database using the established deployment backup workflow.

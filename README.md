# Ahmed Saber | QA Portfolio

**Junior Software QA Tester — Manual & API Testing**

Two guided, reproducible QA case studies: functional testing of a live Arabic catalogue and a REST-style API training project. These artifacts were prepared with AI assistance for review and personal reproduction; they are practice work, not additional employment or independently completed historical projects.

## Project 1 — Manual QA: Makkah stationery catalogue

**Application:** [Makkah catalogue](https://makka15store.pages.dev/)  
**Reference execution:** 27 Dec 2026, desktop Chrome. 19 scoped checks passed; no confirmed functional defects observed. No customer message or purchase was submitted, and no private business data was accessed.

- [Test plan and scope](web-test-plan.md)
- [19 test cases and execution record](web-test-cases-and-execution.csv)

Coverage: Arabic search including normalisation, empty results, pagination, category and availability filters, price ordering, image loading, inquiry basket quantity/total, persistence, and prefilled WhatsApp inquiry content.

## Project 2 — API testing: Booking lifecycle

**Application:** local in-memory REST-style training fixture. All records are synthetic; no real services contacted. 12 reference HTTP checks: **11 passed, 1 intentionally seeded validation defect reproduced**. The Postman scripts are syntax-checked; actual reference execution was via the Python runner.

| File | Purpose |
| --- | --- |
| [API contract](api-contract.md) | Endpoint rules and validation requirements |
| [Postman collection](Booking_API_QA.postman_collection.json) | 12 ordered requests with JavaScript assertions and variables |
| [Local API demo](api_demo.py) | Python training fixture including the deliberate date-order defect |
| [HTTP check runner](run_api_checks.py) | Runs all cases on a clean local server and cleans up after itself |
| [Execution evidence](execution-results.csv) | Actual statuses, expected/observed response, pass/fail |
| [BUG-001](BUG-001.md) | Reproduction steps, evidence, severity, impact and retest plan |

### Reproduce locally (Windows / Mac / Linux)

1. Download or clone this repository. Install Python 3, if needed.
2. In the repository folder run `python api_demo.py`. The service listens only on `127.0.0.1:8000`.
3. Open Postman Desktop, import `Booking_API_QA.postman_collection.json`, and run the collection in order using the provided variables. API-08 is expected to fail on the deliberately seeded date-validation bug. API-09 cleans up the synthetic invalid record when created. Stop the server with Ctrl+C.
4. To reproduce the automated reference run without Postman, run `python run_api_checks.py`. It starts and stops an isolated server on an available local port, and saves `execution-results.csv`.
5. Fix the deliberate date-comparison omission in `api_demo.py`, then rerun the checks and explain the positive, negative, boundary and regression cases. On a fixed fixture the invalid-record cleanup is skipped because no invalid booking is created.

## Scope and integrity

The public website data is a dated snapshot; re-run to document current results. Do not use any private data or real customer details. The local defect is intentional practice, not a production issue. Reproduce and understand the exercises before representing them as your own work in an interview.

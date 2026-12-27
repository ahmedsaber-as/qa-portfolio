# Manual QA case study — Makkah stationery catalogue

**Target:** https://makka15store.pages.dev/ (owner-authorized customer-facing storefront)  
**Execution date:** 27 December 2026 · **Browser:** desktop Chrome (cloud environment)  
**Purpose:** functional smoke and regression test of a real Arabic product catalogue and inquiry-list journey.

## Scope
- Catalogue load, Arabic search and normalization, negative search, pagination, availability and category filters, price sort, product image, inquiry list, quantity, total, persistence, and WhatsApp draft text.
- Out of scope: admin login/write, POS and live availability accuracy, actual purchase or messaging, security/load testing, and multi-browser/mobile compatibility. No contact was made and no private records were accessed.
- Public catalog is a dated snapshot; 452/483 item counts and prices are observations, not permanent product requirements. Use fresh fixture values on rerun.

## Test approach
Risk-based prioritization: wrong-priced or missing items, incorrect inquiry quantity/total, and search/filter errors have higher customer impact than presentation issues. Use positive, negative, boundary, state persistence, and end-to-end test cases. Restore the browser-local inquiry list afterward.

## Results
19 checks were exercised against the live public site using browser UI actions. All 19 passed the scoped assertions; **no confirmed functional defects were observed in this run**. This is not an assertion that the whole website is bug-free. See `web-test-cases-and-execution.csv` for test procedures, expected behavior, and observations.

## Next coverage
- Phone viewport, browser cross-compatibility and keyboard navigation.
- Real inventory import validation and stale snapshot handling using a private staging environment.
- Confirm product images/data across representative categories with the store owner; no private sales records needed.
- Explore error states on a controlled fixture when network requests fail; do not induce failures on production.

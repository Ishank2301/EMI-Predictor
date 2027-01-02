# EMI Predictor engineering roadmap

[Setup and current behavior](README.md) · [Live application](https://ishank-emi-planner.vercel.app/) · [Health](https://ishank-emi-planner.vercel.app/api/health)

The live FastAPI calculator computes fixed-rate payments and stores one aggregate counter per UTC day. Eligibility and payment-capacity estimators belong to the local Streamlit workflow. The two paths need different test data and release criteria.

The following work is planned. Complete each phase’s acceptance checks before promoting the next release.

## Phase 1 · Immediate hardening and technical debt

- [x] Remove the duplication between `utils/loan.py` and `hosted/loan.py` using a shared packaged module or a verified build copy. Until then, run `test_loan.py` against both functions.
- [x] Test terms of 1 and 600 months, zero and tiny positive rates, a zero budget and a negative monthly balance. Use an independent decimal reference and define when displayed values round.
- [x] Map unavailable PostgreSQL writes in `hosted/main.py` to a retryable response. Keep invalid inputs distinct from temporary failures in `hosted/app.js`.

**Acceptance** At 0% over 12 months a principal of ₹120,000 costs ₹10,000 per month. The 12% reference case in `test_loan.py` must agree to the displayed cent. Invalid terms never increment the counter.

**Phase 1 verification** — Checked loan calculation parity, boundary terms and failure handling for usage counters. 6 tests, release build and live API checks.

## Phase 2 · Production infrastructure and CI/CD

- [x] Build a multi-stage Dockerfile using `hosted/requirements.txt` and a non-root API image. Add `docker-compose.yml` for the calculator, an isolated PostgreSQL database and a versioned migration for `requests_by_day`.
- [x] Add GitHub Actions for Ruff, `python -m unittest test_loan`, endpoint tests against disposable PostgreSQL, a Docker build and a browser budget check. Exclude applicant records and model files from all public artifacts.
- [x] Give Vercel preview and development separate database credentials. Promote the validated `hosted/` release only after testing both health and calculation routes. Retain the previous release with backward-compatible tables.

**Acceptance** A clean Compose run and the preview agree on payment, interest, principal at budget and monthly balance. A rollback leaves existing counter rows intact.

**Phase 2 verification**

Compose checked payment, budget, interest and balance, then verified one counter row across an API restart. The protected preview and production passed health and payment checks with scoped counter roles. Compare all budget fields in preview and test rollback on a disposable database.

The release used the Vercel CLI. The optional Actions deployment job still needs repository settings and a production token.

## Phase 3 · Observability and benchmarking

- [ ] Capture request ID, status, release, database time and calculation latency as structured events. Omit amounts, budgets, borrower information and result rows.
- [ ] Publish a fixed numerical regression matrix and cold versus warm p95 time in CI. For the separate model track, record dataset and preprocessing versions alongside holdout classification and regression metrics.

**Acceptance** Investigate any displayed payment discrepancy above ₹0.01. Demonstrate a database failure alert and verify that a known test amount never appears in logs.

## Phase 4 · Advanced feature expansion

- [ ] Add an amortization schedule with principal, interest and remaining balance. Reconcile the final installment to eliminate residual rounding differences.
- [ ] Offer a comparison of shorter terms and extra payments with all assumptions visible. Keep model deployment behind separate review of data provenance, calibration, drift and permitted use.

**Acceptance** Every schedule ends at zero and repays the original principal. Removing extra payments reproduces the original totals. Public responses contain no eligibility verdict.

# Privacy and Pipeline Verification

**Project:** CivicPulse – Tarang Broadband Customer Support Analytics  
**Date:** 1 January 2027  
**Prepared by:** Pavan V Patil

## 1. Objective

To verify that customer personal information does not appear outside the raw input files and that the data pipeline can be rebuilt successfully from a clean database using a single command.

## 2. Personal Data Fields Identified

Based on the Business Requirements Document, the following personal data fields were considered during the privacy audit:

- `CUST_NAME` – Customer name
- `PHONE` – Customer phone number
- `ADDRESS` – Customer address

Additional alternative field names were also checked.

## 3. Repository Privacy Audit

A repository search was performed using Visual Studio Code, excluding CSV files.

| Search Field | Search Result | Observation |
|---|---|---|
| `CUST_NAME` | 3 matches in 2 files | References found in loader and test code |
| `PHONE` | 4 matches in 3 files | References found in loader, test and design documentation |
| `ADDRESS` | No results | No matching references found |
| `CUSTOMER_NAME` | No results | No matching references found |

The identified matches were code references, test references and documentation. No actual customer personal information was confirmed in the inspected snippets.

## 4. Code-Level Privacy Improvements

The loader was updated to improve personal data protection.

The following changes were made in `app/loader.py`:

- Excluded `CUST_NAME` and `PHONE` from the DuckDB table schema.
- Excluded personal information columns from database insertion.
- Updated database insertion queries to retain only approved fields.
- Retained `CUST_ID` for customer-level analysis.

The updated loader changes are included in Preeti Kumari's PR #9.

## 5. Raw Data Protection

The following checks were performed:

- The local `data/` directory was added to `.gitignore`.
- Git confirmed that the local `data/` directory is ignored.
- `git ls-files data/` returned no tracked files.

## 6. Pipeline Rebuild Verification

**Status: Successfully validated by the Loader team.**

The Loader and Checks database was rebuilt using the updated loader implementation.

### Validation Results

| Validation | Result |
|---|---:|
| CSV files processed | 12 |
| Total raw rows processed | 34,760 |
| Accepted records | 29,841 |
| Rejected records | 4,919 |
| Duplicate reject records | None |

### Database Privacy Verification

- `CUST_NAME` and `PHONE` were excluded from the `raw_tickets` schema.
- `CUST_NAME` and `PHONE` were excluded from the `rejects` schema.

### One-Command Pipeline Execution

The pipeline was executed using:

`py app/pipeline.py`

All five stages completed successfully:

1. Loader
2. Checks
3. Load Tickets
4. Build Warehouse
5. Measures

The updated pipeline executes these stages sequentially.

**Validation performed by:** Preeti Kumari (Loader and Checks)

## 7. Conclusion

The loader privacy updates and one-command pipeline integration have been completed and validated by the Loader team.

Repository searches and code-level checks also indicate progress towards the project's personal data protection requirements.

The inspected code and database schemas exclude the identified personal fields from the relevant processing and storage stages.

A complete audit of all generated outputs, logs, reports and dashboard data should also be maintained to ensure that no personal information is exposed outside the raw input files.

The pipeline rebuild and loader privacy checks have been successfully validated.
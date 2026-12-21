 # CivicPulse Phase 1 — Design Document (Tarang Broadband)

## Overview
This design outlines the DuckDB tables, row-check reason codes, and basic rules for Tarang Broadband's service ticket analytics (November 2025 to October 2026).
- Raw files are never edited by hand.
- Every row read from a monthly file is accounted for: `rows read = rows loaded + rows set aside`.
- Personal data (customer names and phone numbers) is excluded from analytics outputs, logs, and the repository.

## Tables
- **raw**: Stores tickets brought in from the monthly CSV files in a standard shape before final analytics tables are built, keeping track of source file, month, and load run ID.
  - Key columns: `load_run_id`, `source_file`, `ticket_id`, `created_raw`, `closed_raw`, `issue_raw`, `area_raw`, `state_raw`, `via_raw`, `cust_id`, `plan_raw`.
- **rejects**: Stores rows that fail validation checks so nothing is silently dropped without explanation.
  - Key columns: `load_run_id`, `source_file`, `row_number`, `reason_code`, `raw_row_summary`.
- **run log**: Records every monthly file load attempt so teams can verify what happened and avoid duplicate loads.
  - Key columns: `load_run_id`, `source_file`, `load_month`, `started_at`, `finished_at`, `status`, `rows_read`, `rows_loaded`, `rows_set_aside`, `duration_seconds`.
- **fact**: Clean ticket-level table containing valid fault tickets, cleaned timestamps, customer ID, area/issue/calendar links, resolution/waiting times, and repeat-ticket flags (same customer + same issue group within 7 days inclusive).
  - Key columns: `ticket_key`, `ticket_id`, `cust_id`, `area_key`, `issue_key`, `plan_key`, `created_at`, `closed_at`, `state_clean`, `via_clean`, `waiting_hours`, `resolution_hours`, `is_repeat_7d`, `prior_ticket_id`.
- **dimension**: Lookup tables for clean areas (including `"Unallocated"` when blank), standardized issue groups/categories, plans, and calendar dates/months.
  - Key columns:
    - Areas: `area_key`, `area_name`, `region_name`
    - Issues / categories: `issue_key`, `issue_name_clean`, `issue_group`, `is_in_scope`
    - Plans: `plan_key`, `plan_name`
    - Calendar: `date_key`, `calendar_date`, `year_month`, `week_ending_date`, `is_weekend`
- **daily**: Pre-summarized daily table by date, area, and issue/category showing tickets created, resolved/closed, still open, and backlog age metrics.
  - Key columns: `date_key`, `area_key`, `issue_key`, `tickets_created`, `tickets_resolved`, `tickets_open_eod`, `backlog_over_sla`.

## Row-Check Reason Codes
- `TEST_ROW`: Row is marked as a test entry (`TEST`) rather than a real customer fault ticket.
- `OUT_OF_SCOPE_TICKET`: Row is an installation or billing ticket, which is excluded from fault analytics.
- `MISSING_REQUIRED_FIELD`: Row is missing essential identifiers or timestamps needed to process the ticket.
- `INVALID_TIMESTAMP`: Date or time value cannot be parsed or is outside expected dates.
- `CLOSED_BEFORE_CREATED`: Close timestamp is earlier than the ticket creation timestamp.
- `DUPLICATE_TICKET`: Duplicate ticket record or same fault logged again across channels within one hour.
- `UNKNOWN_CATEGORY_OR_AREA`: Category or value fails required structure/validity checks and cannot be mapped safely.

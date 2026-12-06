# Owner acceptance CSV fixtures

These are the original seven synthetic files used by the Owner on 2026-12-06, not real merchant data. Upload each through the Data page. Do not fix the intentionally invalid files. Original file bytes verified against Git blob SHA-1.

| CSV | Rows | Intended check |
| --- | ---: | --- |
| 01_ready_78_weeks.csv | 78 | Ready; normal analysis and planning workflow |
| 02_ready_with_cautions_60_weeks.csv | 60 | Short history, limited spend variation, high correlation, no promo; Owner fit took 43s and planning was blocked |
| 03_no_promo_56_weeks.csv | 56 | Short history and missing promo; Owner fit completed but planning was blocked |
| 04_negative_promo_effect.csv | 78 | Signed promotion contribution; Owner observed signed table fallback |
| 05_blocked_short_history.csv | 40 | Insufficient history (minimum 52 weeks) |
| 06_blocked_missing_column.csv | 78 | Missing social_spend; blocked |
| 07_blocked_duplicate_week.csv | 79 | Duplicate weekly record; blocked |

Expected readiness checks are based on the existing validator. Sampling results and runtime may vary; planning must follow the actual diagnostics, not a hard-coded expected fit outcome. These fixtures support the [Owner polish specification](../../../docs/mvp-v1.2-owner-polish.md). The archive itself did not rerun tests. All seven originals were later exercised in PR #16; see [Owner polish acceptance](../../../docs/mvp-v1.2-owner-polish-acceptance.md) for observed diagnostics and outcomes. Do not require identical future fit times or diagnostics.

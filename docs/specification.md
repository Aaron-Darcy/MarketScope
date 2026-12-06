# Specification

Version 1.0 · 2 September 2026

---

## 1. Scope

MarketScope measures deposit repricing behaviour across US bank holding companies using
primary SEC EDGAR filings and Federal Reserve data, and tests whether that behaviour is
persistent across monetary-tightening cycles.

The initial release covers the largest 50 US bank holding companies by total assets.
Institutions that have since failed or been acquired are retained.

Membership is decided by what a filer reports rather than by its SIC code, under four rules
answerable from EDGAR alone:

| Rule | Test |
|---|---|
| Rankable | Reports `Assets` in at least one quarter-end of the study window |
| Deposit funded | `Deposits` reach 5 percent of assets in at least one period |
| Deposit taking | Reports interest paid on deposits under any candidate concept |
| Domestic registrant | Files a 10-K, not a 20-F or 40-F, covering fiscal 2015 or later |

Filers are then ranked on the highest total assets reported across 2015Q4–2023Q4, rather
than on a current snapshot, so an institution that stopped filing inside the window is
ranked on what it was rather than dropped.

SIC codes 6020, 6021, 6022, 6035 and 6036 are recorded as a descriptive attribute and no
longer decide membership. Screening on them loses 8 of the largest 50 deposit-taking
filers, including Goldman Sachs, Morgan Stanley and Charles Schwab under broker-dealer
codes and American Express, Discover and Synchrony under consumer finance codes. SIC 6020
is a group heading for which EDGAR holds no entities at all. See decision 0015.

Deposit funding alone does not identify a deposit-taking institution: an insurer tags
annuity and other deposit-type contracts under the same `Deposits` concept a bank uses for
its funding base, so the interest test is required alongside it. The 5 percent threshold is
not load-bearing — above $20bn of assets the largest non-depository ratio is 0.024 and the
smallest depository ratio is 0.210.

### 1.1 Research question

Primary:

> Does deposit repricing behaviour observed during one monetary-tightening cycle help
> explain cross-bank funding-cost pressure during the next?

Secondary:

> Does filing behaviour — filing delay, amendments, restatements and late-filing notices —
> carry early-warning information about subsequent fundamental deterioration?

The secondary question uses metadata the ingestion layer produces regardless, and is
reported as a subordinate investigation rather than a co-headline result.

### 1.2 Out of scope

- Price prediction of any kind.
- Failure or distress prediction. The primary question concerns explanatory persistence of
  a measurable behaviour, not forecasting institutional outcomes, and published wording
  must not imply otherwise.
- Any data source with redistribution restrictions.
- Claims of novelty. Deposit betas are well documented in the literature. The contribution
  is reproduction from primary filings at coverage, with an out-of-sample design and a
  measured error rate against regulatory data.

---

## 2. Cycle definitions

| Cycle | Window | Move | Span |
|---|---|---|---|
| Calibration | 2015Q4 – 2019Q1 | 0.16% to 2.40% | 39 months |
| Trough | 2020Q2 – 2022Q1 | 0.06% to 0.12% | — |
| Test | 2022Q1 – 2023Q4 | 0.12% to 5.33% | 21 months |

Windows are derived from the FRED federal funds series into a `dim_rate_cycle` table
rather than hardcoded, so the boundary logic is inspectable and adjustable. A cycle runs
from the last quarter at the floor to the first quarter at the peak. Rates are quarterly
averages of the monthly effective rate, the same values a beta is computed from, which is
why they differ from the target-range figures a cycle is usually quoted in and why spans
are measured between quarter ends rather than between policy meetings.

The derived calibration cycle ends at 2019Q1, a quarter earlier than the 2019Q2 originally
pinned, because the quarterly average peaks there. The derived windows are adopted as they
fall; the cross-bank ordering they produce largely holds under a one-quarter shift at
either boundary, with the exceptions recorded in decision 0023. Analysis from Milestone 2
onward reads the windows from the table and pins none of its own. The Milestone 0 scripts
keep the windows the gate was measured on, since they are the record of that measurement.

The cycles differ materially in pace and magnitude. Deposit betas are expected to run
higher in faster, larger cycles, so **absolute beta levels are not expected to transfer
between cycles and the project does not claim they will**. The hypothesis concerns
relative ordering: whether a bank that repriced faster than its peers in the calibration
cycle also repriced faster than its peers in the test cycle.

---

## 3. Metric definition

### 3.1 Comparability tiers

Different filers make different concepts available. Forcing every filer into one formula
destroys comparability silently. Cost of deposits is therefore computed at the most
precise tier each filer-quarter supports, and the tier is recorded on the row.

| Tier | Numerator | Denominator | Bank-quarters |
|---|---|---|---|
| 1 | Interest expense on deposits | Interest-bearing deposits | 2,323 |
| 2 | Interest expense on deposits | Total deposits | 491 |
| 3 | Interest expense on deposits, reconstructed from components | Best available base | 181 |
| X | Reconstruction failed completeness check | — | 71 |

Counts are across the 51-filer universe, 3,066 bank-quarters in total. Tier 1 covers 75.8
percent and 43 filers; 37 filers carry headline coverage in both cycles and can support the
persistence test.

Reconstruction resolves deposit expense by mutually exclusive category — time deposits;
savings, money market and NOW; interest-bearing demand; other domestic; foreign. Within a
category the filer's own total is used where it publishes one and the leaf concepts present
are summed otherwise, never both, because several filers tag a combined concept alongside
its parts and adding them would double count. See decision 0021.

The denominator is interest-bearing deposits wherever it can be resolved. Non-interest-bearing
deposits have a beta of zero by construction, so including them scales a bank's measured beta
by its interest-bearing share — a share that varies with business model and moved sharply
during 2022 and 2023. Total deposits is therefore not comparable across banks and is used only
where no interest-bearing base can be resolved at all.

Three routes reach that base, in order of directness, each recorded on the row:

| Provenance | Route | Tier 1 bank-quarters |
|---|---|---|
| `reported` | `InterestBearingDepositLiabilities` | 1,494 |
| `summed_components` | Domestic plus foreign components | 441 |
| `derived_residual` | Total deposits less non-interest-bearing deposits | 388 |

The residual route requires a *complete* non-interest-bearing figure. A partial one, such as a
domestic component with no foreign counterpart, would understate what is subtracted and
silently overstate the base, so it is refused rather than approximated.

Interest-bearing and non-interest-bearing deposits partition total deposits, so a reported or
summed base must reconcile with them to within 2 percent wherever all three are tagged. A base
that does not is passed over for the next route. Several filers tag a single deposit line under
the aggregate concept, and dividing by it inflates the cost of deposits by the inverse of that
line's share. A base that cannot be checked is used as reported. See decision 0027.

All denominators are two-point averages of period-end balances. Milestone 0 established
that no filer in the sample tags an average deposit balance in any taxonomy the company
facts endpoint publishes, so reported averages are not available and every row carries
`avg_method = 'endpoint'`. The endpoint publishes no filer's own extension namespace, which
was therefore never searched (decision 0029). The distinction the field was intended to record does not arise
in practice; it is retained because a filer may begin tagging averages later.

Rules:

- `metric_tier` is a column on the fact table, not a processing detail.
- Headline results are computed on tier 1 alone, then re-run including tier 2 as a
  robustness check. Both are reported.
- Cross-tier comparisons are never made without the tier being shown.
- A series whose tier changes mid-cycle is flagged and reported separately.
- Where average balances are not tagged, a two-point average of period-end balances is
  used and the row carries `avg_method = 'endpoint'` rather than `'reported'`.
- Coverage by tier and year is published on the data health page.

### 3.2 Deposit beta

Cumulative over each cycle rather than differenced quarter on quarter, which is the market
convention and materially more stable:

```
cost_of_deposits = quarterly deposit interest expense × 4
                 ÷ average interest-bearing deposits for the quarter

cumulative_beta  = Δ cost_of_deposits (cycle start → cycle peak)
                 ÷ Δ effective federal funds rate (same window)
```

Annualisation is by simple multiplication rather than compounding, and the policy rate is
converted to a decimal fraction to match, following the convention used in Federal Reserve
work on FR Y-9C filings.

### 3.3 Net interest margin

Computed where available, reported as secondary and explicitly caveated. Its denominator,
average earning assets, is inconsistently tagged and materially less reliable than cost of
deposits. It appears as context on bank pages and never as a headline result.

---

## 4. Data problems handled explicitly

Each item below is a section of `docs/methodology.md` and carries a corresponding test.

**Survivorship bias.** Failed banks stop filing. A pipeline that drops them understates
the effect being measured. Terminal filers are retained with `last_filed_period` and an
exit reason; every headline result is reported for the full sample and for surviving banks
only, and the difference is published.

A stronger form of the same problem applies before ingestion begins. A bank with no
registered securities files its periodic reports with its primary federal banking regulator
rather than the SEC, so it has no 10-K and no XBRL facts in EDGAR at all. First Republic
Bank and Signature Bank are both absent for this reason, and both are institutions where
the effect under study was most acute.

The size of that gap is measured, not assumed. Against a ranking of the largest 50 US
depository groups built from FDIC data rather than from EDGAR, 40 are reachable in EDGAR —
38 through a top-tier registrant and 2, HSBC and Santander, through a US intermediate
holding company filing a 10-K against registered debt. Of the 10 that are not:

| Cause | Count | Institutions |
|---|---|---|
| No registered securities | 3 | First Republic ($213bn), USAA ($113bn), Signature ($110bn) |
| Foreign banking organisation | 7 | Toronto-Dominion ($423bn), Bank of Montreal, UBS, Royal Bank of Canada, BNP Paribas, Bank of China, Standard Chartered |

The driver is registered securities, not corporate structure: Zions Bancorporation
dissolved its holding company in 2018, files as the bank itself, and is fully covered. The
7 foreign banking organisations are a scope boundary rather than a coverage failure — they
are not US bank holding companies and file FR Y-9C rather than 10-K — and are not
recovered. Of the 3 without registered securities, First Republic and Signature, which
failed, are recovered from regulatory data into the survivorship comparison. USAA's Call
Reports are loaded but it enters no result, since it did not fail (decision 0041). Both
counts are published on the data health page. See decision 0016.

**Partial-cycle coverage.** Terminal filers have filings through approximately fiscal 2022
but not through the mid-2023 cycle peak. Their cumulative beta is computed to the last
filed quarter, marked `partial_cycle`, and excluded from any calculation requiring a
complete cycle rather than silently truncated into it.

**Entity continuity.** Mergers create step-changes that resemble repricing behaviour. A
`bank_entity_events` table records mergers, acquisitions, CIK changes and failures;
affected bank-quarters are flagged and banks with a material mid-cycle acquisition are
shown separately in rankings. XBRL records none of these, so the events are curated by hand
in the `entity_events` seed, each citing the filing that reports it, and every citation is
checked against the filer's EDGAR history (decision 0031). An acquisition is material when it
moves the member's total deposits by a tenth or more in the quarter it completes, measured
from the filer's own balances (decision 0032).

**Fourth-quarter derivation.** Most filers do not file a fourth 10-Q, so Q4 flow items are
derived as fiscal year less the first three quarters. A fourth quarter that any filing
reports directly, as a comparative or in a quarterly trend, is used instead, because an
annual concept can differ in scope from the quarterly one (decision 0026). Derived rows
carry `q4_derived` and are tested for non-negativity and plausibility against neighbouring
quarters.

**Tag drift and restatements.** The taxonomy changes annually and filers change which
concepts they use. The company facts endpoint returns multiple values for the same period
from original and amended filings. Precedence: the most recently filed value wins for the
analytical panel. Every change of value is retained in a separate table,
`int_fact_revisions`, so restatement magnitude can be measured, which is the input to the
secondary question. A comparative that repeats a published value unchanged is not a
change.

---

## 5. Independent validation

FFIEC Call Report and FDIC BankFind data carry the same deposit and interest-expense
concepts in standardised form, quarterly, for all insured institutions including those
that later failed. They serve two purposes.

As **ground truth**, derived cost-of-deposits values are compared against the regulatory
figure and the agreement is published as a measured error rate, so the accuracy of the tag
mapping is stated rather than asserted.

As a **coverage source**, they supply the institutions EDGAR does not hold at all. This is
not optional: without regulatory data, First Republic and Signature are simply missing, and
the survivorship comparison loses the two most consequential cases. Section 4 measures that
gap at 3 of the largest 50, which is small enough that this work stays at Milestone 3 and
Milestone 1 proceeds on EDGAR alone.

The mapping is not one-to-one. FDIC data is at insured-institution level (CERT) while SEC
filings are at holding-company level (CIK), and a holding company may own several insured
banks. Validation is therefore restricted to single-bank holding companies, or CERTs are
aggregated to the holding company with the residual mismatch stated. FR Y-9C is the
holding-company-level alternative if the mapping proves too lossy.

---

## 6. Analysis

Results are reported in this order of prominence:

1. Spearman rank correlation between calibration-cycle and test-cycle betas. This is the
   headline figure: it answers the question directly and is robust to the level shift
   between cycles.
2. Quartile transition matrix between cycles.
3. Pearson correlation and OLS with R², explicitly secondary.
4. Material deviators, with a stated hypothesis for each.
5. Descriptive characteristics of high-beta banks — funding mix, deposit composition,
   size. Descriptive, not causal.
6. Error attribution: how much cross-bank dispersion is plausibly reporting difference
   rather than behaviour, using section 5.
7. Survivorship sensitivity on every headline figure.

The project does not optimise for R². If persistence is weak, that is the finding and it
is published as such.

### 6.1 Pre-registered plan

Fixed on 10 October 2026, before any cross-cycle result was computed (decision 0034).

**Sample.** A filer enters the headline if it is in the ranked fifty, has a tier 1 beta in
both cycles, has tier 1 cost of deposits in at least 80 percent of each cycle's quarters,
measures neither cycle partially, and made no material acquisition inside either cycle.
Twenty-two filers qualify. No filer is excluded for the value of its beta.

**Headline.** Spearman correlation between calibration and test betas, judged by a
one-sided permutation test of a positive correlation (100,000 permutations) with a 95
percent percentile bootstrap interval (10,000 resamples), seed 20261010. Persistence is
supported if the correlation is positive with p below 0.05. A result that does not clear
the bar is reported as not shown rather than absent: at 22 filers the bar sits at about
0.36.

**Robustness.** R1 tiers 1 and 2; R2 including filers with a material acquisition inside a
cycle; R3 excluding filers with a material acquisition between the cycles as well; R4
adding terminal filers whose test beta ends early. Each is reported beside the headline and
none replaces it.

### 6.2 Pre-registered plan: filing behaviour

Fixed on 8 November 2026, before any outcome was computed (decision 0049). The question is
the secondary one of 1.1 and is reported as subordinate to the persistence result.

**Signals.** Four, each dated by the filing that makes it public, so nothing is used before
a reader could have known it:

| Signal | Event | Dated by |
|---|---|---|
| T | A report filed within a 12b-25 extension, filed late, or announced late and never filed (decision 0048) | The notice, or the late report where there was none |
| A | A 10-K/A or 10-Q/A amending a report | The first amendment |
| R | A 10-K or 10-Q that changes a previously published net income, total assets, stockholders' equity or total deposits by 1 percent or more | The revising filing |
| D | A report filed seven or more days later after its period than the median of the filer's previous eight of the same type, with at least four to judge by | The report |

A member-quarter is *signalled* if any signal is dated in that calendar quarter.

**Outcome.** Excess deposit growth: the change in the log of the member's total deposits
from the last quarter end before the quarter to the fourth quarter end after it, less the
median of the same change across all members with both balances. A window in which a
material entity event completes (specification 4) is excluded, since a merger step is not
deterioration. A member that fails inside the window takes the lowest outcome of all. One
that leaves by merger or deregistration, or lacks either balance, is excluded.

**Sample.** Every member-quarter from 2009Q3, the first XBRL 10-Qs, to the last quarter
whose window closes inside the data the plan was fixed on, which ends at 2026Q2 (decision
0057).

**Statistic.** The probability that a signalled member-quarter's outcome is below an
unsignalled one's, ties counting half (the area under the ROC curve, 0.5 under no
information). Judged by a one-sided permutation test of a value above 0.5, permuting the
signalled label within each calendar quarter so that signals keep their timing (10,000
permutations), with a 95 percent interval from a bootstrap that resamples members rather
than member-quarters (2,000 resamples), seed 20261108. Filing behaviour is taken to carry
early-warning information if the statistic is above 0.5 with p below 0.05; otherwise the
result is reported as not shown.

**Secondary.** Each signal alone, judged the same way and reported without a claim of its
own; the Spearman correlation between days filed beyond the filer's median and excess
deposit growth across all judged reports. None replaces the primary result, and with four
signals some will clear 0.05 by chance.

---

## 7. Architecture

```
SEC EDGAR             FRED              FDIC BankFind        FFIEC bulk archives
facts, submissions    FEDFUNDS, DGS*    Call Report figures  by hand, or the committed
       │                  │                  │               extract (decision 0054)
       └──────────────────┴────────┬─────────┴───────────────────────┘
                                   │
                         Python ingestion
                rate limiting, caching, retry, schema checks
                                   │
                            DuckDB (local)
                                   │
                                 dbt
          staging → intermediate → marts, the metric through the
          marketscope library, tests recorded in the warehouse
                                   │
                    export of the site's tables to Parquet,
                    compared with the last one, committed
                                   │
              ┌────────────────────┴────────────────────┐
        static React site                       dbt documentation
        GitHub Pages                            published beside it
```

Orchestration is GitHub Actions on a weekly schedule. Filings are quarterly, so weekly
refresh is sufficient and no additional scheduler is warranted at this scale. The refresh
proposes a changed export as a pull request rather than publishing it (decision 0055).

### 7.1 Model layout

```
staging/
  stg_sec__company_facts
  stg_sec__submissions
  stg_sec__filings
  stg_sec__tickers
  stg_fred__series
  stg_fdic__financials
  stg_ffiec__deposit_balances

intermediate/
  int_rate_cycles
  int_deposit_cost          (Python model)
  int_deposit_balances      (Python model)
  int_fact_revisions        (Python model)
  int_regulatory_deposit_cost (Python model)
  int_regulatory_average_balances (Python model)
  int_filing_timeliness     (Python model)

marts/
  dim_bank
  dim_date
  dim_rate_cycle
  bank_entity_events
  fct_bank_quarter
  fct_deposit_beta
  fct_filing
  mart_bank_overview
  mart_cross_bank_comparison (Python model)
  mart_persistence_result (Python model)
  mart_recovered_beta (Python model)
  mart_filing_behaviour     (Python model)
  mart_filing_signal        (Python model)
  mart_data_quality
  mart_pipeline_status
  mart_edgar_coverage
```

`int_deposit_cost` is a dbt Python model that resolves each bank-quarter through the
`marketscope` library — restatement precedence, fourth-quarter derivation, the quarterly
panel, and tier and provenance assignment — so the metric has one implementation rather than
a Python one for analysis and a SQL one for the warehouse. The fact precedence, harmonised
expense, harmonised balance and bank-quarter panel steps are therefore not separate models.
See decision 0024.

`int_fact_revisions` records every change of value within a load, through the same
library precedence the panel uses. The company facts endpoint keeps every filing's value
for a period, so one load holds the full revision history EDGAR publishes, and a snapshot
on the raw fact table would add only changes to the endpoint's own content between loads.
That snapshot is deferred until a scheduled refresh shows it is needed. See decision 0028.

The site does not read the warehouse. The tables it reads are exported to Parquet in
`data/site/` and committed, so a public build needs nothing that cannot be checked out. See
decision 0044.

Sources carry freshness checks dated by their data, except the FFIEC archives, which are a
fixed set of quarters. Tag-fallback resolution lives in the `marketscope` library rather
than in macros, since the panel is resolved in a Python model (decision 0024), and cycle
windows are derived in `int_rate_cycles` and `dim_rate_cycle`. The one macro records each
test's latest outcome in the warehouse for the data health page (decision 0052). Generated
dbt documentation is published alongside the site.

### 7.2 Tests

Standard `unique`, `not_null`, `relationships` and `accepted_values` on all keys and
dimensions, plus:

- no duplicate bank-quarter in `fct_bank_quarter`
- `metric_tier` within the defined set
- `cost_of_deposits` within 0 to 8 percent annualised; breaches warn rather than null
- `deposits > 0` wherever deposit interest expense is non-null
- derived Q4 values non-negative and within band of neighbouring quarters
- at least 80 percent quarterly coverage for any bank in a headline result
- terminal filers present in the fact table, as a regression test against reintroducing
  survivorship bias
- row-count and tier-coverage change detection between runs

---

## 8. Presentation

Seven pages:

1. **Overview** — the finding, the survivorship comparison, and an explicit statement of
   what is and is not claimed.
2. **Bank explorer** — cost of deposits against federal funds, beta by cycle, metric tier
   and coverage, filing history, supporting fundamentals.
3. **Cross-bank comparison** — rankings, distributions, cycle-on-cycle scatter, quartile
   transitions.
4. **Deposit beta persistence** — full case study.
5. **Filing behaviour** — secondary case study.
6. **Data health** — pipeline status, test results, coverage, freshness.
7. **Methodology** — harmonisation, approximations, exclusions, validation error rates.

The decision record is published beside them as a searchable log, so a decision a page cites
can be read where it is cited.

Built as a static React application with Apache ECharts, which reads the committed export
in the browser and computes its figures there, deployed at no running cost. It replaced the
Evidence 40 pages, which read as a report rather than a site a reader could navigate,
search and filter (decision 0046).

---

## 9. Milestones

| # | Deliverable | Exit condition |
|---|---|---|
| 0 | Feasibility profiling on the twelve-bank sample | Gate criteria in 9.1 all pass. **Passed** |
| 1 | Hardened ingestion, DuckDB load, staging models | Full universe ingests reproducibly. **Passed:** 51 members, 1.81m facts, four staging models, 21 tests green |
| 2 | Harmonisation, bank-quarter panel, restatement precedence, entity events, beta | `fct_deposit_beta` populated with tiers. **Passed:** 102 rows for 51 members across both cycles, 89 betas, each carrying both endpoint tiers and a flag for material entity events; 3,066 bank-quarters resolved; 48,206 revisions and 53 verified entity events recorded; 100 dbt tests, 2 warning by design. Bank-quarter event flags move to `fct_bank_quarter` at Milestone 4 (decision 0033) |
| 3 | Cycles, rank persistence, survivorship sensitivity, regulatory validation | Headline figure exists and is defensible. **Passed:** Spearman +0.590 across 22 filers, p 0.002, on the plan pre-registered in 6.1; robustness variants +0.534 to +0.629; +0.640 with SVB, First Republic and Signature; tag mapping within 1.1bp of Call Reports at the median; endpoint averaging 0.6bp at the median, headline +0.617 on reported averages (decision 0041) |
| 4 | Site: overview, bank explorer, comparison, primary case study; `fct_bank_quarter` with entity event flags | Deploys publicly. **Passed:** deployed to GitHub Pages on 4 November 2026 from `main`, four pages reading the committed export; the bank explorer's filing history moves to Milestone 5 (decision 0047) |
| 5 | Filing behaviour case study, data health page, dbt tests and docs | Tests green, coverage published. **Passed:** filing behaviour shown at 0.533 on the plan of 6.2, with a member interval including 0.5 (decision 0050); data health page published with every test's outcome, coverage by tier and year, freshness and the EDGAR gap; 275 dbt nodes, two warnings by design; every model and column documented and the docs published (decision 0053) |
| 6 | Methodology, README, scheduled refresh | Unattended refresh runs green. **Passed:** the weekly refresh ran green on GitHub and proposed its export as a pull request; its first run found and led to the fixes of decisions 0057 and 0058 (decision 0059) |

### 9.1 Feasibility gate

Proceed past Milestone 0 only if all hold across the twelve-bank sample:

- **G1** At least nine banks yield a tier 1 or tier 2 cost-of-deposits series for at least
  80 percent of quarters in 2015Q4–2019Q2. **Passed: 12 of 12.**
- **G2** The same holds for at least 80 percent of quarters in 2022Q1–2023Q4. **Passed: 11
  of 12.** The exception is SVB, whose filings end in 2022Q4 — a partial cycle by
  construction, handled under section 4 rather than a coverage defect.
- **G3** Every terminal filer is retrievable through its final filed quarter. **Passed:**
  SVB to 2022-12-31, PacWest to 2023-09-30.
- **G4** Ally Financial's test-cycle cost of deposits exceeds Zions Bancorporation's by a
  material and economically sensible margin. **Failed: +0.085 against a 0.10 threshold.**
  The contrast is present and correctly signed but below the margin set in advance. The
  premise that a branch-funded regional is a slow repricer does not hold for the test cycle:
  Zions carries the second-highest non-interest-bearing deposit share in the universe at 44.6
  percent and still reprices mid-pack at 0.612. See decisions 0019 and 0022.
- **G4′** Replacing G4 for construct validity: across the universe, a bank's
  non-interest-bearing deposit share correlates negatively with its cumulative deposit beta,
  since balances that pay nothing by construction cannot reprice. **Passed:** Spearman −0.358
  across 30 filers with a plausible headline-tier beta, −0.409 across all 32. Predicted
  negative before measurement. Rerun on the reconciled deposit base of decision 0027, which
  makes all 32 betas plausible: −0.356.
- **G5** Q4 values are derivable for at least 80 percent of bank-years. **Passed: 92.3
  percent** on interest expense on deposits, 180 of 195 bank-years.
- **Benchmark** The industry cumulative interest-bearing deposit beta computed here must
  land near the published Federal Reserve figure of roughly 0.40 for both cycles, which
  tests units, averaging and tag mapping together. **Passed:** 0.354 calibration, 0.480
  test.

### 9.2 Fallbacks

In order of preference, if the gate fails:

1. Broaden the metric to total interest expense over average interest-bearing liabilities.
   Less precise, more consistently tagged, still economically meaningful.
2. Shorten the calibration window to 2016Q1–2019Q2 if early coverage is the binding
   constraint.
3. Move the primary metric source to FFIEC Call Report data and reposition XBRL as a
   comparison exercise. This preserves the question but changes the engineering emphasis,
   so it is a last resort.

Whichever path is taken, the decision and its supporting evidence are recorded in
`docs/decisions.md`.

---

## 10. Deferred

Snowflake rebuild with marts materialised down for serving · broader company coverage and
comparator · Power BI layer distributed as a `.pbix` with screenshots and a recorded
walkthrough rather than hosted live · market risk analytics, which is the point at which a
paid data licence first becomes necessary · anomaly detection, capped at a z-score
baseline and one isolation forest with honest evaluation.

---

## Revision history

| Date | Change |
|---|---|
| 2026-12-06 | Milestone 6 closed: the refresh runs green unattended. See decision 0059. |
| 2026-12-06 | Section 6.2's sample closes at 2026Q2, the data the plan was fixed on, so a later load cannot move a result computed once. See decision 0057. |
| 2026-12-04 | Milestone 6 recorded as built and held open until the first unattended refresh runs green. See decision 0056. |
| 2026-12-02 | Section 7's diagram drawn as built: four sources with the FFIEC extract, the library behind the metric, the compared and committed export, and the site and documentation it feeds. The refresh proposes changes as a pull request (decision 0055). |
| 2026-11-28 | Section 8 records the decision log published beside the seven pages. |
| 2026-11-24 | Milestone 5 closed: the filing behaviour study, the data health page and the dbt documentation are built and published. Run-on-run change detection moves to the scheduled refresh. See decision 0053. |
| 2026-11-23 | Section 7.1 no longer says macros resolve tag fallbacks and cycle windows: since decision 0024 the first is in the library and the second in two models. Freshness checks and the test-results macro are recorded as built. |
| 2026-11-17 | `mart_edgar_coverage` added to 7.1: the two counts of the EDGAR coverage gap section 4 publishes on the data health page, read from the committed reference audit. |
| 2026-11-16 | `mart_pipeline_status` added to 7.1: each source's last load, rows and span of data, for the data health page. |
| 2026-11-15 | `int_bank_universe` leaves 7.1: membership is decided outside the warehouse and committed as a seed (decision 0018), and `dim_bank` is the member dimension. `dim_date` is built at the quarterly grain of the panel. See decision 0051. |
| 2026-11-11 | `fct_filing` and `mart_filing_signal` added to 7.1: the filing history the bank explorer shows, and every filing signal of 6.2 with what followed it. |
| 2026-11-10 | `mart_filing_behaviour` marked in 7.1 as a dbt Python model: the result of 6.2 and each signal alone, computed through the library the analysis uses. |
| 2026-11-08 | Section 6.2 added: the filing behaviour analysis pre-registered before any outcome was computed — four signals dated by the filing that publishes them, excess deposit growth over the following year, and a permutation test within calendar quarters. See decision 0049. |
| 2026-11-07 | `int_filing_timeliness` marked in 7.1 as a dbt Python model: it judges each report against its statutory deadline through the library the analysis uses. See decision 0048. |
| 2026-11-06 | `stg_sec__filings` added to 7.1: the periodic reports, their amendments and late-filing notices that specification 1.1's secondary question reads. |
| 2026-11-05 | Milestone 4 closed: the site deploys publicly from `main`. The bank explorer's filing history moves to Milestone 5 with the filing records it reads. See decision 0047. |
| 2026-11-04 | Section 8 records that the site is a static React application reading the export in the browser, replacing Evidence 40; section 7 follows, and the custom frontend leaves the deferred list in section 10. See decision 0046. |
| 2026-11-03 | Section 8 records that the site is built on Evidence 40.1.8, pinned, rather than on Evidence Core, which does not build static sites. See decision 0045. |
| 2026-11-02 | Section 7.1 records that the site builds from a committed Parquet export of the tables it reads rather than from the warehouse. See decision 0044. |
| 2026-11-02 | `mart_persistence_result` and `mart_recovered_beta` added to 7.1: the headline, each robustness variant and the survivorship comparison as the site states them, and the two failed banks the comparison page shows, computed through the persistence library. See decision 0043. |
| 2026-11-02 | `mart_cross_bank_comparison` marked in 7.1 as a dbt Python model: it places members in the pre-registered samples through the persistence library rather than a second implementation of the rules in SQL. See decision 0042. |
| 2026-10-30 | Milestone 3 closed: the headline is pre-registered, robust to its variants and to survivorship, and validated against Call Reports for both the tag mapping and endpoint averaging. Section 4 records that First Republic and Signature are recovered into the survivorship comparison and USAA enters no result. See decision 0041. |
| 2026-10-28 | `stg_ffiec__deposit_balances` and `int_regulatory_average_balances` added to 7.1: Call Report quarterly averages from the FFIEC bulk archives, read from disk, against which endpoint averaging is measured on the basis each group's averages reconcile to. See decisions 0038 and 0039. |
| 2026-10-13 | Regulatory cost of deposits built from FDIC Call Report figures with the XBRL metric's own arithmetic; `stg_fdic__financials` and `int_regulatory_deposit_cost` added to 7.1. The endpoint-averaging error is not measurable from this source. See decision 0035. |
| 2026-10-10 | Section 6.1 added: the persistence analysis pre-registered before computation — sample rules, statistic, test, interval, interpretation and four robustness variants. See decision 0034. |
| 2026-10-09 | Milestone 2 closed: `fct_deposit_beta` populated with tiers and entity event flags, revisions and entity events recorded. Flagging individual bank-quarters moves with `fct_bank_quarter` to Milestone 4. See decision 0033. |
| 2026-10-07 | Materiality of an entity event defined in section 4 as a deposit step of a tenth or more in the quarter it completes. `int_deposit_balances` added to the model layout in 7.1. See decision 0032. |
| 2026-10-07 | Entity events in section 4 curated in the `entity_events` seed, each citing the filing that reports it, checked against EDGAR. See decision 0031. |
| 2026-10-05 | Averaging finding in 3.1 narrowed to the taxonomies the company facts endpoint publishes. It publishes no filer extension namespace, so the statement that extension namespaces were searched was wrong. See decision 0029. |
| 2026-10-05 | Revisions recorded as changes of value in `int_fact_revisions`, added to the model layout in 7.1. The snapshot on the raw fact table is deferred, since one load of the company facts endpoint already carries every filing's value. Section 4 names the table. See decision 0028. |
| 2026-10-04 | G4′ result in 9.1 annotated with its rerun on the reconciled deposit base: −0.356 across 32 filers, none excluded. The recorded pass is unchanged. |
| 2026-10-03 | Interest-bearing base in 3.1 must reconcile to total deposits less non-interest-bearing deposits where all three are tagged, and is passed over for the next route where it does not. Provenance table restated across the universe as tier 1 bank-quarters; it still showed twelve-bank sample filer counts. See decision 0027. |
| 2026-10-03 | Fourth-quarter derivation in section 4 runs only where no filing reports the quarter directly. BNY Mellon's 10-K tags domestic deposit expense under the concept its 10-Qs use for the total, so its derived quarters were wrong in every year they could be checked. See decision 0026. |
| 2026-09-30 | Tier table in 3.1 restated across the universe. Tiers 1 and 2 still carried twelve-bank sample figures, 708 and 3 bank-quarters, beside universe figures for tiers 3 and X; across the universe they are 2,323 and 491. |
| 2026-09-30 | Model layout amended: `int_deposit_cost` is a dbt Python model calling the `marketscope` library, replacing the four intermediate SQL models that would have reimplemented the metric. See decision 0024. |
| 2026-09-25 | Cycle windows restated as derived by `dim_rate_cycle`: calibration 2015Q4–2019Q1, test 2022Q1–2023Q4, rates as quarterly averages. Analysis reads windows from the table. See decision 0023. |
| 2026-09-13 | G4 recorded as failed and replaced by a cross-sectional construct-validity criterion. Deposit expense and non-deposit funding concept lists completed against the full universe and resolved by mutually exclusive category; tier X falls from 184 bank-quarters to 71. |
| 2026-09-09 | Milestone 1 closed: committed universe seed, DuckDB load of 51 filers, dbt staging models. Pinned filers seated alongside the ranked fifty, taking the universe to 51. |
| 2026-09-09 | Universe membership moved from SIC codes to four reported-behaviour rules; SIC retained as descriptive. EDGAR coverage gap measured against an FDIC-derived ranking at 3 of 50 for want of registered securities and 7 of 50 for foreign banking organisations. Regulatory ingestion confirmed at Milestone 3. |
| 2026-09-02 | Version 1.0. Initial specification. |
| 2026-09-08 | G4 and benchmark passed; Milestone 0 gate closed. Denominator fixed as interest-bearing deposits with three resolution routes. Completeness check added for reconstructed numerators, excluding 31 M&T bank-quarters. Annualisation convention recorded. |
| 2026-09-04 | Milestone 0 results. Tier denominators restated as endpoint averages, since no filer tags average deposit balances. Tier availability recorded. Survivorship section extended to banks absent from EDGAR entirely. Regulatory data promoted from validation to coverage source. Gate criteria annotated with outcomes; G4 remains open. |

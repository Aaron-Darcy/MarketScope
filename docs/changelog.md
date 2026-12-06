# Changelog

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Newest first.

## [Unreleased]

### Added

- `--skip-load` and `--skip-freshness` on the refresh, to rebuild and compare on a
  workstation after a change to the models without reloading every source.
- Every decision the methodology and the decision log cite, as "(0044)", "decision 0049"
  or "decisions 0038 and 0039", links to its entry in the log, without touching figures,
  years or code. Links within the site from a rendered document are followed by the router
  rather than reloading the page. The case studies' citations of decisions 0034, 0049 and
  0050, the methodology's introduction and the footer link to the log on the site rather
  than to the file on GitHub.
- The decision log at `/decisions`: `docs/decisions.md` entry by entry, newest first, with
  each entry's date and status and a search across them. An entry without a date or a
  status stops the build rather than being shown without one.
- The methodology page at `/methodology`, the seventh page of specification 8. It renders
  `docs/methodology.md` itself with `marked` 18.4.0, pinned, with a section list beside
  it and every heading anchored as GitHub anchors it, so the links the other pages make to
  a section land on it. Those links now stay on the site rather than leaving for GitHub.
  The site workflow runs when the methodology changes.
- `.github/workflows/refresh.yml`: the refresh every Monday at 06:17 UTC and on demand.
  An export that changes is opened as a pull request with the comparison as its
  description; a refused one fails the run and uploads dbt's results.
- `python -m marketscope.refresh`: load every source, `dbt build`, `dbt source freshness`,
  export to a staging directory, compare with the committed export, and replace it only if
  the comparison accepts it, writing the comparison as Markdown. A failure at any step
  leaves the committed export as it was.
- `marketscope.export_changes`: the row-count and tier-coverage change detection of
  specification 7.2. A new export is compared with the committed one and refused if a table
  loses more than 2 percent of its rows or disappears, or the tier 1 share of bank-quarters
  falls by more than 2 points (decision 0055).
- `data/ffiec/call_items.parquet`: the Call Report items of the regulatory groups'
  institutions, committed so a run without the hand-downloaded archives can rebuild the
  averaging error (decision 0054). The pipeline writes it whenever it reads the archives
  and loads it when they are absent.
- Methodology section 12, pipeline health: how the test results, coverage, freshness, EDGAR
  gap and documentation on the data health page are produced, and what is not built.
- The generated dbt documentation is published with the site at `/dbt/` and linked from
  the footer as Warehouse models. The site workflow generates it from the project files
  against an in-memory database, so it carries every description and the lineage but no
  column types, and rebuilds the site when a dbt file changes.
- `tests/test_dbt_docs.py`: every model has a description, every column a schema file lists
  has one, and every column of every table the site publishes is listed. It reads the
  schema files and the committed export, so it runs in CI without a warehouse. It found
  fifteen listed columns the descriptions had missed. `types-PyYAML` joins the development
  dependencies so the test type-checks.
- Column descriptions for every dimension and fact table, with shared doc blocks for the
  columns that recur across models: the CIK, the registrant name, the quarter end, the
  metric tier, the cycle name, balance provenance and the policy rate. The marts the site
  reads are described column by column as well, and so are the intermediate and staging
  models.
- The data health page at `/health`, as specification 8 describes it: the outcome of every
  dbt test by the model it reads, with the two warnings named and explained; bank-quarters
  by comparability tier for every year; each source with its last load, span of data and
  the age of its newest data at the load; and the EDGAR coverage gap, 40 groups reachable,
  3 with no registered securities and 7 foreign banking organisations, each named.
- The export carries the data health tables: coverage by tier and year, the pipeline
  status, the EDGAR coverage gap and the outcome of every dbt test, sixteen tables in all.
  A table can be exported through a query, which publishes the test outcomes without the
  run times the warehouse keeps. The run hook removes tests the project no longer defines.
- `mart_edgar_coverage`: the largest fifty depository groups by FDIC data with how EDGAR
  reaches each, read from the committed reference audit through a dbt source on the file:
  40 reachable, 7 foreign banking organisations, 3 with no registered securities.
- `mart_data_quality`: bank-quarters by comparability tier and calendar year, the coverage
  specification 3.1 publishes, with quarters that resolve a balance and no cost counted
  rather than dropped. A test holds the counts to the fact table.
- `mart_pipeline_status`: one row per raw source with its last load, row count, span of
  data and the lag from its newest data to the load.
- Freshness checks on the SEC, FRED and BankFind sources, each dated by the data rather than
  the load: the newest filing, observation or Call Report quarter, with thresholds set by
  how often each source publishes. `dbt source freshness` runs them. The FFIEC archives
  cover a fixed set of quarters and are not checked.
- `dbt_test_results`, written by a run hook at the end of every dbt invocation: the latest
  outcome of every data test, for the data health page (decision 0052).
- `dim_date`: one row per calendar quarter from 2008Q2 to 2026Q2, with the study cycle each
  falls in and the policy rate, for coverage by year and cycle on the data health page.
- Each bank page carries its filing history, as specification 8 asks of the bank explorer
  and decision 0047 carried into Milestone 5: every 10-K and 10-Q from 2009 with its
  filing day against its deadline, a verdict, a link to the filing on EDGAR, and the
  signals of the filing behaviour study it carries. The table opens on the notable reports
  and can show all of them.
- The filing behaviour case study at `/filings`: how many reports met their deadline,
  each 10-Q's filing day against the deadline it was held to, the plan, the result with
  its member interval beside it, each signal alone, every missed deadline with what
  followed it, and what the measure cannot see. The navigation names the two case studies
  Persistence and Filings.
- The overview links the filing behaviour case study and lists a dependable warning from
  filings among what is not claimed, with the statistic beside it.
- The export carries `fct_filing`, `mart_filing_behaviour` and `mart_filing_signal`, twelve
  tables in all, and the site decodes them: each bank carries its filing history and its
  filing signals, and the site carries the filing behaviour result. Tests hold the decoded
  result to the figures methodology 6.2 reports.
- `mart_filing_signal`: every filing signal from 2009Q3 with the excess deposit growth of
  the quarter it falls in. 300 events; those with no outcome, such as SVB's notice, are
  kept and marked unscored.
- `fct_filing`: one row per periodic report a member filed or announced late and never
  filed, with its deadline, verdict, notice and amendments, and whether it covers the
  member's last filed period. The filing history decision 0047 moved to Milestone 5.
- `mart_filing_behaviour`: the filing behaviour result and each signal alone, one row per
  sample, computed through the library the analysis script uses, for the site to state.
- Methodology section 6.2: the deadline rules and EDGAR's misdated records, the four
  signals, the outcome, the result and its limits. The result is reported as shown, with
  the member interval that includes 0.5 beside it (decision 0050).
- `analysis/milestone5/filing_behaviour.py`: the filing behaviour result on the plan of
  specification 6.2, computed once. Across 2,739 member-quarters, 222 of them signalled at
  45 members, a signalled member-quarter fares worse than an unsignalled one with
  probability 0.533, one-sided p 0.026; the 95 percent interval over members is 0.478 to
  0.585. Each signal alone and the correlation of excess filing days with deposit growth
  are reported beside it, and every event is listed with its outcome.
- `marketscope.filing_behaviour`: the signals, outcome and statistics of specification
  6.2 — events dated by the filing that publishes them, excess deposit growth over the
  following year with a failure ranked worst, the probability that a signalled
  member-quarter fares worse, a permutation test within calendar quarters and a bootstrap
  over members.
- Specification 6.2: the filing behaviour analysis, pre-registered before any outcome was
  computed (decision 0049).
- `int_filing_timeliness`: every 10-K and 10-Q a member filed, with its filer category,
  statutory deadline, the 12b-25 notice that delayed it and the amendments that changed
  it, judged `on_time`, `within_extension`, `late` or `not_filed`. Of 5,760 reports, 3,025
  are judged: 3,004 on time, 16 within an extension, 4 late, and SVB's 2023Q1 10-Q, which
  it announced late and never filed. The rest say why they are not judged: 2,371 precede
  the rules, 361 have no float to set a category, two are misdated by EDGAR and one is a
  transition report.
- `marketscope.filing_deadlines`: the statutory deadline for a 10-K or 10-Q from the
  filer's category under Rule 12b-2, set from the public float its 10-Ks tag, moved off
  weekends and federal holidays, and extended by a timely Form 12b-25 notice (decision
  0048).
- `stg_sec__filings`: one row per 10-K or 10-Q, amendment of one, or Form 12b-25 notice
  that one will be late, filed by a member, with its role and the days from the period's
  end to filing. 6,161 filings from 1994. The first table of Milestone 5's filing-behaviour
  study, and the source of the bank explorer's filing history.
- `.github/workflows/site.yml`, which builds the site in strict mode on every change to
  `site/` or `data/site/` and deploys `main` to GitHub Pages.
- The site, in `site/`, on Evidence 40.1.8 pinned (decision 0045): an overview with the
  finding, the survivorship comparison and what is and is not claimed; a bank explorer with
  a page per member showing its cost of deposits against the policy rate and its Call
  Reports, beta by cycle, tier by quarter, deposits and entity events; the cross-bank
  comparison with the cycle-on-cycle scatter, distributions, quartile transitions and
  sample membership; and the persistence case study. Every figure is read from the export,
  including the Call Report agreement, which the pages compute from `fct_bank_quarter`
  and which matches methodology 7.4. A test holds the site's source queries to the
  exported tables. Each page leads with charts: a headline panel, the cycle-on-cycle
  scatter, an interval plot of every pre-registered sample, a rank slope chart, a dumbbell
  of both cycles' betas, the survivorship scatter, XBRL against Call Report cost of
  deposits, and per bank its peer position and tier history. Charts Evidence's components
  cannot draw use its ECharts escape hatch, on a palette checked for colour-blind
  separation. Banks are labelled by a display name derived from the SEC registrant name.
- `python -m marketscope.site_data`, which exports the nine tables the site reads to
  Parquet in `data/site/`, committed so the site can be built without the warehouse
  (decision 0044). It refuses an empty table or a repeated key, checks each file against
  its table's columns, types and row count, and replaces the published files only once all
  have passed. An unchanged warehouse reproduces the same bytes.
- `mart_persistence_result`, a dbt Python model with the Spearman correlation, permutation
  p-value and bootstrap interval of the headline, each robustness variant and R4 with
  First Republic and Signature, computed through `marketscope.persistence` (decision
  0043). It matches methodology 6.1 to the reported digit, and a test holds each sample's
  size to the comparison mart. Reading the recovered banks moves from the analysis script
  into the library; the script's outputs are unchanged. `mart_recovered_beta` carries
  First Republic's and Signature's cycle betas from their Call Reports for the comparison
  page. dbt build: 194 pass, 2 warn by design.
- Four tests on the site marts: every headline filer has tier 1 coverage of at least 80
  percent in each cycle, the remaining coverage test of specification 7.2; the comparison
  mart's betas equal the fact table's; headline ranks form a complete set and no other
  filer has one; and the overview counts every resolved bank-quarter once. dbt build: 181
  pass, 2 warn by design.
- `mart_bank_overview`, one row per member for the bank explorer: identity and exit,
  coverage by tier, each cycle's beta with its flags, and the median gap to the member's
  Call Reports over tier 1 quarters. Across the 35 members that have one, the median is
  1.4 basis points, and the four largest are the four disagreements of decision 0036.
- `mart_cross_bank_comparison`, a dbt Python model placing every member in the
  pre-registered samples through `marketscope.persistence` (decision 0042): headline and
  variant flags, ranks, quartiles and material deviators, matching methodology 6.1. The
  deviator threshold moves from the two analysis scripts into the library; their outputs
  are unchanged.
- `fct_bank_quarter` carries the Call Report cost of deposits of each filer's regulatory
  group, on 2,551 of its rows, and the group's averaging error on the 823 where its
  averages reconcile and the archives hold the quarter, so the bank explorer can show
  the validation of methodology 7.4 and 7.6 beside each filer's own series.
- Three tests on `fct_bank_quarter` from specification 7.2: no bank-quarter appears
  twice, every terminal filer has a resolved cost in the last quarter it filed, and every
  acquisition falls on a row and is flagged there with its materiality.
- `fct_bank_quarter`: one row per member and quarter end at which a cost or a deposit
  balance resolves, 3,158 across the 51 members, with the cost, tier and provenance, the
  deposit base, the policy rate, the study cycle and the entity event of the quarter.
  Every acquisition falls on a row; 38 are flagged material (decision 0033).
- The three betas with a closing-only endpoint, measured: Discover's 2015Q4 closing
  balance is 1.3 percent above its Call Report average and Flagstar's 2022Q1 1.9 percent,
  moving their betas by 0.007 and 0.006. Santander's group does not reconcile and stays
  unmeasured. The averaging error is reported at 3 and 5 percent reconciliation
  tolerances beside the 2 percent of decision 0039; the restated headline is +0.617,
  +0.617 and +0.622.
- The headline restated on reported averages, as a diagnostic beside the pre-registered
  result: 64 of its 88 beta endpoints can be restated, and the Spearman correlation moves
  from +0.590 to +0.617, p 0.0012, interval +0.224 to +0.839. American Express's
  calibration beta moves most, from 0.528 to 0.459. The headline is unchanged.
- Call Report cycle betas for the 29 reconciling groups with both endpoints measured,
  restated on reported averages. The median beta moves by 0.004 in the calibration cycle
  and 0.003 in the test cycle, and the restated betas order the groups as the endpoint
  betas do (Spearman +0.996 and +0.998). Seven move by 0.02 or more, American Express's
  calibration beta most, from 0.762 to 0.683.
- The error of endpoint averaging, measured against Call Report quarterly averages at the
  32 groups whose averages reconcile (`analysis/milestone3/averaging_error.py`). Across 870
  group-quarters without a material acquisition the endpoint cost of deposits differs from
  the cost on the reported average by 0.6 basis points at the median and 4.3 at the 90th
  percentile; 19 quarters differ by more than 10, and the largest, Comerica's 2023Q1, is a
  change in how it reported swept balances rather than averaging.
- `int_regulatory_average_balances`: the endpoint-averaging error of 1,179 group-quarters
  across the 43 regulatory groups, 880 of them at the 32 groups whose averages reconcile
  on a basis. Tests require one row per group-quarter and an error exactly where a basis
  is chosen.
- `marketscope.averaging`, which measures endpoint averaging against Call Report
  averages on the basis each group's RC-K reconciles to, interest-bearing or
  nontransaction, within 2 percent at the median (decision 0039). A group reconciling on
  neither is reported with both gaps and not measured.
- `stg_ffiec__deposit_balances`: RC-K quarterly average deposits beside the quarter-end
  balances on the same definitions, per filer and quarter, in dollars. A test requires
  each filer's quarter-end interest-bearing deposits to match BankFind's to the
  thousand, which all 2,714 institution-quarters the two sources share do, so the RSSD
  to certificate mapping is checked on every build.
- `raw.ffiec_call_items`, loaded by the pipeline from the bulk archives in
  `data/raw/ffiec/`: 961,360 deposit items for 6,412 Call Report filers across 30
  quarters. `--skip-ffiec` loads the other sources without it. An empty directory or a
  malformed archive is recorded as a failure and leaves the previous load in place.
- A reader for the FFIEC's bulk Call Report archives (decision 0038). It parses the
  quarterly average deposit items of Schedule RC-K and the quarter-end balances of RC-E
  and RC on the same definitions, maps each filer's RSSD to its FDIC certificate, and
  refuses an archive whose name, schedules or items are not laid out as expected.
- An audit of derived fourth quarters for restated years paired with unrestated nine months
  (decision 0037, methodology 8.4). 28 annual figures at 16 filers are flagged and 8
  bank-quarters move by a basis point or more when each is taken back to the value
  consistent with its nine months, Columbia Banking's 2021Q4 by 98. No headline beta is
  affected; the derivation is unchanged. Santander's 2015Q4 and 2016Q3 deposit steps are
  explained as its 2016 reorganisation, combined retrospectively into restated year-ends
  beside quarter-ends that were never restated.
- A test of the post-hoc hypothesis for State Street and Northern Trust's move between
  cycles, on Call Report betas by office (methodology 6.1). Foreign offices did reprice far
  less than domestic ones in the calibration cycle and caught up in the test cycle, but on
  domestic offices alone State Street moves further, quartile 1 to 4, so its deviation stays
  unexplained. Northern Trust's does not survive the split: it sits in quartile 3 in both
  cycles.
- A diagnosis of the four tier 1 filers that disagree with their Call Reports (decision
  0036, methodology 7.4). Capital One, American Express and Morgan Stanley are consolidation
  scope: against Capital One's lead bank alone the median gap falls from 21.1 to 3.3 basis
  points. Citigroup's deposit interest expense included FDIC and foreign deposit insurance
  assessments until 2021, and removing the disclosed amounts brings every quarter from 2015
  to 2021 within 10 basis points. Its calibration beta without them is 0.360 against 0.330,
  and the headline computed with it +0.599 against +0.590, reported as a diagnostic; the
  headline and both measures are unchanged.
- Interest-bearing deposits split by domestic and foreign office in
  `raw.fdic_financials`, matching the office split of the deposit expense already loaded,
  so a Call Report cost of deposits can be read for each office alone. The two parts sum
  to the interest-bearing total on every one of the 6,778 rows. An existing warehouse
  gains the columns when it is next opened for writing. `stg_fdic__financials` carries
  balance and expense by office, null where an institution has no foreign offices, and a
  test requires the offices to sum to the total.
- First Republic and Signature in the survivorship variant of the persistence result, with
  betas recovered from their Call Reports as decision 0034 provided. With SVB as well, the
  correlation across 25 filers is +0.640, p 0.0005, against +0.590 for survivors alone:
  leaving the failed banks out slightly understates the persistence. Signature was the
  fastest repricer of the test cycle and among the fastest of the calibration cycle.
- Error attribution (specification 6): every beta recomputed from Call Report figures over
  the same window. XBRL and regulatory betas order banks at Spearman 0.936 in the
  calibration cycle and 0.978 in the test cycle, and the pre-registered cross-cycle
  correlation on regulatory betas is +0.601 against +0.590, so the persistence is not an
  artefact of tagging. Reported as a check on the source, not a second headline.
- Regulatory validation of the XBRL cost of deposits (specification 5). At tier 1 it agrees
  with the Call Report figure to a median of 1.1 basis points and within 10 in 87 percent
  of 1,948 bank-quarters; 93 percent where the group is a single insured institution.
  Tier X quarters miss by a median of 36 basis points, which confirms the completeness check
  separates understated numerators from sound ones. Citigroup, Capital One, American
  Express and Morgan Stanley disagree by more than 10 basis points at the median.
- `int_regulatory_deposit_cost`, the cost of deposits per regulatory group and quarter from
  Call Reports, by the library arithmetic the XBRL metric uses so the two differ only where
  their figures do (decision 0035). 2,863 group-quarters across 43 groups, First Republic,
  Signature and USAA among them. `stg_fdic__financials` converts the FDIC's thousands to
  dollars and sums domestic and foreign deposit expense.
- Call Report deposit figures in `raw.fdic_financials`, loaded by the pipeline for the 43
  groups of the pinned regulatory table that are not foreign banking organisations: total,
  interest-bearing and non-interest-bearing deposits and quarterly deposit interest expense
  per insured institution from 2009. 6,778 institution-quarters across 186 institutions.
  `--skip-sec` and `--skip-fdic` join `--skip-fred`, so one source can be reloaded without
  refetching the others.
- FDIC BankFind client in `marketscope.ingestion.fdic`, paging collections through the
  shared rate limiter, cache and retries. The pinned table mapping FDIC groups to SEC
  registrants moves from the reference audit to `marketscope.regulatory` unchanged, with a
  filter selecting a group by regulatory high holder or, for a bank with no holding
  company, by certificate. The reference audit uses both and reproduces its output exactly.
- The four robustness variants pre-registered beside the headline. All agree with it:
  Spearman +0.590 with tiers 1 and 2 (24 filers), +0.534 with in-cycle acquirers included
  (30), +0.629 with between-cycle acquirers excluded (20), and +0.603 with SVB's shortened
  test cycle added (23), every p at or below 0.002. The survivorship comparison adds only
  SVB, because PacWest fails the acquisition rule and First Republic and Signature are not
  in EDGAR, and the methodology says so.
- The pre-registered headline result (specification 6.1). Across 22 filers, the Spearman
  correlation between calibration-cycle and test-cycle deposit betas is +0.590, one-sided
  permutation p 0.002, 95 percent bootstrap interval +0.154 to +0.836; persistence is
  supported by the rule fixed in advance. Half the filers keep their quartile, against a
  quarter by chance. State Street, Zions and Wells Fargo move two quartiles or more, and the
  hypotheses offered for them are labelled as formed after the result.
- Statistics for the pre-registered persistence analysis in `marketscope.ranking`:
  quartiles by rank, the quartile transition matrix, Pearson correlation, an OLS fit, a
  one-sided permutation test for a positive Spearman correlation and a percentile bootstrap
  interval, both seeded so results reproduce exactly. Spearman is now the Pearson
  correlation of average ranks, which changes no result. A bootstrap resample with no
  defined correlation is counted and left out rather than scored as zero.
- Pre-registered plan for the cross-cycle persistence analysis (specification 6.1, decision
  0034), fixed before the correlation was computed: a headline sample of 22 filers, a
  one-sided permutation test and bootstrap interval with a fixed seed, an interpretation
  rule, and four robustness variants.
- `dim_bank`, one row per universe member with its rank, pin, SIC as a descriptive
  attribute, the span of its periodic reports, its exit type, date and counterparty where it
  has one, and counts of its acquisitions. Carries the last filed period and exit reason
  specification 4 requires of every terminal filer, for all eleven.
- Materiality for entity events, measured as the step each acquisition produced in the
  member's total deposits, with a tenth or more counting as material (decision 0032). 38 of
  42 acquisitions qualify, and nothing falls between 9 and 11 percent.
  `fct_deposit_beta.material_event_in_cycle` flags ten calibration-cycle and nine test-cycle
  filers. `int_deposit_balances` holds the deposit base at every quarter end, including
  quarters where no cost resolves.
- Nine entity events the deposit steps exposed, each verified against its completion
  filing, among them PacWest's acquisition of Square 1 in its calibration start quarter and
  the 2026 exits of Comerica and Synovus. The seed holds 53 events.
- `entity_events`, a seed of the 44 acquisitions, mergers, exits and failures affecting a
  universe member from 2015, curated by hand because XBRL records none of them (decision
  0031). Each row cites the filing that reports the event, and an audit script checks every
  citation against the filer's EDGAR history; all 44 pass. dbt tests require an exit or
  failure event for every member that stopped filing periodic reports, which all nine do,
  and refuse an exit dated before a filer's last periodic report.
- Precedence sensitivity, resolving every bank-quarter on each period's first published
  value as well as its most recently filed one. 51 of 2,814 headline bank-quarters move by
  more than a basis point and the ordering of betas does not: Spearman 1.000 and 0.999 in
  the two cycles. The most recently filed value continues to win (decision 0030).
  `marketscope.facts.earliest_filed` keeps each period's original value for the
  comparison.
- Revision audit, classifying each change of published value by its mechanical
  signature: a coarser rounding of the same figure, a sign reversal, a factor of a
  thousand, an amendment, or a substantive change. Two thirds of the 48,206 revisions are
  substantive. On the concepts a headline cost is computed from, it finds Columbia
  Banking's history replaced by Umpqua's after their reverse merger, and a Raymond James
  2025 10-Q reporting 2024Q1's deposit expense against 2023Q1, which the precedence rule
  accepts.
- `int_fact_revisions`, every change of value for a us-gaap period across the filings
  that reported it, as specification 4 requires of the values restatement precedence
  discards (decision 0028). A comparative repeating the published value is not a change,
  so 48,206 revisions are recorded across 44,829 of 946,834 periods rather than every
  repeat. Ordered by the precedence the panel applies, and tested to end each revised
  period on exactly one current value. `marketscope.facts.revisions` replaces
  `superseded`, which nothing called and which counted every comparative as superseded.
- Derived fourth-quarter plausibility test from specification 7.2, at warn severity: a
  derived quarter is flagged if negative or more than one percentage point outside its
  neighbours' range (decision 0025). It flags 14 quarters, including newly found Q4
  spikes at Santander in 2011 to 2014 and CIT in 2014, and corrects the methodology's
  statement that none of the 2020 to 2022 negative costs fell in a fourth quarter.
- `q4_derived` on `int_deposit_cost`, true where the deposit expense numerator or any
  component of a reconstructed one was derived as fiscal year less nine months. Set on 760
  of 3,066 bank-quarters; every other value in the table is unchanged. `build_panel`
  returns the panel with the derived concepts per quarter, and `quarterly_panel` is now a
  view over it.
- `docs/methodology.md`, covering every step from ingestion to `fct_deposit_beta` and each
  data problem in specification section 4 with its current state. Entity events, the
  restatement table, the derived-Q4 test and the survivorship comparison are recorded as not
  yet built, and the open data quality findings are listed with figures.
- `fct_deposit_beta`, the cumulative deposit beta for every universe member in every study
  cycle, measured between the endpoint costs of deposits against the policy move over the
  same quarters. Each row carries both endpoint tiers, the less precise of the two as the
  beta's `metric_tier`, a `tier_changes_in_cycle` flag and quarter counts at tier 1 and at
  tiers 1 or 2, leaving headline eligibility to the analysis. A filer whose series ends
  inside a cycle is measured to its last resolved quarter and marked `partial_cycle`,
  which applies to SVB and PacWest in the test cycle. Members with no beta keep their
  row, and a test requires every member once per cycle. Reproduces all 32 test-cycle
  betas in the construct validity output. A warn-severity test flags the five betas
  outside 0 to 1: Santander in both cycles, and Raymond James, Flagstar at tier 3 and
  Bank of New York Mellon at -0.097 in the test cycle.
- `int_deposit_cost`, the cost of deposits per bank-quarter in the warehouse, as a dbt
  Python model calling `marketscope.deposit_cost` rather than a SQL reimplementation of the
  metric (decision 0024). Reproduces the tier coverage script's 3,066 bank-quarters exactly.
  Tested for one row per bank-quarter, the defined tier, provenance and averaging values,
  and the specification's 0 to 8 percent range at warn severity, which flags 55
  bank-quarters on its first run: the Santander, Raymond James and Bank of New York Mellon
  findings already carried, Flagstar's tier 3 costs from 2024, and small negative costs at
  three custody banks between 2020 and 2022.
- Cycle boundary sensitivity, shifting each derived boundary one quarter either way and
  comparing the resulting cross-bank ordering by rank correlation. Within-cycle ordering
  only; the cross-cycle persistence figure is deliberately not computed, so no window can
  be chosen by its effect on the headline. Every shift holds at 0.957 or above on plausible
  betas except ending the calibration cycle a quarter before the rate peak, at 0.884.
  Shifting the test cycle's end falls to 0.876 across all filers, driven by a negative
  derived fourth-quarter cost of deposits at Bank of New York Mellon, -0.57 percent.
- `marketscope.cycles` reads the calibration and test windows from `dim_rate_cycle` and the
  quarterly policy rate from the view they are derived from, and raises if either study
  cycle is missing, duplicated or joined by an unknown name, so analysis no longer needs a
  window pinned in its own source.
- `dim_rate_cycle` is tested to name the calibration and test cycles exactly once each.
  A plateau at the peak marks every quarter on it as a peak, and the model collapses them
  to one cycle only because no quarter lies strictly between adjacent peaks, so the
  outcome is pinned by a test rather than left to that property of the join.
- Monetary cycle windows derived from the federal funds series into `dim_rate_cycle` rather
  than hardcoded, as specification section 2 requires. Turning points come from a centred
  four-quarter window on the level series; the derivation reproduces both study windows and
  carries twelve earlier tightening cycles back to 1954 as context.
- Construct validity check relating funding mix to deposit beta across the universe,
  replacing the two-bank comparison in G4.
- Tier coverage measurement across the full universe, read from the warehouse rather than
  the SEC. Tier 1 covers 75.8 percent of 3,064 bank-quarters and 43 of 51 filers reach it;
  37 filers carry headline coverage in both cycles and can support the persistence test.
- Bank-quarter panel lifted out of the feasibility script into `marketscope.panel`, taking
  facts rather than an API payload so it works from the warehouse, and pinning the taxonomy
  so an extension concept sharing a standard name is not read as the standard one.
- DuckDB load covering the committed universe: 1,809,702 USD facts across every taxonomy,
  709,163 filings, 51 registrants and 30,854 FRED observations, with no filer failing.
  Rows stream in per filer through Arrow batches, and facts, filings and registrants share
  one transaction so a partial run cannot leave them describing different sets of filers.
- dbt project on DuckDB with four staging models — company facts, submissions, tickers and
  the FRED series — and 21 tests.
- Committed universe seed at `data/seeds/universe.csv`, which ingestion reads so a load
  covers a fixed set of filers. `--check` fails when a rebuild drifts from it and
  `--write-seed` adopts a new membership deliberately.
- Pinned universe members, seated alongside the ranked fifty rather than displacing the
  smallest. PacWest peaked at 41bn and ranks 58th, so the assets ranking alone would have
  dropped a terminal filer the project selected on purpose.
- Top-50 universe construction from EDGAR, with each member graded on how far it can be
  followed: XBRL present, 10-K covering fiscal 2015 or later, or neither.
- Reference audit sizing the institutions EDGAR cannot reach, against a ranking of the
  largest 50 US depository groups rolled up from FDIC insured-institution financials to
  regulatory high holder. 40 of 50 are reachable; 3 are absent for want of registered
  securities and 7 are US operations of foreign banking organisations. The mapping is
  pinned on FDIC identifiers and raises on an unrecognised group rather than assuming
  coverage, because name matching maps First Republic Bank onto Republic First Bancorp.
- SEC client support for the XBRL frames endpoint, SIC company enumeration through the
  Atom company browser, and a company-facts presence check that distinguishes a registrant
  with no XBRL from one absent from EDGAR entirely.
- Deposit cost and cumulative deposit beta, annualised by simple multiplication and scaled
  by average interest-bearing deposits, following the convention used in Federal Reserve
  work on FR Y-9C filings.
- Gate criterion G4 check comparing a direct bank against a branch-funded regional, and an
  industry aggregate benchmarked against the published Federal Reserve figure.
- Project specification covering scope, cycle definitions, metric comparability tiers,
  known data problems, validation approach, model layout and milestone gates.
- Decision record seeded with the eight decisions taken during scoping.
- SEC EDGAR client with mandatory contact-bearing User-Agent, rate limiting below the
  ten-requests-per-second ceiling, disk response caching, bounded retries on transient
  status codes, and pagination through supplementary submission pages for filers whose
  history exceeds the inline window.
- FRED client resolving the missing-value marker to null rather than leaving it as a
  string.
- Feasibility sample of twelve bank holding companies, spanning large diversified,
  super-regional, regional and direct funding profiles, including two terminal filers and
  four institutions with mid-window acquisitions.
- Candidate concept lists for deposit interest expense and deposit balances, to be
  profiled rather than assumed.
- Milestone 0 profiling script reporting concept availability, period coverage and
  fact periodicity per filer, with identity verification against the returned entity name.
- XBRL fact extraction flattening the company facts payload into typed rows, classifying
  each observation as instant, quarterly, semiannual, nine-month or annual.
- Restatement precedence keeping the most recently filed value for each period, with the
  superseded values retained separately as the input to the filing-behaviour question.
- Fourth-quarter derivation for filers that publish no fourth 10-Q, taking the residual of
  the fiscal year against the nine-month figure where available and against the summed
  first three quarters otherwise.
- Milestone 0 script answering whether average deposit balances are tagged in any
  taxonomy, how often the fourth quarter resolves, and what quarterly coverage each
  candidate concept achieves across the calibration and test windows.
- Continuous integration running lint, format, type and test checks.

### Changed

- Milestone 6 is closed (decision 0059): the refresh ran green on GitHub. The README and
  methodology say which load their figures come from, and the README no longer gives a
  load date a merged refresh would make wrong.
- The README's status lists every page the site now has and says the refresh has yet to
  run on GitHub and when the data were last loaded.
- Milestone 6 is recorded as built and held open for its first unattended refresh
  (decision 0056).
- Specification section 7's architecture diagram shows the pipeline as built: BankFind
  and the FFIEC extract as sources, the compared export, and the site and dbt
  documentation it feeds.
- The README's repository layout lists the analysis and data folders added since Milestone
  3, and its documentation list links the site's methodology, decision log and warehouse
  documentation.
- Each page of the site is its own script, loaded when first opened. ECharts, which is
  half the code, loads only with a page that draws a chart, so the methodology and the
  decision log open on about 180 kilobytes compressed rather than 475. `ChartCard` moves
  out of the shared UI module, which every page imports.
- Methodology section 12 describes the refresh and its change detection, which it listed as
  not yet built.
- Milestone 5 is closed (decision 0053). The README states the filing behaviour result
  beside the headline and records Milestone 6 as in progress.
- Milestone 4 is closed (decision 0047). The site deployed to GitHub Pages from `main` on
  4 November and the README links to it. The bank explorer's filing history moves to
  Milestone 5, which builds the filing records it reads.
- The site is rebuilt as a static React application in place of Evidence 40 (decision
  0046). It reads the nine exported Parquet files in the browser with hyparquet, decodes
  each against a typed column spec that refuses a missing column, an empty table, a stray
  null or a value of the wrong type, and computes every figure in TypeScript. The
  figures match those the Evidence pages computed in SQL from the same export, and tests
  hold them to it. The pages are the same four, now with a navigation bar, a hero and
  stat strip on the overview, a searchable and filterable bank explorer with a card per
  bank carrying its cost of deposits against the Fed, a table view with sortable columns,
  bank pages with a zoomable cost chart against the middle half of all banks, a bank
  selector and links to the previous and next bank, a comparison page that highlights one
  bank across its charts and rescopes the membership table to any registered sample, and a
  case study with a contents sidebar. A click on any mark that stands for a bank opens its
  page. Light and dark themes take their chart colours from a palette checked for
  colour-blind separation in both. `tests/test_site_data.py` holds the site's loader,
  rather than its SQL sources, to the exported tables. The site workflow type-checks,
  lints, checks formatting and runs the site's tests before it builds.
- The README and methodology record Milestone 4 as in progress, with the tables the
  site reads built and the site not. The specification marks the comparison mart as a
  Python model (decision 0042). The methodology dates the FFIEC archives by the FFIEC's
  publication rather than by a load.
- Milestone 3 is closed (decision 0041). The specification's milestone table records
  the result and the checks behind it, and section 4 records that USAA's Call Reports
  are loaded but enter no result. Methodology statements that still described the
  survivorship comparison and the partial-cycle exclusion as unbuilt, and the
  deviators' hypotheses as all untested, are corrected.
- Methodology section 7.6 records the averaging error, its method and its limits, and
  sections 4.5, 9 and 10 no longer call it unmeasured. Endpoint averaging stays in the
  metric (decision 0040). Section 10 carries a new finding: Zions's regulatory group is
  keyed on the certificate its affiliate banks merged into on 31 December 2015, so its
  Call Report figures to 2015Q4 cover Zions First National Bank alone. The README states the measured
  error rather than its absence.
- Methodology statements the validation work had overtaken are corrected: 6.1 no longer says
  the tag mapping's error is unmeasured, 8.4 gives the derived-quarter test's current count
  of 7 rather than 11, and section 9 describes the group aggregation as done. The README
  records the cause of each of the four Call Report disagreements.
- Santander Holdings USA's 2015Q4 and 2016Q3 deposit steps move from the unexplained list
  in methodology 8.3 to an explained one: the retrospective combination of its July 2016
  reorganisation, which restated year-ends but not the quarter-ends beside them. Recorded
  there rather than as an entity event, since the entity did not change and both its
  calibration endpoints are on the combined basis (0037).
- Citigroup's derived 2020Q4 cost of deposits of −0.02 percent, carried in methodology
  section 10 as probably genuine, is reassessed as a derivation failure. Its annual figure
  was restated to exclude deposit insurance assessments and its first three quarters were
  not, so the derived quarter subtracts $870m of assessments it never contained; restored,
  it is 0.32 percent against 0.28 in the Call Reports. 2019Q4 has the same fault at 26 basis
  points and was never flagged. Neither is a beta endpoint. Recorded in methodology 8.4 as
  a failure mode the plausibility band cannot see in general.
- CI runs `actions/checkout` and `actions/setup-python` at v7, which target Node 24 in
  place of the deprecated Node 20, on a pinned `ubuntu-24.04` image rather than
  `ubuntu-latest`.
- The pre-registered sample rules, constants and assessment move from the persistence script
  to `marketscope.persistence`, so the headline, its variants and the regulatory check share
  one definition of the sample, and the rules have unit tests. The persistence output is
  unchanged.
- Milestone 2 closed (decision 0033). Flagging individual bank-quarters for entity events
  moves to Milestone 4 with `fct_bank_quarter`; betas are already flagged.
- Milestone 2 analysis outputs rerun on the reconciled deposit base. Construct validity now
  covers 32 filers with no beta excluded as implausible, at -0.356, against -0.358 on the
  30 plausible betas and -0.409 on all 32 when the test was adopted. Every one-quarter
  boundary shift in the cycle sensitivity holds at 0.887 or above on plausible betas.
- Milestone 2 analysis outputs rerun on reported fourth quarters. In the cycle sensitivity,
  moving the test cycle's end a quarter either way now holds at 0.987 and 0.983 across all
  filers, where BNY Mellon's derived 2023Q4 had pulled both to about 0.88; the derived
  test-cycle median beta is 0.583. Construct validity is unchanged at -0.358, because BNY
  Mellon tags no non-interest-bearing deposit split and was never in its sample.
- Construct validity reads the test cycle, and the policy rate at each of its ends, from
  `dim_rate_cycle` rather than pinning the window and averaging the raw FRED table itself.
  No analysis script from Milestone 2 onward now pins a cycle window. The result is
  unchanged at -0.358; betas differ only in the sixteenth significant figure, from the
  order in which averaging and the percentage conversion are applied.
- Tier coverage measures each filer against the windows in `dim_rate_cycle` rather than its
  own pinned copy. The calibration cycle is now fourteen quarters rather than fifteen; 44
  filers still clear the 80 percent floor in it and 37 in both cycles, so the persistence
  sample is unchanged.
- Cycle windows are the ones `dim_rate_cycle` derives, adopted as they fall: calibration
  2015Q4 to 2019Q1 and test 2022Q1 to 2023Q4. The calibration cycle ends a quarter earlier
  than the 2019Q2 originally pinned, because the quarterly average rate peaks in 2019Q1, so
  the derivation reproduces the test window but not the calibration window as an earlier
  entry stated. Milestone 0 scripts keep the windows the gate was measured on.
- Spearman rank correlation lifted out of the construct validity script into
  `marketscope.ranking`. Tied values now share the mean of their positions rather than
  being ranked in input order, and an undefined correlation raises instead of returning
  zero, which would have read as a finding of no relationship. The construct validity
  result is unchanged at -0.358, since no betas or shares tie.
- Deposit expense and non-deposit funding concept lists completed against the full universe
  and resolved by mutually exclusive category, preferring a filer's own category total over
  its parts so a filer tagging both is not double counted. Federal Home Loan Bank advances,
  repurchase agreements and six other funding lines were never subtracted, which inflated
  implied deposit expense and made complete reconstructions look short. Tier X falls from
  184 bank-quarters to 71; Valley National is fully recovered and First Horizon goes from 40
  excluded quarters to 3.
- Gate criterion G4 is recorded as failed at +0.085 and replaced by a cross-sectional
  construct-validity test across the universe. Non-interest-bearing deposit share correlates
  with cumulative beta at Spearman -0.358 over 30 filers, negative as predicted.
- Deposit balance denominators are genuinely two-point averages. `previous_quarter_end`
  stepped back from the first of the month rather than the first of the quarter and
  returned its own argument, so every denominator had been a closing balance while the row
  recorded `avg_method` as endpoint. G4 falls from +0.108 to +0.085 and no longer passes;
  the industry benchmark is unchanged because it never used averaging.
- Universe membership is decided by what a filer reports — total assets, deposits reaching
  5 percent of assets, interest paid on deposits, and a 10-K rather than a 20-F or 40-F —
  rather than by SIC code. Screening on the specification's SIC codes lost 8 of the largest
  50 deposit-taking filers, including Goldman Sachs, Morgan Stanley and Charles Schwab. SIC
  is retained as a descriptive attribute. SIC 6020 holds no EDGAR entities at all.
- Filers are ranked on the highest total assets reported across 2015Q4-2023Q4 rather than
  on a current snapshot, so an institution that stopped filing inside the window is ranked
  on what it was rather than dropped.
- Cost of deposits is denominated on interest-bearing deposits rather than total deposits,
  resolved by reported concept, summed domestic and foreign components, or total less a
  complete non-interest-bearing figure. Tier 1 coverage rises from 8 filers to 11.
- Numerators reconstructed from component concepts are checked against deposit expense
  implied by total interest expense less non-deposit funding, and excluded below 80 percent
  coverage rather than used understated.
- Filer identity is verified against the submissions endpoint rather than the `entityName`
  field on company facts, which reports the entity that published a fact rather than the
  registrant and is unusable as a filer key.
- Deposit balance denominators are two-point averages of period-end balances throughout.
  No filer in the sample tags an average deposit balance in any taxonomy, so reported
  averages are unavailable and the tier hierarchy now distinguishes only the deposit base.
- Regulatory filings are a coverage source as well as a validation source, since banks
  operating without a holding company file with their banking regulator and are absent
  from EDGAR entirely.

### Removed

- `int_bank_universe` from the specification's model layout. It was never built: the
  universe arrives as a committed seed and `dim_bank` is the member dimension (decision
  0051).
- First Republic Bank, which has no company facts in EDGAR. Recorded with Signature Bank
  and Silvergate in `EXCLUDED_FROM_EDGAR` with the reason for each. PacWest Bancorp
  replaces it as the second terminal filer, covering both cycles.

### Fixed

- Merging the first refresh would have failed the site's deploy: seven tests pinned the
  committed export's figures, and the new load added quarters and restated older ones. The
  documented figures are now tested against a copy of the export they were read from, and
  the committed export against the rules any load must meet (decision 0058).
- The filing behaviour result moved with each load: the first scheduled refresh added a
  quarter to its sample and its p-value went from 0.026 to 0.028. The sample now closes at
  2026Q2, the data the plan was fixed on, and a load ending earlier is refused (decision
  0057).
- CI failed its type check on `analysis/feasibility/deposit_beta.py`. It installs the
  latest dependencies, and pandas-stubs 3.1.2 types `Series.get` as possibly `None`, which
  the G4 margin passed to `float`. The missing case is checked explicitly. The other checks
  and every test pass on CI's versions: pandas 3.1.2, DuckDB 2.0.1, mypy 2.4.1.
- The data health page called the FFIEC source the bulk archives, which an unattended
  refresh never reads: it loads the committed extract (decision 0054). The source is named
  for what it holds, and the page says its row count depends on which was loaded.
- Methodology section 1.1 said a reproduction needs the FFIEC archives; since decision 0054
  it needs them only to change the quarters covered. Section 9, titled "Validation not yet
  done", described the validation as built and is retitled for what it leaves open.
- The overview's headline correlation could read −0.00 for the first frame of its
  count-up. A frame's timestamp can precede the moment the count starts, and the easing
  ran a negative elapsed time below zero. Elapsed time is held at zero until it starts.
- A link to a section of the methodology or an entry of the decision log from another
  page arrived at the top. Smooth scrolling, set for the whole site, turned the router's
  jump to the section into an animation across fifteen thousand pixels that the page's own
  scroll then fought. The site no longer scrolls smoothly, and the router's jump is enough.
- `int_regulatory_deposit_cost` and `int_regulatory_average_balances` typed the CIK as
  DOUBLE, because First Republic, Signature and USAA have none and pandas holds a column
  with gaps as floats. Both now carry it as a nullable integer, and `fct_bank_quarter`
  joins on integers rather than by an implicit cast. No figure changes.
- Specification 7.1 said macros covered tag-fallback resolution and cycle windows. Neither
  has been a macro since decision 0024 moved the panel into a Python model; the statement
  now says where each lives.
- On a phone, a test name in the data health page's warnings ran past the screen, having
  nowhere to break, and figures set in a row of four stacked one to a line. Lists may break
  a long word, and the figures sit two to a row.
- On a phone, the bank page's cost chart drew every year label on top of the next, its
  legend over the top of the axis and its two cycle names into each other. A chart
  narrower than 480 pixels now takes its own layout, which ECharts applies and removes as
  the chart is resized: a deeper top margin under the wrapped legend, short cycle names
  such as 2015–19, and year labels thinned to those that fit.
- On a phone, the comparison page's slope chart cut the longest bank names off at the
  frame and the sample figures ran six pixels past the screen. Names are truncated to fit
  on a narrow chart, with the full name in the tooltip, and the figures wrap.
- Three Milestone 3 scripts read their rows without an order, so a rerun on an unchanged
  warehouse could reorder `error_attribution.csv` and the endpoint list of the restatement
  audit. Each now orders by filer and period, and two consecutive runs of every Milestone 3
  script produce identical files. No figure changes.
- The terminal-filer test now requires an exit event once a member's last periodic report
  is six months older than the newest, rather than a year. Comerica and Synovus last filed a
  10-Q for 2025Q3 and merged out in early 2026, and the one-year rule had not yet noticed.
- The record that Milestone 0 searched each filer's own extension namespace for average
  deposit balances is withdrawn (decision 0029). The company facts endpoint publishes no
  extension namespace: the warehouse holds six standard taxonomies and nothing else, and
  the search read the same payloads. The averaging finding is narrowed to the taxonomies
  the endpoint publishes, and comments and documents claiming extension concepts are
  loaded are corrected. No figure changes.
- An interest-bearing deposit base that does not reconcile to total deposits less
  non-interest-bearing deposits is passed over for the next route (decision 0027).
  Santander, Raymond James and Flagstar tag a single deposit line under the aggregate
  concept, and US Bancorp's excluded large time deposits until 2015Q3, which inflated their
  costs of deposits by the inverse of the line's share. Every beta outside 0 to 1 is
  resolved: Santander's fall from 1.453 and 2.941 to 0.240 and 0.548, Raymond James's from
  1.695 to 0.601 and Flagstar's from 1.295 to 0.647. 104 costs change and no tier does. The
  cost, derived-quarter and beta plausibility tests fall to 24, 7 and 0 rows, and
  Santander's 2011 to 2014 fourth-quarter spikes turn out to be the same fault rather than a
  derivation failure.
- A fourth quarter that a later filing reports directly is used rather than overwritten by
  one derived from the fiscal year (decision 0026). BNY Mellon's 10-K tags only domestic
  deposit expense under the concept its 10-Qs use for the total, so its derived fourth
  quarters were wrong in all eleven years a reported one exists to check against, and its
  2023Q4 cost of deposits read −0.57 percent where 3.81 percent is reported. Its test-cycle
  beta moves from −0.097 to 0.744. Seventeen bank-quarters stop being marked derived and
  only BNY Mellon's costs change. The cost, derived-quarter and beta plausibility tests
  fall from 55, 14 and 5 rows to 54, 11 and 4.
- `fct_deposit_beta.metric_tier` is null where either endpoint is unresolved, as its
  column description states. DuckDB's `greatest` skips nulls, so Popular's calibration row,
  which has no start endpoint and no beta, carried tier 1. A test now requires the tier
  and both endpoint tiers to be present or absent together.

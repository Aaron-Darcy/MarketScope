# Decision record

Numbered, dated, append-only. A decision is superseded by a later entry, never edited in
place. Each entry records what was decided, the alternatives considered, and what the
decision costs.

---

## 0001 — Narrow scope to US bank holding companies

**Date** 2026-09-02
**Status** Accepted

**Context.** The original concept covered all US-listed companies across every sector. XBRL
tagging conventions differ substantially by industry, so broad coverage means handling many
tagging dialects at once, with shallow understanding of each.

**Decision.** Restrict the initial release to the largest 50 US bank holding companies.

**Alternatives.** Full-market coverage with a shallower metric set; a sector rotation
approach covering three or four industries.

**Consequences.** One tagging dialect and largely calendar-aligned fiscal years, which
makes the harmonisation work tractable within the delivery window. Domain knowledge
concentrates in one industry rather than spreading thin. Broad coverage becomes a later
expansion on a working pipeline, which is a cheaper order of operations than the reverse.

---

## 0002 — Frame the question around cross-cycle persistence, not prediction

**Date** 2026-09-02
**Status** Accepted

**Context.** An earlier framing described predicting funding-cost stress. Deposit betas are
associated with institutions that later failed, which makes an unguarded framing read as a
bank-failure predictor.

**Decision.** The published question concerns whether repricing behaviour in one cycle
helps explain cross-bank funding-cost pressure in the next. No distress or failure
prediction is claimed anywhere in the project.

**Consequences.** Statistically defensible and honest about what the design supports. Less
dramatic than the alternative, which is the point — an overstated claim is a liability
under questioning.

---

## 0003 — Report rank persistence ahead of regression fit

**Date** 2026-09-02
**Status** Accepted

**Context.** The calibration cycle moved roughly 225bp over 36 months; the test cycle moved
roughly 525bp over 16 months. Deposit betas run higher in faster, larger cycles, so
absolute levels are not expected to transfer.

**Decision.** Spearman rank correlation between cycle betas is the headline result.
Quartile transitions follow. Pearson correlation and OLS are reported as secondary.

**Consequences.** The reported statistic matches what the data structure actually supports,
and avoids the failure mode of tuning for R² on a relationship that was never expected to
hold in levels. Rank persistence is also easier to explain to a non-technical reader.

---

## 0004 — Assign comparability tiers rather than force a single formula

**Date** 2026-09-02
**Status** Accepted

**Context.** Deposit interest expense and deposit balances are tagged inconsistently across
filers. Interest expense on interest-bearing deposits over total deposits is not the same
measure as the same numerator over average interest-bearing deposits, but both are
computable from what filers publish.

**Decision.** Compute cost of deposits at the most precise tier each filer-quarter
supports and record the tier on the row. Headline results run on tier 1 alone, then repeat
including tier 2 as a robustness check.

**Alternatives.** Force all filers to the lowest common denominator, which discards
precision; or exclude any filer not supporting tier 1, which biases the sample toward
larger filers with richer disclosure.

**Consequences.** Sample size becomes a reported quantity rather than an implicit one.
Coverage by tier is published. More work in the transformation layer, and results must
always be read alongside their tier.

---

## 0005 — Retain terminal filers

**Date** 2026-09-02
**Status** Accepted

**Context.** Institutions that failed in 2023 stop appearing in the SEC ticker file and in
any universe built from currently listed companies. They are also the institutions where
deposit repricing pressure was most acute.

**Decision.** Terminal filers are pinned by CIK, retained with an explicit
`last_filed_period` and exit reason, and included in the analytical panel. Every headline
result is reported for the full sample and for surviving banks only.

**Consequences.** Avoids a survivorship bias that would understate the measured effect.
Requires explicit handling of partial-cycle coverage, since terminal filers do not have
filings through the test-cycle peak. The difference between the two samples becomes a
reportable result in itself.

---

## 0006 — Serve from DuckDB; defer Snowflake

**Date** 2026-09-02
**Status** Accepted

**Context.** Snowflake is the warehouse named in the roles this project targets, but a
permanently available public site backed by Snowflake incurs a recurring cost with no end
date and adds an external dependency that can fail unattended.

**Decision.** Build and serve on DuckDB. Add Snowflake as a later parallel target, with
marts materialised down for serving.

**Alternatives.** Postgres, which is more conventional for serving but requires a hosted
instance; Snowflake throughout, which is the simplest architecture and the most expensive.

**Consequences.** Zero running cost and nothing to monitor. dbt models are written to run
on both engines, which constrains use of engine-specific SQL. The Snowflake claim is
deferred until the work actually exists rather than asserted early.

---

## 0007 — Validate derived metrics against regulatory filings

**Date** 2026-09-02
**Status** Accepted

**Context.** The accuracy of any XBRL-derived metric depends on the tag mapping behind it,
and that mapping is normally unverifiable by a reader. FFIEC and FDIC data carry the same
concepts in standardised form, including for institutions that later failed.

**Decision.** Use regulatory data as ground truth for a sample of bank-quarters and publish
the agreement as a measured error rate. Keep XBRL as the primary source.

**Alternatives.** Use regulatory data as the primary source, which removes the
harmonisation problem but also removes the substantive engineering work; or publish
derived metrics without independent validation.

**Consequences.** Converts an assertion about tag mapping into a stated error rate. Adds
an entity-mapping problem, since FDIC data is at insured-institution level and SEC filings
are at holding-company level. Validation is restricted to single-bank holding companies or
aggregated with the residual mismatch stated.

---

## 0008 — Gate infrastructure behind a feasibility study

**Date** 2026-09-02
**Status** Accepted

**Context.** The entire design assumes a comparable cost-of-deposits series can be
constructed from XBRL. Whether average balances are tagged at all is unknown and is the
single largest risk to the project.

**Decision.** Milestone 0 profiles concept availability across a twelve-bank sample against
five explicit gate criteria. No warehouse, dbt project or site is built until the gate
passes.

**Consequences.** Two weeks before infrastructure work begins. If the assumption is wrong,
it costs two weeks rather than six. The sample is deliberately constructed to include a
direct bank and a branch-funded regional, so that the absence of the expected repricing
contrast fails the gate rather than passing unnoticed.

---

## 0009 — Verify filer identity against submissions, not company facts

**Date** 2026-09-04
**Status** Accepted

**Context.** Identity verification initially compared the expected name against the
`entityName` field on the company facts payload. Two of twelve sample filers failed that
check while having entirely correct CIKs. CIK 70858 is Bank of America Corporation, but its
company facts payload reports `BofA Finance LLC`, a financing subsidiary filing under the
same CIK. CIK 72971 returns `WELLS        FARGO & COMPANY/MN`, padded with repeated
whitespace.

**Decision.** Resolve the registrant name from the submissions endpoint, which returns the
authoritative name, and normalise whitespace and casing before comparing.

**Consequences.** One additional request per filer, which the cache absorbs. The wider
lesson is recorded because it applies beyond identity: `entityName` on company facts
describes whichever entity published a given fact, not the registrant, so it must not be
used as a filer key anywhere in the pipeline.

---

## 0010 — Drop First Republic Bank; substitute PacWest Bancorp

**Date** 2026-09-04
**Status** Accepted

**Context.** First Republic Bank has no company facts in EDGAR. CIK 1132979 exists under
that name but carries only 40-6B/A and SC 13G filings, and a company search returns no
First Republic entity with 10-K filings other than an unrelated predecessor that stopped
filing in 2008 and Republic First Bancorp, a different institution. The cause is
structural: First Republic was a state-chartered bank with no holding company, and such
banks file periodic reports with their primary federal banking regulator rather than the
SEC. Signature Bank is absent for the same reason.

**Decision.** Remove First Republic from the EDGAR-sourced sample and record it, with
Signature and Silvergate, in `EXCLUDED_FROM_EDGAR` with the reason. Substitute PacWest
Bancorp as the second terminal filer.

**Alternatives.** Silvergate Capital Corporation is present in EDGAR with XBRL, but its
first 10-K covers fiscal 2019, so it has no calibration-window history and cannot
contribute to the persistence test. PacWest files from fiscal 2013 through 2023Q3, spans
both cycles, and exited by merger after sustained deposit outflow, which exercises the
terminal-filer and entity-event paths together.

**Consequences.** The sample stays at twelve and the gate arithmetic is unchanged.
Regulatory data moves from a validation source to a coverage source, because the two most
consequential institutions of 2023 are otherwise unreachable. Universe construction at
Milestone 1 must verify EDGAR presence per filer rather than assuming it from listing
status and SIC code.

---

## 0011 — Adopt endpoint averaging for all deposit balances

**Date** 2026-09-04
**Status** Accepted

**Context.** The tier definitions assumed average interest-bearing deposits would be
available for at least some filers. Milestone 0 scanned every taxonomy present for all
twelve filers, including each filer's own extension namespace, for any concept combining an
average marker with a deposit marker. None was found. Average balance sheets appear in the
rate and volume tables of the MD&A and are not tagged.

**Decision.** Compute every denominator as a two-point average of period-end balances.
Retain the `avg_method` field, always `endpoint` for now, so a filer that begins tagging
averages later is distinguishable without a schema change.

**Consequences.** The tier hierarchy survives but now distinguishes only the deposit base
used, not the averaging method: tier 1 uses interest-bearing deposits, available for 8 of
12 filers; tier 2 uses total deposits, available for all 12. Endpoint averaging introduces
error where deposit balances moved sharply within a quarter, which is precisely the
condition under study in 2022 and 2023. The size of that error is measurable against
regulatory data, which reports true averages, and quantifying it is now a required part of
the validation work rather than an optional extra.

---

## 0012 — Denominate cost of deposits on interest-bearing deposits

**Date** 2026-09-08
**Status** Accepted. Refines 0004 and 0011.

**Context.** Tier 2, dividing by total deposits, was available for every filer and tier 1 for
only eight of twelve, which made tier 2 the tempting default. Non-interest-bearing deposits
have a deposit beta of zero by construction, so a total-deposit denominator scales a bank's
measured beta by its interest-bearing share. That share is a function of business model —
near total for a direct bank, far lower for a commercial bank funded by business operating
accounts — and it moved sharply during 2022 and 2023 as balances migrated into
interest-bearing accounts. Applied to gate criterion G4, which compares a direct bank against
a branch-funded regional, tier 2 would have widened the gap for reasons unrelated to
repricing and produced a pass the evidence did not support.

**Decision.** Denominate on interest-bearing deposits wherever resolvable, by three routes
recorded on the row: the reported concept; domestic plus foreign components summed; or total
deposits less a complete non-interest-bearing figure. Total deposits is used only where no
interest-bearing base exists at all.

**Alternatives.** Tier 2 throughout, rejected above. Restricting to filers reporting the
concept directly, which would have dropped JPMorgan, Citigroup and Zions and biased the
sample toward filers with richer disclosure.

**Consequences.** Tier 1 rises from 8 filers to 11, covering 708 bank-quarters. Federal
Reserve work on FR Y-9C filings uses the same denominator, which makes the published industry
figure a usable benchmark. The residual route requires a complete non-interest-bearing
figure and refuses a partial one rather than approximating.

---

## 0013 — Check reconstructed numerators for completeness before use

**Date** 2026-09-08
**Status** Accepted

**Context.** Summing whatever component concepts a filer happens to tag produced a badly
understated numerator for M&T Bank. At 2023Q3 its total interest expense was $866m, of which
$101m was long-term debt and $69m short-term borrowings, implying roughly $696m on deposits.
Only `InterestExpenseTimeDeposits` was tagged that quarter, at $202m. The reconstruction
captured 29 percent of the true numerator and produced a test-cycle beta of 0.095, four times
below the next lowest bank. A silently understated numerator is indistinguishable from a
genuinely low-beta bank, which is the most dangerous failure mode available to this metric.

**Decision.** Where the numerator is reconstructed from components, test the sum against
deposit expense implied by total interest expense less identifiable non-deposit funding. Below
80 percent coverage the bank-quarter is marked tier X and excluded from results, with the
coverage ratio retained on the row.

**Alternatives.** Extending the component list, which does not help because the concepts exist
in M&T's taxonomy but are untagged in the affected quarters. Excluding M&T outright, which
would discard the quarters where reconstruction is sound.

**Consequences.** 31 M&T bank-quarters excluded, coverage as low as 2 percent. M&T has no
test-cycle beta and drops from the cross-bank ranking. Tier X moves from a defined but unused
category to one the pipeline actually assigns. The check depends on the non-deposit funding
list being reasonably complete; where total interest expense is absent no check is possible and
the reconstruction is accepted with `component_coverage` null, which is visible rather than
assumed correct.

---

## 0014 — Validate the metric against the published industry beta

**Date** 2026-09-08
**Status** Accepted

**Context.** G4 compares two banks. A pass on a single pair is weak evidence that the metric
measures deposit behaviour rather than reporting artefacts, and the observed margin was thin.
Federal Reserve work on FR Y-9C filings reports the industry cumulative interest-bearing
deposit beta at roughly 0.4 in both the 2015-2019 and 2022-2023 cycles.

**Decision.** Compute an industry aggregate by summing expense and balances across the sample
before dividing, matching how the published figure is constructed, and require it to land
within 0.15 of 0.4 in both cycles.

**Consequences.** Passed at 0.354 for calibration and 0.480 for the test cycle. This is a
stronger check than G4 because units, averaging method, annualisation and tag mapping all have
to be right simultaneously to reproduce an external number. It also provides the first
independent evidence for the specification's assumption that betas run higher in faster
cycles. The check does not validate cross-bank dispersion, which remains the job of the
regulatory comparison in section 5 of the specification.

---

## 0015 — Decide universe membership by reported deposit behaviour, not SIC code

**Date** 2026-09-09
**Status** Accepted. Refines 0001.

**Context.** Section 1 identified the universe by SIC codes 6020, 6021, 6022, 6035 and
6036. Measured against EDGAR that screen loses eight of the fifty largest deposit-taking
filers. Goldman Sachs, Morgan Stanley, Charles Schwab and Raymond James carry SIC 6211,
security brokers and dealers. American Express and Synchrony carry 6199, Discover carries
6141 and Ameriprise carries 6282. Every one of them files a 10-K with full XBRL, is a
regulated depository holding company, and appears in the FDIC ranking of the largest fifty
US depository groups. Schwab is also the clearest cash-sorting case of 2023, which is the
behaviour the study exists to measure. SIC is a self-reported administrative attribute on
the EDGAR entity record, not a regulatory classification, and nothing keeps it current.
SIC 6020 turns out to be a group heading: EDGAR returns no entities for it at all.

**Decision.** Membership is decided by what a filer reports, under four rules answerable
from EDGAR alone. It reports total assets, so it can be ranked. Deposits reach five percent
of assets in some period of the study window. It reports interest paid on deposits under
any concept in the candidate list. It files a 10-K rather than a 20-F or 40-F. SIC is
retained on the row as a descriptive attribute and as the basis for reporting how far the
old screen would have diverged.

**Alternatives.** Keep the SIC screen and add the eight by explicit inclusion, which works
but leaves a hand-maintained list that has to be re-audited whenever the universe is
rebuilt, and which needs an external source to discover the omissions in the first place.
Make the FDIC rollup the membership authority, which is regulatory truth but makes
Milestone 1 depend on a source the specification places at Milestone 3, and requires a
name-to-CIK mapping layer that has no reliable key.

**Consequences.** The universe is reproducible from EDGAR alone and self-maintaining: an
institution that begins taking deposits enters without anyone editing a list. Two screens
are needed rather than one, because deposit funding alone does not identify a
deposit-taking institution — an insurer tags annuity and other deposit-type contracts under
the same `Deposits` concept a bank uses for its funding base, which is how Fidelity
National Financial reached the ranking before the interest test was added. The interest
test sweeps the whole concept list rather than the aggregate alone, because M&T Bank,
Flagstar and Valley National tag only leaf categories, the pattern recorded in 0013.

The deposit-funding threshold carries no weight. Above twenty billion dollars of assets the
largest non-depository ratio is 0.024, Nelnet, and the smallest depository ratio is 0.210,
Ameriprise. Any cut inside that gap selects the same filers.

Foreign private issuers are excluded by scope rather than by coverage. National Bank of
Greece passes both deposit tests and would otherwise rank inside the fifty; it files 20-F
and is not a US bank holding company. The two are counted separately so that a genuine
coverage failure is never recorded as a scope judgement.

The universe now includes institutions whose deposit franchise is a minor part of the
balance sheet — Goldman at a 0.26 deposit share, Morgan Stanley at 0.30, Ameriprise at
0.22. Their betas are computed on the deposit base like everyone else's, but their funding
mix differs enough from a branch-funded regional that the descriptive work in section 6 of
the specification has to show funding mix alongside beta rather than ranking on beta alone.

---

## 0016 — Size the EDGAR coverage gap against a regulatory ranking, and leave FDIC ingestion at Milestone 3

**Date** 2026-09-09
**Status** Accepted. Extends 0010.

**Context.** 0010 established that a bank operating without a holding company files with
its primary federal banking regulator rather than the SEC, and that First Republic and
Signature are both absent from EDGAR for that reason. Nobody had sized how far that extends
across the largest fifty. If it were a large share, the FFIEC and FDIC work the
specification places at Milestone 3 would have to move into Milestone 1, because everything
built on an EDGAR-only universe would inherit the gap.

A universe built from EDGAR cannot answer this. A bank that files nothing with the SEC
reports no assets in XBRL, so it cannot be ranked, and every filer in a top fifty derived
from EDGAR has XBRL by construction. The measurement needs a ranking from outside EDGAR.

**Decision.** Rank US depository groups by rolling FDIC insured-institution financials at
2022-12-31 up to each institution's regulatory high holder, which puts a bank with no
holding company into the ranking as its own group, and map the largest fifty to SEC
registrants through a pinned, hand-verified table keyed on FDIC identifiers. The reference
date is the opening of the test cycle, when every institution of interest was still
reporting.

**Alternatives.** FFIEC NPW, which publishes holding-company data directly and would avoid
the insured-institution rollup, is CAPTCHA-gated and cannot be fetched programmatically.
Matching names rather than pinning identifiers, which is what the first attempt did: it
mapped First Republic Bank onto Republic First Bancorp, a different institution, and
Signature Bank onto National Bank Holdings. That is the exact confusion 0010 records, and
it would have reported a coverage gap of zero.

**Consequences.** Forty of the largest fifty groups are reachable in EDGAR: thirty-eight
through a top-tier registrant and two, HSBC and Santander, through a US intermediate
holding company that files a 10-K against registered debt. Ten are not.

The pattern 0010 describes accounts for two of them, First Republic at 213bn and Signature
at 110bn. A third, USAA at 113bn, is absent for a related but distinct reason: it is a
member-owned reciprocal inter-insurance exchange with no registered securities. The
remaining seven are US operations of foreign banking organisations — Toronto-Dominion at
423bn, Bank of Montreal, UBS, Royal Bank of Canada, BNP Paribas, Bank of China and Standard
Chartered — which file FR Y-9C and have no SEC-registered US entity.

The mechanism is registered securities, not corporate structure. Zions Bancorporation
dissolved its holding company in 2018 and files as the bank itself, and is fully covered.
A bank with no holding company is invisible to EDGAR only when it also has no registered
securities.

Two institutions of fifty is a footnote, so FFIEC and FDIC ingestion stays at Milestone 3
and Milestone 1 proceeds on EDGAR alone. All three institutions absent for want of
registered securities — the two above and USAA — are recorded in `EXCLUDED_FROM_EDGAR` and
recovered from regulatory data at Milestone 3, as 0010 already provides for the first two. The seven foreign
banking organisations are a scope boundary rather than a coverage failure and are not
recovered at all: they are not US bank holding companies and never had EDGAR coverage to
lose. Both counts are published on the data health page, because a reader entitled to ask
what "largest fifty" excludes should not have to reconstruct it.

The audit refuses to guess. A group the pinned table does not cover raises rather than
falling through as covered, so a shift in FDIC data surfaces as a failure rather than as a
quietly improved coverage rate.

---

## 0017 — Seat pinned filers alongside the ranked fifty rather than inside it

**Date** 2026-09-09
**Status** Accepted. Resolves a conflict between 0005 and 0015.

**Context.** 0005 retains terminal filers, pinned by CIK, so that a pipeline built on
currently listed companies cannot understate the effect under study. 0015 decides
membership by peak total assets across the study window and takes the largest fifty. The
two rules conflict for PacWest Bancorp: it peaked at $41bn and ranks 58th of the 621 filers
that pass the deposit screens, against a fiftieth-place cut of $50bn.

This is not the ranking failing to see a shrinking bank. Ranking on the peak of the window
already keeps an institution at the size it reached, which is why SVB is seated at 19th on
$212bn despite filing nothing after 2022Q4. PacWest was simply never a top-fifty bank by
assets. It is in the project because 0010 selected it as a terminal filer that spans both
cycles and exited by merger after sustained deposit outflow, which exercises the terminal
filer and entity event paths together — a reason the ranking has no way to express.

**Decision.** Pinned filers are additional to the fifty rather than seated within it. The
universe holds 51 members: the largest fifty by peak assets plus PacWest, carrying a
`pinned` flag and the reason on the row. A pinned filer that would have ranked inside the
fifty anyway is marked in place rather than added twice. A pinned CIK that does not survive
the membership screens raises rather than being seated silently.

**Alternatives.** Displace the fiftieth member, which keeps the count at fifty but drops a
bank that was genuinely larger in order to fit one that was not, and makes the published
ranking a worse description of the banking system than the data supports. Lower the cut
until PacWest qualifies, which would admit eight more banks nobody has argued for to solve
a problem with one. Drop PacWest and rely on SVB alone, which leaves the terminal-filer
path exercised only by a bank that failed outright, never by one that exited by merger.

**Consequences.** The universe size becomes a reported quantity rather than a constant,
which is consistent with 0004 already treating sample size that way. Every headline result
must state whether it runs on the ranked fifty or on all seated members, because including
a bank that was never top-fifty changes the composition of a cross-bank distribution.
Rankings and quartile transitions are computed on the ranked fifty; survivorship
comparisons use all seated members, which is the reason the pin exists.

Silvergate is not pinned. It ranks 116th on a $16bn peak and, as 0010 records, its first
10-K covers fiscal 2019, so it cannot contribute to the cross-cycle test at all.

---

## 0018 — Commit the resolved universe and rebuild it deliberately

**Date** 2026-09-09
**Status** Accepted

**Context.** Milestone 1 exits when the full universe ingests reproducibly. Universe
construction reads live XBRL frames, and the fiftieth place is decided by a $50bn cut with
banks a few hundred million apart around it. A filer restating total assets, or publishing
a fact that lands it in a frame it was previously absent from, reorders the cut. Ingestion
driven straight from a rebuild would then cover a different set of banks than the previous
run, silently, and every result downstream would shift with no record of why.

**Decision.** The resolved universe is committed to `data/seeds/universe.csv` and ingestion
reads that file. Rebuilding is a separate, deliberate act: `--write-seed` regenerates it and
`--check` fails when a fresh build departs from it. Membership changes and rank changes are
reported separately, because a bank entering or leaving changes what is ingested while a
bank moving one place changes only the order results are presented in.

**Alternatives.** Rebuild on every run, which is reproducible only in the sense that the
code is deterministic — the inputs are not. Pin the CIKs in Python beside `PINNED_FILERS`,
which makes the universe a code change rather than data and puts fifty-one rows of
generated content into a module. Freeze the frames themselves, which fixes the inputs but
also freezes the restatement history the secondary question depends on.

**Consequences.** Ingestion, and every result built on it, covers a fixed set of filers
until someone changes the seed and says why in the commit. The seed can go stale: a bank
crossing into the top fifty will not appear until the universe is rebuilt, so `--check`
belongs in the scheduled refresh at Milestone 6 as a warning rather than a failure. The
diff is the review artefact — a rebuild that adds one bank and removes another is a
one-line change to read, which is the point of committing the resolved list rather than the
rule that produced it.

---

## 0019 — G4 fails once endpoint averaging is actually applied

**Date** 2026-09-11
**Status** Open. Supersedes the G4 outcome recorded on 2026-09-08.

**Context.** Lifting the bank-quarter panel into the library for Milestone 2 surfaced a
defect in `previous_quarter_end`. It stepped back one day from the first of the *month*
rather than the first of the *quarter*. A quarter end falls in the last month of its
quarter, so 2023-03-31 became 2023-03-01, then 2023-02-28, which resolves to 2023-03-31
again. The function returned its own argument for every quarter end it was given.

The opening balance was therefore always the closing balance, `average_balance` averaged a
figure with itself, and every denominator was a period-end balance while the row recorded
`avg_method = 'endpoint'`. The two-point average 0011 specifies was never computed.

The industry benchmark did not catch it. `aggregate_series` divides summed expense by
summed closing balances and never calls the averaging path, so it could not test the
averaging method that 0014 credits it with testing. That claim in 0014 is wrong and is
corrected here: the benchmark tests units, annualisation and tag mapping, not averaging.

**Effect.** With the defect fixed, G4 fails.

| | Before | After |
|---|---|---|
| Ally Financial, test cycle | 0.681 | 0.677 |
| Zions Bancorporation, test cycle | 0.574 | 0.593 |
| Margin | +0.108 (pass) | +0.085 (fail, threshold 0.10) |

The industry benchmark is unchanged at 0.354 calibration and 0.480 test, because it never
used averaging. Every bank's beta moves by less than 0.015; the ranking is undisturbed.

**Open question.** The contrast G4 exists to detect is present and correctly signed — a
direct bank still reprices faster than the branch-funded regional — but by less than the
threshold set in advance. Three courses, none yet taken:

1. Accept the failure and invoke a fallback from specification 9.2.
2. Judge that the 0.10 threshold was arbitrary and that the benchmark, which 0014 already
   calls the stronger check, carries the validation. This must be argued on its merits and
   not because the number came in low, which is precisely the reasoning the gate exists to
   prevent.
3. Question the comparator rather than the metric. G4 assumes a branch-funded regional is a
   low-beta bank, and in the test cycle that premise is doubtful: Zions at 0.593 sits
   mid-pack, while the genuinely low-beta filers are the branch-funded megabanks, Wells
   Fargo at 0.368 and Bank of America at 0.428. Ally against Wells Fargo is +0.309. Changing
   the comparator after seeing the result is a re-specification and has to be recorded as
   one.

No course is chosen here. AGENTS section 5 requires a failed gate criterion and its chosen
fallback to be recorded before work changes direction, and the choice is not the
implementer's to make alone. Milestone 2 work continues on the panel and tier coverage,
which do not depend on the outcome; nothing that rests on G4 proceeds until this is closed.

---

## 0020 — The completeness check excludes four filers outright; proposal to scale rather than reject

**Date** 2026-09-12
**Status** Proposed. Extends 0013.

**Context.** 0013 introduced a completeness check on reconstructed numerators after M&T
Bank's summed components captured 29 percent of its true deposit expense and produced a
test-cycle beta four times below the next lowest bank. Below 80 percent coverage the
bank-quarter is marked tier X and excluded. That was calibrated on one filer.

Across the fifty-one-filer universe the check fires on 184 bank-quarters and five filers,
and it separates into two clearly different populations:

| Filer | Tier X quarters | Median coverage | Range |
|---|---|---|---|
| M&T Bank | 31 | 0.26 | 0.02 – 0.47 |
| E*TRADE | 3 | 0.07 | 0.00 – 0.34 |
| Valley National | 57 | 0.55 | 0.16 – 0.75 |
| Flagstar | 53 | 0.73 | 0.45 – 0.80 |
| First Horizon | 40 | 0.75 | 0.65 – 0.79 |

M&T and E*TRADE are decisively incomplete and the check is doing exactly what 0013 built it
for. First Horizon is a different case: every one of its forty quarters lands between 0.65
and 0.79, never once clearing the line. Its non-deposit funding is fully tagged — long-term
debt, short-term borrowings and trading liabilities are all present — so the implied figure
the check tests against is sound. It tags time and savings deposit expense but not the
demand, NOW and money-market components, and the missing quarter is real rather than an
artefact of the comparison.

The consequence is that M&T, Flagstar and Valley National carry no headline coverage in
either cycle and First Horizon none in the calibration cycle. Four of fifty-one filers are
lost to this check alone.

**Proposal.** Do not lower the threshold. A reconstruction capturing 75 percent of deposit
expense understates a bank's beta by roughly a quarter, which is the distortion 0013 exists
to prevent, and moving the line to rescue a filer is the same error in the other direction.

Instead add a route that uses implied deposit expense — total interest expense less
identifiable non-deposit funding — as the numerator directly, where the non-deposit funding
list is demonstrably complete for that filer-quarter. This is less precise than a reported
figure and would carry its own provenance and a tier below reported reconstruction, but it
is a measured quantity rather than a truncated sum, and it recovers filers whose only defect
is that they decompose deposit expense incompletely.

**Alternatives.** Lower the threshold to 0.60, which admits First Horizon and most of
Flagstar while knowingly accepting a quarter of the numerator missing, and which was chosen
by looking at the answer. Scale the reconstructed sum up by the inverse of its coverage
ratio, which assumes the untagged components cost the same average rate as the tagged ones —
false, since time deposits reprice fastest and are the component most often tagged. Exclude
the four filers and state the loss, which is the status quo.

**Open.** Not decided. The proposal changes the tier hierarchy and the published sample, so
it belongs with the metric definition in specification 3.1 rather than in an implementer's
judgement. Nothing downstream is built on it yet.

---

## 0021 — Complete the concept lists rather than add an implied-expense route

**Date** 2026-09-13
**Status** Accepted. Supersedes the proposal in 0020.

**Context.** 0020 proposed using implied deposit expense — total interest expense less
identifiable non-deposit funding — as a numerator where component reconstruction fell below
the completeness floor. That proposal was tested before being built and it fails.

Across 2,524 bank-quarters where a reported deposit expense exists to check against, the
implied figure matches it within two percent only 48.8 percent of the time, and the upper
tail is severe: the ninetieth percentile of implied over reported is 1.914. The bias is not
confined to broker-dealers, though those are worst — E*TRADE at 14.0, Raymond James at 5.25,
Morgan Stanley at 4.32. Ordinary commercial banks are affected too: Zions at 1.71, Northern
Trust at 1.96, Huntington at 1.63. Implied deposit expense is unusable as a numerator.

The same measurement explains why. The non-deposit funding list, drawn from a twelve-bank
sample, omitted the funding sources the wider universe actually uses. Federal Home Loan Bank
advances appear for eleven filers across 1,212 facts and were never subtracted. So do
repurchase agreements, other short-term borrowings, junior subordinated debentures,
commercial paper and federal funds purchased. Subtracting too little leaves implied deposit
expense too high, which makes a complete reconstruction look short.

The deposit component list was incomplete in the same way, and that is the direct cause of
the exclusions 0020 was trying to rescue. First Horizon tags `InterestExpenseOtherDomesticDeposits`
across 139 facts and it was never summed: at 2019Q4 its time and savings components total
$49.6m against a reported $67.2m, and the missing $17.6m is exactly that concept. Valley
National publishes one combined `InterestExpenseNOWAccountsMoneyMarketAccountsAndSavingsDeposits`
concept across 216 facts, also never summed, leaving only time deposits captured.

**Decision.** Extend both lists to the concepts the universe uses, and resolve deposit
expense by mutually exclusive category rather than by summing every concept present. Within
a category the filer's own total is preferred where it publishes one, and otherwise the leaf
concepts present are summed. Totals and leaves are never added together, because several
filers tag both and summing everything would double count — the opposite of the
understatement the completeness check guards against.

**Alternatives.** The implied-expense route, refuted above. Lowering the floor to 0.60,
which would have admitted understated numerators while leaving the real cause untouched.

**Consequences.** Tier X falls from 184 bank-quarters to 71 and from five filers to five
with far smaller counts. Valley National is fully recovered, 57 excluded quarters to none.
First Horizon falls from 40 to 3. Flagstar falls from 53 to 32. M&T is unchanged at 31,
which is the right outcome: 0013 established its reconstruction genuinely captures as little
as 2 percent, and the completeness check was never wrong about it.

The headline sample does not change. Recovered quarters are tier 3, and specification 3.1
runs headline results on tiers 1 and 2 only, so the persistence sample stays at 37 filers.
The gain is to the robustness analysis and to the honesty of the data health page, not to
the headline.

Gate criterion G4 is unaffected: Ally and Zions both resolve at tier 1 from reported
concepts, and their betas are unchanged to three decimal places. Whatever is decided about
G4 cannot be an artefact of this change.

---

## 0022 — Record G4 as failed and replace it with a cross-sectional test

**Date** 2026-09-13
**Status** Accepted. Closes 0019.

**Context.** 0019 recorded G4 failing at +0.085 against a threshold of 0.10 once endpoint
averaging was actually applied. The margin is robust: completing the concept lists under
0021 left both betas unchanged, so the failure is not a data-completeness artefact.

G4 asks whether the metric measures repricing behaviour or reporting differences, by
comparing a direct bank against a branch-funded regional. Its premise is that a
branch-funded regional is a slow repricer. Measured across the universe that premise fails
on its own terms for the test cycle. Zions carries the second-highest non-interest-bearing
deposit share of any filer with a headline-tier beta, 44.6 percent, and still reprices at
0.612, mid-pack. The genuinely slow repricers are Wells Fargo at 0.409 and Regions at 0.401.
G4 selected as its low-beta exemplar a bank that is an outlier against the relationship it
was standing in for.

**Decision.** G4 is recorded as **failed** and is not revised, rethresholded or
recomparatored. The pass recorded on 2026-09-08 is withdrawn.

It is replaced, for construct validity going forward, by a cross-sectional test of the same
economic hypothesis across the whole universe, using a reported characteristic rather than a
hand-assigned funding label. Non-interest-bearing deposits pay nothing by construction and
are stickier than rate-seeking money, so a bank funded by more of them has less of its base
to reprice. The prediction, fixed before measurement, is a negative rank correlation against
cumulative deposit beta.

**Result.** Spearman −0.358 across the 30 filers carrying a headline-tier test-cycle beta, a
reported deposit split and a beta at or below 1.0; −0.409 across all 32 before excluding
implausible betas. Negative as predicted.

**Why this is not moving the goalposts.** The failure is recorded permanently rather than
erased, and the replacement is not a rerun of the same comparison with friendlier inputs. It
was specified with a directional prediction before being computed and could have come back
flat or positive, which would have corroborated the failure rather than dissolved it. It
rests on 30 filers instead of 2, and on a reported balance-sheet split rather than a
judgement about which bank typifies which funding model — the judgement that G4 got wrong.
The industry benchmark, which 0014 already calls the stronger check, continues to pass at
0.354 and 0.480.

This reasoning is recorded because the move is legitimately suspicious and a reader is
entitled to test it. The honest summary is that G4 was a weak test, it failed, and the
project now has a better one.

**Consequences.** Specification 9.1 records G4 as failed with the replacement criterion and
its result alongside. No fallback from 9.2 is invoked: fallbacks exist for a metric that
cannot be constructed, and the evidence is that it can be. Two filers, Santander Holdings
USA at 2.941 and Raymond James at 1.695, return betas above 1.0 and are carried as an open
data quality finding for Milestone 2 rather than silently dropped.

---

## 0023 — Adopt the derived cycle windows as they fall

**Date** 2026-09-25
**Status** Accepted

**Context.** Specification section 2 requires the cycle windows to be derived from the
federal funds series rather than hardcoded, and `dim_rate_cycle` now does so. Until now the
analysis scripts each pinned their own windows, and they did not agree with one another:
the test cycle ended at 2023Q3 in the gate script and at 2023Q4 in the tier coverage and
construct validity scripts.

The derivation does not reproduce the pinned windows exactly. It places the test cycle at
2022Q1 to 2023Q4, matching two of the three scripts. It ends the calibration cycle at
2019Q1, a quarter before the 2019Q2 the specification pinned, because the quarterly average
of the monthly effective rate is 2.403 percent in 2019Q1 and 2.397 percent in 2019Q2. The
last hike of that cycle was in December 2018, so 2019Q1 is the first full quarter at the
peak, and the rule is right by its own definition. It also means the specification's
window was a judgement that happened to include one more quarter.

The test cycle peaks on a plateau, 2023Q4 to 2024Q2 at 5.33 percent. The rule ends the
cycle at the first quarter of the plateau, consistent with specification 3.2, which
measures a beta from cycle start to cycle peak.

**Test.** Before adopting the windows, `analysis/milestone2/cycle_sensitivity.py` shifts
each derived boundary one quarter either way and compares the resulting headline-tier
betas with the derived ones by Spearman rank correlation across the filers both windows
can measure. The shifts cover both of the old pinned ends without choosing them by hand.

| Cycle | Shift | Filers | ρ, all | ρ, plausible betas |
|---|---|---|---|---|
| Calibration | start 2015Q3 | 43 | 0.976 | 0.996 |
| Calibration | start 2016Q1 | 43 | 0.997 | 0.997 |
| Calibration | end 2018Q4 | 43 | 0.892 | 0.884 |
| Calibration | end 2019Q2, the old pinned end | 43 | 0.960 | 0.957 |
| Test | start 2021Q4 | 40 | 0.992 | 0.990 |
| Test | start 2022Q2 | 40 | 0.994 | 0.993 |
| Test | end 2023Q3, the gate script's end | 40 | 0.876 | 0.984 |
| Test | end 2024Q1 | 40 | 0.878 | 0.979 |

A plausible beta lies between 0 and 1: above 1 is the ceiling the construct validity check
already applies, and below 0 means deposit cost fell across a tightening cycle.

Only within-cycle ordering was compared. The cross-cycle persistence correlation, which
these windows exist to feed, was not computed under any alternative, so no window could be
chosen by how the headline comes out.

**Decision.** Adopt the derived windows as they fall: calibration 2015Q4 to 2019Q1, test
2022Q1 to 2023Q4. Analysis from Milestone 2 onward reads both from `dim_rate_cycle` through
`marketscope.cycles` and pins no window of its own. The Milestone 0 scripts keep their
pinned windows unchanged, since they are the record of what the gate measured.

**Alternatives.** Keep 2019Q2 as a hand override. The ordering barely differs, at 0.960,
and an override would reintroduce exactly the per-script judgement section 2 exists to
remove. End the test cycle at 2023Q3 to keep a fourth quarter out of the endpoint. Its
disagreement with the derived end comes from one filer, below, and moving a boundary to
avoid one bad value is fixing data by moving the window. End at the last quarter of the
plateau. Deposit costs keep rising after the policy peak, so a later end lifts the median
beta, from 0.575 to 0.587 a quarter on, but section 3.2 defines the beta to the peak and the
ordering holds at 0.979.

**Consequences.** The calibration cycle loses a quarter, fifteen to fourteen, which moves
the tier coverage floor every filer is tested against. Tier coverage is rerun against the
derived windows. The construct validity window was already 2022Q1 to 2023Q4 and does not
change.

The one fragile comparison is ending the calibration cycle a quarter before the peak, at
0.884. That is an argument for the rule rather than against it: 2018Q4 is not a turning
point, and cutting a cycle before the rate has finished moving is the kind of choice that
changes the answer.

The test-cycle end comparisons fall to 0.876 and 0.878 across all filers because Bank of
New York Mellon's derived 2023Q4 cost of deposits is −0.57 percent, between 3.46 percent in
2023Q3 and 3.71 percent in 2024Q1. Its 2024Q4 and 2025Q4 values are negative too, so the
fourth-quarter derivation fails for this filer and the fault is not in the window.
Specification 7.2 already requires derived Q4 values to be non-negative and within band of
neighbouring quarters. That check is not yet built and has now found its first case. It is
carried as an open Milestone 2 data quality finding alongside the Santander and Raymond
James betas above 1.0 recorded in 0022.

Two endpoints in the design, the calibration start and the test end, are fourth quarters
and therefore derived as fiscal year less nine months. This follows from where the rate
turned and is not chosen, but it means those endpoints carry whatever error the
derivation carries.

---

## 0024 — Resolve the deposit panel in a dbt Python model, not in SQL

**Date** 2026-09-30
**Status** Accepted. Amends the model layout in specification 7.1.

**Context.** Milestone 2 exits when `fct_deposit_beta` is populated with tiers. Specification
7.1 lays the path to it out as SQL models — `int_fact_precedence`,
`int_deposit_expense_harmonised`, `int_deposit_balance_harmonised`, `int_bank_quarter_panel`
and `int_deposit_cost` — which implies reimplementing the metric in SQL. The metric already
exists in Python: restatement precedence and fourth-quarter derivation in
`marketscope.facts`, the quarterly panel in `marketscope.panel`, and the tiers, resolution
routes, category-wise reconstruction and completeness check in `marketscope.metrics`. Every
Milestone 0 and Milestone 2 result was produced by that code and it carries the project's
unit tests.

**Decision.** `int_deposit_cost` is a dbt Python model. It reads the panel concepts from
`stg_sec__company_facts` and hands them to `marketscope.deposit_cost`, which builds each
filer's panel and resolves every bank-quarter through the same functions the analysis
scripts call. The four intermediate SQL models that would have reimplemented those steps are
not built. `fct_deposit_beta` and everything downstream of the resolved bank-quarter stay in
SQL, where cycle windows and cross-bank joins belong.

**Evidence.** Built against the current warehouse, the model reproduces the tier coverage
script's output exactly: 3,066 bank-quarters across 51 filers, every tier, provenance and
averaging method identical, and costs equal to within 1e-16. The model runs in about five
seconds.

**Alternatives.** Reimplement the metric in SQL as the layout specifies. That produces two
implementations of a definition that changed three times during Milestone 0 and once during
Milestone 2 (0011, 0012, 0013, 0021), and each change would then have to be made twice and
kept in step by nothing stronger than a parity test. The category-wise reconstruction, the
refusal of a partial non-interest-bearing residual and the tiled-quarter Q4 derivation are
all awkward in SQL and are exactly where a silent divergence would land. Alternatively, a
standalone Python step writing the panel into the raw schema for dbt to read as a source.
That keeps one implementation too, but puts derived data in a schema whose contract is that
it holds endpoint payloads and nothing else, and moves the step outside the DAG, so a
`dbt build` could run on a panel resolved from an older load.

**Consequences.** The metric has one implementation and one set of unit tests, and dbt
tests its output: tier values, provenance values, one row per bank-quarter, and the 0 to 8
percent range from specification 7.2 at warn severity. The price is that the intermediate
steps are not separately materialised, so a harmonised expense or balance cannot be queried
in the warehouse on its own; the tier coverage script remains the place to inspect them.
dbt Python models require the `marketscope` package in the environment dbt runs from, which
the project's own install already provides. `mypy` now covers `transform/dbt/models` so the
model is checked like the rest of the code.

The range test fires on its first run, on 55 bank-quarters. It catches both open findings
already carried — Santander Holdings USA and Raymond James above 8 percent from 2023, and
Bank of New York Mellon's negative derived fourth quarters — plus Flagstar's tier 3 costs
above 8 percent from 2024, and small negative costs of at most 0.16 percent at State
Street, Northern Trust and Citigroup between 2020 and 2022. The last group is probably
genuine rather than a fault: custody banks passed negative euro and yen rates on to foreign
depositors in those years. None is resolved here.

---

## 0025 — Band derived fourth quarters against the range of their neighbours

**Date** 2026-10-02
**Status** Accepted

**Context.** Specification 7.2 requires a derived fourth quarter to be non-negative and
"within band of neighbouring quarters" without saying what the band is. With `q4_derived`
now on `int_deposit_cost`, the test can be written, and the band has to be chosen.

A threshold calibrated on every reported quarter is contaminated. A first and a third
quarter each have a derived fourth quarter as one neighbour, so a faulty Q4 makes its
reported neighbours look like outliers too: BNY Mellon's 2023Q3 and 2024Q1 sit more than
two points from the midpoint of their neighbours only because 2023Q4 is −0.57 percent.
Only a second quarter has two reported neighbours.

**Decision.** Measure how far a quarter lies outside the range of its two neighbours,
which is zero for any quarter lying between them, so a quarter on a steady trend is never
flagged however fast rates move. Across the 693 second quarters with two reported
neighbours the largest such distance is 0.33 percentage points. The band is set at one
percentage point, three times that. A derived fourth quarter is flagged if it is negative,
or if it lies more than one point outside its neighbours' range. The test warns rather
than fails, like the other plausibility tests.

**Alternatives.** Distance from the neighbours' midpoint, which flags a quarter on a
steep trend and, calibrated on all reported quarters, sets a threshold inflated by the
faults it exists to catch. A ratio band on the neighbours, which is unstable where costs
are near zero, as they were in 2020 and 2021. A percentile of the clean distribution
rather than a multiple of its maximum. The 99.9th percentile of 693 observations sets the
line at 0.18 points and is tighter than the data supports.

**Consequences.** Fourteen derived quarters are flagged. Three are BNY Mellon's negative
fourth quarters of 2023 to 2025, the case recorded in 0023. Five are new: Santander
Holdings USA at 2.61, 2.67, 1.90 and 3.20 percent in the fourth quarters of 2011 to 2014,
against neighbours near 0.5 percent, and CIT Group at 3.58 percent in 2014Q4 against
neighbours of 1.67 and 1.69. All five fall before the calibration cycle and feed no beta.
The remaining six are negative fourth quarters in 2020 and 2021 at State Street, Northern
Trust, BNY Mellon and Citigroup, caught by the non-negativity rule rather than the band.

That last group corrects the methodology as first written, which stated that none of the
small negative costs of 2020 to 2022 fell in a fourth quarter. Six do. At State Street,
Northern Trust and BNY Mellon the neighbouring quarters are negative or near zero too, so
the derivation is not the likely cause and the negative-rate explanation stands. Citigroup
is less clear: its 2020Q4 is −0.02 percent between neighbours of 0.50 and 0.27, inside the
band but not consistent with them, and is left open.

---

## 0026 — Use a reported fourth quarter wherever one exists

**Date** 2026-10-03
**Status** Accepted. Refines the derivation in specification 4.

**Context.** 0023 and 0025 carried BNY Mellon's negative derived fourth quarters, among them
−0.57 percent at 2023Q4, the endpoint of its test-cycle beta, as a derivation failure with
an undiagnosed cause. The cause is a difference of scope between two forms that use the
same concept. BNY Mellon's 10-Qs tag total deposit interest expense as
`InterestExpenseDeposits`. Its 10-K tags deposits in domestic offices under that concept and
deposits in foreign offices under `InterestExpenseForeignDeposits`. From 2019 to 2022 the
two annual figures sum exactly to the four reported quarters: $958m and $636m against
$1,594m in 2019, $980m and $607m against $1,587m in 2022. Fiscal year less nine months
therefore returns the fourth quarter's domestic expense less nine months of foreign
expense.

The fourth quarter was never missing. BNY Mellon reports it as a comparative in the next
first-quarter 10-Q, so a reported 2023Q4 of $2,108m was in the warehouse throughout.
`build_panel` applied derived quarters after reported ones, and the derived value
overwrote it.

**Decision.** Where any filing reports a fourth quarter directly, that value is used.
Derivation runs only where none does. It exists to supply an absent figure, not to compete
with a published one.

**Alternatives.** Refuse a derived quarter that comes out negative. Negative deposit
interest expense is genuine at the custody banks in 2020 and 2021 — BNY Mellon itself
reports −$45m for 2021Q4 — so the rule would discard real values while leaving a
mis-scoped positive derivation in place. Read the annual figure as domestic plus foreign
wherever both are tagged. That rebuilds one filer's 10-K presentation inside the
derivation and needs a rule for every other split a filer might use, where a reported
quarter settles the question outright wherever one exists.

**Consequences.** Twenty-five derived quarter values across four filers have a reported
counterpart. BNY Mellon's eleven disagree with it in every year, by between 45 and 500
percent. The other fourteen, ten at PacWest, three at Flagstar and one at CIT, agree
exactly. Seventeen bank-quarters in `int_deposit_cost` change from derived to reported,
leaving 743 of 3,066 derived. Five costs change, all BNY Mellon's from 2020Q4 to 2024Q4:
2023Q4 moves from −0.57 to 3.81 percent and the test-cycle beta from −0.097 to 0.744. The
three warn-severity tests fall from 55, 14 and 5 rows to 54, 11 and 4.

BNY Mellon's 2025Q4 has no reported counterpart yet and is still derived, at −0.74
percent, and the derived-quarter test still flags it. It feeds no beta. Any year in which
no 10-Q reports the fourth quarter will derive wrongly for this filer, because the scope
difference is in its 10-K. That is recorded rather than special-cased.

The analysis outputs that read the affected quarters, among them the cycle sensitivity in
0023, are rerun after this change rather than restated here.

---

## 0027 — Refuse an interest-bearing base that does not reconcile to total deposits

**Date** 2026-10-03
**Status** Accepted. Refines 0012. Resolves the betas above 1.0 carried by 0022 and the
costs above 8 percent carried by 0024.

**Context.** Three filers' costs of deposits rose steadily past 8 percent from 2023 and
stayed there, and Santander Holdings USA and Raymond James returned test-cycle betas of
2.941 and 1.695. The cause is the same in each case. The filer tags one line of its
deposit table under `InterestBearingDepositLiabilities`, the concept 0012 reads as the
whole interest-bearing base. At 2023Q4 Santander tags $11.6bn against $77.1bn of deposits,
of which $15.5bn pay no interest, so its cost of deposits was measured on about a fifth of
the $61.6bn base and came out at 15.78 percent. Flagstar tags $30.7bn, exactly its
money-market line, against an interest-bearing base of $61.0bn. Raymond James's tagged
figure covers between 10 and 40 percent of its base in every quarter it appears. US
Bancorp, until 2015Q3, tagged interest-bearing deposits excluding time deposits of
$100,000 or more, which it tagged separately: at 2015Q3, $185.9bn interest-bearing, $83.5bn
non-interest-bearing and $25.9bn of large time deposits sum exactly to $295.3bn of
deposits.

Interest-bearing and non-interest-bearing deposits partition total deposits. A base that
leaves part of the total unaccounted for is therefore not the base, and the filer's own
figures say so wherever all three are tagged.

**Decision.** Wherever a filer tags total deposits and a complete non-interest-bearing
figure, a reported or summed interest-bearing base must reconcile with them to within 2
percent of total deposits. A base that does not is passed over for the next route in
0012's order, which for every case found is the residual, total deposits less
non-interest-bearing deposits. A base that cannot be checked is used as reported.

**Evidence for the tolerance.** A reported base can be checked in 1,576 period ends across
the universe. 1,482 reconcile to within 0.1 percent and the other 94 miss by more than 8
percent. Nothing falls between, so any tolerance from 0.1 to 8 percent selects the same
quarters and the 2 percent figure carries no weight. The 94 are Santander's 47, US
Bancorp's 17, Raymond James's 15, Flagstar's 14 and one Synovus quarter in 2011. Summed
domestic and foreign components can be checked in 375 period ends. HSBC USA's four
quarters from 2011Q3 to 2012Q2 miss by 3 to 11 percent and are refused. Its 2017Q3 and
2017Q4 miss by under 1 percent and pass.

**Alternatives.** Mark the affected quarters tier X. The filer's own total and
non-interest-bearing figures already give the right base, and excluding a measurable
quarter discards it for no gain. Treat any cost above 8 percent as missing. That fixes a
symptom by moving a threshold, and a mis-scoped line covering 90 percent of the base would
pass under it unnoticed. Use the residual wherever it is available and ignore the reported
concept. Where the reported base reconciles the two agree to within 0.1 percent anyway, so
this changes no value, but it would record a derived figure where the filer published one.

**Consequences.** 98 bank-quarters change route, 94 from a reported base and HSBC's four
from summed components, and 104 costs change, the other six through the opening balance
of the following quarter. No tier changes, because every refused base resolves to the
residual at the same tier. Every beta outside 0 to 1 is resolved.

| Filer | Cycle | Before | After |
|---|---|---|---|
| Santander Holdings USA | Calibration | 1.453 | 0.240 |
| Santander Holdings USA | Test | 2.941 | 0.548 |
| Raymond James | Test | 1.695 | 0.601 |
| Flagstar, tier 3 | Test | 1.295 | 0.647 |
| US Bancorp | Calibration | 0.361 | 0.367 |

US Bancorp moves through its opening balance: its calibration cycle starts at 2015Q4, and
2015Q3 was the last quarter its reported base excluded large time deposits.

The cost range test falls from 54 bank-quarters to 24, all of them negative, and the beta
range test from 4 rows to none. The derived fourth-quarter test falls from 11 to 7, which
corrects 0025: Santander's fourth quarters of 2011 to 2014 were not a derivation failure.
Its 10-K year-end balances tagged the single line while its 10-Qs did not until 2016, so
only the fourth quarters were inflated.

The check cannot be made on 167 bank-quarters, because the filer tags no total or no
complete non-interest-bearing figure: Regions 45, KeyCorp 28, BNY Mellon 25, SunTrust 25,
HSBC USA 22, Truist 20 and CIT 2. Regions and SunTrust tag interest-bearing shares of 62
to 80 percent of total deposits, which is plausible. CIT's two are not. At 2014Q4 and
2015Q3 its tagged figure is 45 and 26 percent of deposits at a lender funded almost
entirely by interest-bearing deposits, and at 2015Q3 it is below CIT's own time deposits,
which cannot be true of the whole base. They are very likely the same fault, and this rule
cannot refuse them. 2014Q4 is CIT's derived fourth quarter flagged under 0025. Neither
quarter is a beta endpoint.

---

## 0028 — Record revisions as changes of value within a load, and defer the raw snapshot

**Date** 2026-10-05
**Status** Accepted. Amends the model layout in specification 7.1.

**Context.** Specification 4 requires the values restatement precedence discards to be
kept in a separate table so restatement magnitude can be measured, and 7.1 plans a dbt
snapshot on the raw fact table to capture restatements over time. Neither existed.
`marketscope.facts.superseded` could list the discarded values, but nothing called it, and
it returned every value other than the current one. That includes every comparative
column, which republishes a value unchanged. Of 946,834 us-gaap periods in the warehouse,
506,522 are reported more than once and 44,829 change value. A table of everything not
current would be dominated by repeats and would make every period look restated.

**Decision.** `int_fact_revisions` holds one row per change of value: the value in force
and the filing that first published it, and the replacing value and the filing that first
published that. It is a dbt Python model calling `marketscope.restatements`, and
`marketscope.facts.revisions` replaces `superseded`. Revisions are ordered by the same
precedence `latest_filed` applies, so the last revision of a period ends on the value the
panel uses, and a dbt test requires exactly one such row per revised period.

The table covers us-gaap, where the financial statements are tagged. Outside it, 18,978 of
19,022 changes were filing-fee facts from prospectus supplements, where every note offered
on a date reports its own amount against the same instant and separate offerings read as
revisions of one fact.

The raw snapshot is not built. The company facts endpoint keeps the value from every filing
that reported a period, comparatives and amendments included, so one load already holds the
revision history of everything EDGAR publishes. A snapshot would add only changes to the
endpoint's own content between loads, such as a fact withdrawn, and nothing yet needs that.
It is deferred, not dropped: if the scheduled refresh at Milestone 6 shows the endpoint
changing past values, it becomes necessary.

**Alternatives.** Window functions in SQL. That is a second implementation of precedence
that could disagree with the panel's without anything noticing; sharing the ordering
function makes disagreement impossible. Keeping every non-current value, as `superseded`
did, which buries 48,206 changes under half a million repeats. Building the snapshot now as
7.1 specifies, which costs a stateful table in a project whose raw layer is otherwise
replaced on every load, to capture something not yet observed.

**Consequences.** 48,206 revisions across 44,829 periods at all 51 filers. 2,883 periods
are revised more than once, at most nine times. The metric's own concepts account for
1,167 revisions across 1,124 periods at 47 filers.

A revision is a change of published value, not necessarily a correction. Most are first
carried by an ordinary filing — 27,400 by a 10-Q and 17,870 by a 10-K — against 553 by a
10-K/A and 903 by a 10-Q/A. They include reclassifications, recasts after an acquisition or
a change of segments, and the adoption of new accounting standards, and the table alone
cannot tell those from error corrections. Classifying them is the first task of the
secondary question, and nothing is claimed here about how often filers restate.

---

## 0029 — Extension namespaces were never searched; narrow the averaging finding

**Date** 2026-10-05
**Status** Accepted. Corrects the evidence recorded in 0011, whose decision stands.

**Context.** 0011 records that Milestone 0 scanned every taxonomy present for the twelve
sample filers, "including each filer's own extension namespace", and found no average
deposit balance. The methodology, specification 3.1 and comments in the pipeline, the
fact extraction and the panel say the same thing, and the pipeline's docstring justified
loading every taxonomy by the extension concepts it would capture.

The company facts endpoint publishes no extension namespace. The 1,809,702 facts loaded
for 51 filers come from six taxonomies — us-gaap, ffd, invest, dei, srt and ecd — and none
is a filer's own, although the pipeline loads every taxonomy a payload carries. The
Milestone 0 scan read the same payloads, so it could not have found an extension concept
had one existed. The statement was a belief about what the endpoint returns, written up as
a finding, and nobody checked it until the restatement work listed the taxonomies in the
warehouse.

**Decision.** The finding is narrowed to what was searched: no filer tags an average
deposit balance in any taxonomy the endpoint publishes. Whether filers tag averages under
their own concepts is unknown. Every document and comment that says otherwise is
corrected.

Endpoint averaging stands. A filer's own average concept, if it exists, is reachable only
through each filing's XBRL instance or the SEC's Financial Statement and Notes data sets,
which carry custom tags, and would have to be identified filer by filer. Until then no
reported average can reach the pipeline whatever the answer.

**Alternatives.** Search the extension namespaces now, through the Financial Statement and
Notes data sets. Worth doing, but the question it answers is narrower than the one that
matters, which is how far endpoint averaging misses the true average. Specification 5
already measures that against the true averages in regulatory filings at Milestone 3, and
that measurement holds whether or not any filer tags an average.

**Consequences.** No figure changes. The taxonomy pin in the panel keeps its place for a
different reason than the one recorded: eight concept names in the warehouse, among them
`NetCapital` and `DerivativeNotionalAmount`, are tagged under both us-gaap and srt or
invest, and one name in two taxonomies is two concepts. Tests that used a hypothetical
filer namespace now use srt, which is a case the data contains.

---

## 0030 — Keep the most recently filed value: the precedence rule does not carry the result

**Date** 2026-10-06
**Status** Accepted. Confirms the precedence rule in specification 4.

**Context.** Specification 4 resolves a period reported with different values by taking the
most recently filed one. The revision audit shows the rule accepting more than corrections.
Columbia Banking's filings since its 2023 reverse merger report Umpqua's history as its own,
so the rule replaces Columbia's 2022 figures with Umpqua's, and because a 10-Q restates the
comparative quarter's expense but not that quarter's balance sheet, a 2022 quarter can
divide Umpqua's expense by Columbia's balances. A 2025 Raymond James 10-Q reports 2024Q1's
deposit expense, $441m, against 2023Q1 as well, replacing the $206m that had stood since
2023. A rule that accepts these could be shaping results, and that had not been measured.

**Test.** `analysis/milestone2/precedence_sensitivity.py` resolves every bank-quarter twice,
on the most recently filed value of each period and on the value as first published, and
compares headline-tier betas within each cycle. The cross-cycle persistence result is not
computed under either rule.

| | Calibration | Test |
|---|---|---|
| Filers with a beta under both rules | 43 | 40 |
| Spearman, latest against original | 1.000 | 0.999 |
| Median beta, either rule | 0.319 | 0.575 |
| Betas moving by more than 0.01 | 0 | 1 |

51 of 2,814 headline bank-quarters differ by more than a basis point between the rules, and
none resolves under one rule but not the other. The one beta that moves is Columbia's
test-cycle beta: 0.459 on the latest figures, 0.476 on the originals.

**Decision.** The most recently filed value continues to win. The rule does not carry the
result, and it is the only one that admits a genuine correction.

**Alternatives.** The value as first published, which is immune to a later filing's
mistakes but discards every correction and recast with them, and measures the same ordering.
A rule that refuses a revision whose replacing value the same filing also reports for
another period, which is the signature of Raymond James's mis-dated quarter. Among
substantive revisions to the metric's concepts it fires seventeen times, and most are small
figures rounding to the same whole million in two periods, so it cannot tell a mis-dated
context from a coincidence and would be built for one case.

**Consequences.** Raymond James's 2023Q1 cost of deposits stays at 3.36 percent where the
original figure gives 1.57, between neighbours of 1.35 and 2.34 percent. It is not a beta
endpoint and is recorded rather than corrected. Columbia's test-cycle beta is unreliable
under either rule, because the entity changed inside the cycle. That is an entity
continuity problem and is handled as one, by the entity events table specification 4
already requires, rather than by the precedence rule.

---

## 0031 — Curate entity events by hand and cite the filing behind each

**Date** 2026-10-07
**Status** Accepted

**Context.** Specification 4 requires a table of mergers, acquisitions, CIK changes and
failures, so that bank-quarters an event touches can be flagged and a bank with a material
acquisition inside a cycle shown separately. XBRL records none of these. The revision audit
has already shown what an unrecorded event does: Columbia Banking's filings since its 2023
reverse merger report Umpqua's history as Columbia's own, and nothing in the warehouse said
so.

**Decision.** Events are curated by hand in a dbt seed, `entity_events`, and every row cites
the filing that reports it. `analysis/milestone2/entity_event_audit.py` checks each citation
against the filer's EDGAR history: the accession must belong to the filer, carry the form
and 8-K item cited, and have been filed between two days before the event and six days
after it, which covers the four business days an 8-K is due within.

The scope is events from 2015 that change a member's deposit base or end its reporting:
acquisitions of deposit-taking institutions or their deposits, including three purchased
from the FDIC as receiver; one reverse acquisition; seven exits by merger; one
deregistration; and one failure. Forty-four events, thirty-six evidenced by an 8-K Item 2.01
completion report, four by an Item 8.01 press release announcing completion, two by a Form
15, one by an Item 1.03 receivership report, and one, Citizens' acquisition of Investors
Bancorp, by an 8-K announcing the expected closing date because no completion report was
filed. That last is the weakest evidence in the table and is noted on the row.

Out of scope: acquisitions that brought no deposits, such as Morgan Stanley's of Eaton
Vance; branch purchases and sales; and changes of name or structure under an unchanged CIK,
such as BB&T becoming Truist or Zions merging its holding company into its bank in 2018,
where the filer and its reported history continue unbroken. No member changed CIK. Goldman
Sachs' 2016 purchase of GE Capital Bank's online deposits was considered and left out,
because no Goldman filing reporting it could be found.

**Alternatives.** Infer events from steps in reported deposits. That detects that something
happened but neither names nor dates it, and the deposit surge of 2020 produces steps no
acquisition caused. Take the history of each institution from the FFIEC's National
Information Center, which is the regulatory record of mergers. It is keyed on RSSD rather
than CIK and, as 0016 found, the FFIEC's bulk data sits behind a CAPTCHA. It remains the
natural check when regulatory data is ingested at Milestone 3.

**Consequences.** A dbt test requires every member whose last 10-K or 10-Q is more than a
year older than the newest in the load to carry an exit or failure event, so a filer leaving
the data cannot pass for a coverage gap. Nine qualify and all nine have one. A second test
refuses an exit dated before the period of the filer's last periodic report.

The table is maintained by hand, so an event after the last edit is missing until someone
adds it. The terminal-filer test catches an unrecorded exit at the next load; an unrecorded
acquisition by a member that keeps filing is caught by nothing yet. The deposit step each
event produced is measured in the next change, which also gives an acquisition that was
never recorded a way to show up.

MUFG Americas Holdings left EDGAR by deregistering in October 2021, after its 2021Q2 10-Q,
and not when its bank was sold to U.S. Bancorp in December 2022. Its exit is recorded at the
deregistration.

---

## 0032 — Measure each event by the deposit step it produced; a tenth is material

**Date** 2026-10-07
**Status** Accepted. Extends 0031.

**Context.** Specification 4 requires a bank with a material acquisition inside a cycle to
be shown separately, and 0031 recorded the events without measuring any of them. Deal
announcements quote the target's assets, which are not in the warehouse, would be one more
hand-entered figure, and are not the quantity that matters. What moves a beta is the share
of the acquirer's deposit base the acquisition brought in.

**Decision.** Each acquisition is measured by the step in the member's total deposits from
the quarter end before it completed to the quarter end it completed in. Balances come from
`int_deposit_balances`, a new Python model holding the deposit base at every quarter end a
filer reports it, resolved by the same library functions as the cost of deposits. It exists
because `int_deposit_cost` holds only quarters where a cost resolves: Schwab reports
deposits throughout 2020, but no cost resolves before 2021, and its TD Ameritrade
acquisition closed in that gap.

An acquisition is material if the step is a tenth or more. A step that cannot be measured
counts as material, because a size that cannot be read is not evidence of a small one.
`fct_deposit_beta.material_event_in_cycle` flags a beta when a material acquisition
completed in any quarter from the cycle's start to its measured end, the start quarter
included because its average balance straddles the completion.

**Evidence for the threshold.** Of 42 acquisitions, four moved the base by less than 9
percent: First Republic at JPMorgan by 0.9 percent, Suffolk at People's United by 4.3,
National Penn at BB&T by 5.8 and First Connecticut at People's United by 8.9. The other 38
moved it by 11.4 percent or more. Any line between 9 and 11 percent selects the same events.
The scale is right for the purpose: acquired deposits that are a tenth of the base and cost
one percentage point more than the acquirer's move the end-point cost by a tenth of a point,
about 0.02 of a test-cycle beta.

**What the measurement exposed.** Every quarter since 2015 in which deposits stepped by more
than 15 percent with no recorded event to explain it was checked for a completion filing.
Nine events had one and were missing from the seed: CIT's acquisition of OneWest and Western
Alliance's of Bridge Capital in 2015; PacWest's of Square 1, which closed in PacWest's
calibration start quarter; Columbia Banking's of Pacific Continental in 2017 and of Pacific
Premier in 2025; Fifth Third's of Comerica and Huntington's of Cadence Bank in February
2026; and the exits of Comerica and Synovus, both universe members, on 1 February and 1
January 2026. All nine were verified against the filing text and added. The seed holds 53
events, and the audit supports all 53.

Comerica and Synovus last filed a 10-Q for 2025Q3. The terminal-filer test of 0031 waited
until a filer's last periodic report was a year older than the newest, so it would not have
caught either until late 2026. It now waits six months, two missed quarterly reports, and
eleven members are terminal.

Large steps remain with no completion filing to explain them: the deposit surge of 2020 at
many filers; Santander Holdings USA in 2015Q4 and 2016Q3; Goldman Sachs in 2016Q2, the
quarter it bought GE Capital Bank's online deposits, which no Goldman filing reports;
E*TRADE in 2017Q1; Ameriprise in 2022Q3; and BNY Mellon in 2026Q1. None is recorded as an
event, because a recorded event has to cite its evidence.

**Alternatives.** Size each acquisition from its announcement, rejected above. A lower line,
such as 5 percent, which flags National Penn and Suffolk without any gap in the data to
justify it. Flagging every acquisition inside a cycle regardless of size, which would set
JPMorgan's test-cycle beta apart for an acquisition that moved its base by 0.9 percent.

**Consequences.** 38 acquisitions are material. In the calibration cycle the flag falls on
ten filers, nine of which have a beta; in the test cycle on nine, eight of which have one.
Columbia Banking's test-cycle beta is flagged through Umpqua, the reverse acquisition behind
the mixing recorded in 0030. The step includes any organic change in the same quarter, so it
overstates an acquisition completing during a surge, which errs towards flagging.

---

## 0033 — Close Milestone 2 and move bank-quarter event flags to Milestone 4

**Date** 2026-10-09
**Status** Accepted

**Context.** Milestone 2 exits when `fct_deposit_beta` is populated with tiers. It is: 102
rows, one per member per study cycle, 89 with a beta, each carrying both endpoint tiers, the
less precise as its own, and a flag where a material acquisition changed the deposit base
inside the cycle. The milestone also lists restatement precedence and entity events, and
both are built: 48,206 revisions recorded and their effect on betas measured (0028, 0030),
and 53 entity events verified against the filings that report them and sized by the deposit
step each produced (0031, 0032).

One part of specification 4 is not built. It asks for affected bank-quarters to be flagged
as well as betas, and no bank-quarter table carries the flag. The event quarter is on every
row of `bank_entity_events`, so the flag is a join, but the table it belongs on is
`fct_bank_quarter`, which the site's bank explorer reads and which does not exist yet.

**Decision.** Milestone 2 is closed. Flagging individual bank-quarters moves to Milestone 4
with `fct_bank_quarter`, where it will be read.

**Alternatives.** Build `fct_bank_quarter` now. It would be designed without its only
consumer and redesigned once the bank explorer exists. Add the flag to `int_deposit_cost`,
which would put a hand-curated seed inside the Python model that resolves the metric and
make the metric's one implementation depend on the event record.

**Consequences.** Nothing at Milestone 3 needs a bank-quarter flag: the persistence test
works on betas, and those are flagged. The open data quality findings carry forward
unresolved and are listed in methodology section 10: BNY Mellon's derived 2025Q4, CIT's
2014Q4 on an unreconcilable base, Citigroup's 2020Q4, the unconfirmed negative-rate
explanation for the custody banks, Raymond James's mis-dated 2023Q1 and the 167
bank-quarters whose interest-bearing base cannot be reconciled. Only the last reaches a
beta: five rest on an unreconcilable base at one endpoint or both, Regions and SunTrust in
the calibration cycle and BNY Mellon, HSBC USA and Truist in the test cycle.

---

## 0034 — Pre-register the persistence analysis before computing it

**Date** 2026-10-10
**Status** Accepted. Fixes specification 6 before any cross-cycle result exists.

**Context.** The headline result is the rank correlation between each bank's
calibration-cycle and test-cycle betas, and it has never been computed. The cycle windows
were adopted (0023) and the precedence rule confirmed (0030) by comparing orderings within
a cycle only, so that no choice could be steered by its effect on the headline. The same
discipline has to hold for the choices left: which filers enter, how the correlation is
judged, and which variants are reported. Made after seeing the answer, each of them is a
dial. Made now, each is a commitment.

The sample sizes below depend only on tiers, coverage and entity events, none of which
reveals how the two cycles' betas relate. They were counted before this entry was written;
the correlation was not.

**Decision.** The headline sample is every filer that meets all of:

1. A member of the ranked fifty, since rankings are computed on it (0017).
2. A beta in both cycles at tier 1, both endpoints included (specification 3.1).
3. Tier 1 cost of deposits in at least 80 percent of each cycle's quarters (specification
   7.2).
4. No partial cycle (specification 4).
5. No material acquisition inside either cycle (0032), since specification 4 shows those
   banks separately: a deposit base that grew by a tenth or more by acquisition between a
   beta's two endpoints measures the acquired franchise as well as the bank.

Twenty-two filers qualify. No filer is excluded for the value of its beta. Every beta is
currently between 0 and 1; if a later load produces one outside that range it is reported,
and the headline is repeated without it as an extra line rather than replaced.

The headline statistic is the Spearman correlation between calibration and test betas
across that sample, ties sharing the mean of their ranks. It is judged by a one-sided
permutation test of a positive correlation, 100,000 permutations of the test-cycle betas,
and given a 95 percent percentile bootstrap interval from 10,000 resamples of filers. Both
use the fixed seed 20261010 so the figures reproduce exactly. Persistence is supported if
the correlation is positive and the permutation p-value is below 0.05. With 22 filers the
smallest correlation that can clear that bar is about 0.36, so a weaker persistence would
probably not be detected: a result that does not clear it is reported as not shown, not as
absent.

Then, in the order specification 6 sets:

- Quartile transitions over the same sample, each filer placed in quartile ceil(4r/n) of
  its own cycle by rank r, with the share remaining in the same quartile reported against
  the quarter expected by chance.
- Pearson correlation and the OLS fit of test beta on calibration beta, with R²,
  explicitly secondary: absolute levels are not expected to transfer (0003).
- Material deviators: filers two or more quartiles apart between the cycles. Each is given
  a hypothesis in the write-up, and every such hypothesis is labelled as formed after the
  result.

Robustness variants, all reported beside the headline and none replacing it:

| Variant | Change to the sample | Filers |
|---|---|---|
| R1 | Tiers 1 and 2, coverage at either tier | 24 |
| R2 | Filers with a material acquisition inside a cycle included | 30 |
| R3 | Filers with a material acquisition between the cycles also excluded | 20 |
| R4 | Survivorship: terminal filers whose test beta ends early added, other rules applied over the quarters they filed | 23 |

R4 adds one filer, SVB, measured to 2022Q4. PacWest, the other partial-cycle filer, is
seated by pin rather than rank and made two material acquisitions in the calibration cycle,
so it fails rule 5 in every variant but R2, where it fails rule 1. First Republic and
Signature are added to R4 if they are recovered from regulatory data at Milestone 3, and
their absence until then is stated beside the result.

**Alternatives.** Include filers with a material acquisition in the headline, which gives
thirty filers and more power but measures, for eight of them, a bank and an acquisition
together; it is reported as R2. Tiers 1 and 2 in the headline, which specification 3.1
rules out. A two-sided test, which would treat a negative correlation as support for
something; the hypothesis is directional and was fixed as such in 0002. Fisher-transformed
intervals, which lean on a normality that a sample of 22 ranks does not earn; the bootstrap
does not. More robustness variants, such as shifted cycle windows: 0023 already shows the
within-cycle ordering survives them, and each further variant is one more chance to find a
favourable one.

**Consequences.** The analysis is mechanical from here. The script implementing it reads
these rules and nothing else, and any departure from them has to be recorded as a new entry
before its result is reported.

---

## 0035 — Validate against Call Reports with the metric's own arithmetic

**Date** 2026-10-13
**Status** Accepted. Narrows specification 5 for this source.

**Context.** Specification 5 compares the XBRL cost of deposits with the regulatory figure,
to state the tag mapping's accuracy as a measured error, and 0011 promises the same data
will measure the error of endpoint averaging, because regulatory filings report true
quarterly averages. The FDIC BankFind API is the regulatory source the project can reach
without a CAPTCHA (0016). It publishes each insured institution's quarter-end deposit
balances and quarterly deposit interest expense, domestic and foreign, but not the Call
Report's schedule of quarterly average balances. Its only averages are multi-point averages
of year-to-date positions, which are not a quarter's average balance.

**Decision.** The regulatory cost of deposits is built with the arithmetic of the XBRL
metric — quarterly expense times four over the two-point average of quarter-end
interest-bearing deposits — by the same library functions, from each group's insured
institutions summed per quarter. A difference between the two measures is then a difference
in the figures, which is what the tag mapping's error is. The endpoint-averaging error is
not measured from this source, and the claim in 0011 that it would be stays open.

**Alternatives.** Fetch the Call Report average-balance schedule from the FFIEC's Central
Data Repository, whose bulk files carry it. That would measure the averaging error but
requires parsing a different distribution, and the like-for-like comparison does not need
it. Compare on the FDIC's multi-point averages, which mixes an averaging difference into
every comparison and makes the tag mapping's error unreadable.

**Consequences.** `int_regulatory_deposit_cost` holds 2,863 group-quarters across the 43
groups, 1,266 of them a single insured institution. Comparing a holding company's filing
with the sum of its banks' Call Reports still differs by consolidation scope: deposits at a
non-US banking subsidiary appear in the holding company's figures but in no Call Report,
and deposits one subsidiary holds at another are eliminated in consolidation. The measured
error is therefore an upper bound on the tag mapping's own, and is reported separately for
groups of a single institution, as specification 5 provides. Averaging error stays an open
item for the FFIEC data.

---

## 0036 — Diagnose the four Call Report disagreements and leave both measures as they are

**Date** 2026-10-21
**Status** Accepted. Extends 0035.

**Context.** The regulatory comparison of 0035 left four tier 1 filers more than 10 basis
points from their Call Reports at the median: Citigroup, Capital One, American Express and
Morgan Stanley. Three of them are in the headline sample. Scope was suspected and not shown,
and an unexplained disagreement at a headline filer is a question about the headline.

A holding company's filing and the sum of its banks' Call Reports differ in one direction
by construction. Consolidation eliminates deposits one group entity holds at another and the
interest on them, so the filing can report less than the banks, never more. That makes each
disagreement testable: a ratio below one is consistent with scope, a ratio above one is not.

**Decision.** Each disagreement is split into a balance and an expense difference and tested
against the cause it points to, by a script rather than by inspection, and neither measure
is adjusted.

- Capital One's card bank held deposits placed by the rest of the group. Against the lead
  bank alone the median gap is 3.3 basis points, not 21.1.
- American Express reports fewer deposits than its only bank in every quarter since 2018Q2.
- Morgan Stanley's banks reported $91m a quarter more deposit expense than the group until
  2015Q2, on agreeing balances, and $1m after. No tier 1 quarter of it falls in a cycle.
- Citigroup reports more expense than its banks, which scope cannot explain. Its deposit
  interest expense included FDIC and foreign deposit insurance assessments until the fourth
  quarter of 2021 (2017 10-K, Note 4; 2021 10-K, Note 1). Removing the disclosed amounts
  brings every quarter from 2015 to 2021 within 10 basis points.

The regulatory groups stay as every insured institution under the holder, and Citigroup's
numerator stays as tagged. Citigroup's calibration beta with the assessments removed, 0.360
against 0.330, and the headline computed with it, +0.599 against +0.590, are reported beside
the result as a diagnostic.

**Alternatives.** Measure Capital One against its lead bank alone. It agrees better, but the
choice of which institution to drop is made after seeing which one disagrees, for one
filer, and the American Express shortfall has no institution to drop at all. Subtract the
assessments from Citigroup's numerator in the metric, through a pinned table of the
disclosed amounts. Citigroup publishes them only by year before 2020, so every quarter before
then would carry an allocation, and a hand-entered adjustment for one filer would sit inside the
one implementation 0024 keeps free of them. Carry the adjusted Citigroup beta into the
headline. 0034 fixed the headline before it was computed, and a change to one filer's
figure made after the result, however well documented, is the kind of dial it exists to
remove.

**Consequences.** The measured error of 0035 is unchanged and is still an upper bound on the
tag mapping's own; the four filers now carry a cause each, recorded in methodology 7.4. One
of the causes is not scope at all. A concept can be tagged correctly and still hold an item
another filer reports elsewhere, which no reconciliation within a filing can find and only
an outside source can. Citigroup's restatement also explains two of its derived fourth
quarters, recorded in methodology section 10. Whether other filers' annual figures were
restated where their quarters were not has not been audited.

---

## 0037 — Audit derived fourth quarters for restated years, and leave the derivation as it is

**Date** 2026-10-23
**Status** Accepted. Extends 0026 and 0030.

**Context.** 0036 found that Citigroup's restated annual figures for 2019 and 2020 had been
paired with nine-month figures that were never restated, because precedence picks each
period's most recently filed value separately and the fourth quarter is derived from the
two afterwards. Nothing within one filer's history can see this, and 0036 left open whether
it happens elsewhere. Many calibration cycles start on a derived 2015Q4, so the question
reaches the headline.

**Decision.** Every annual numerator figure is audited, and one is flagged where its current
value differs from the value it had when its nine months was last filed and the nine months
has not changed since that earlier value. Each flagged year is taken back to its consistent
value and the panel rebuilt through the library, so the effect is measured with the
metric's own arithmetic. The derivation itself is not changed.

The second condition was added after the first version of the audit flagged Santander's
2015Q4 at 21 basis points. Santander's 2016 reorganisation was combined into its 2015 nine
months in December 2016 and into its 2015 year in March 2017: the current values agree in
basis, and the first version had compared the restated nine months with the unrestated year.

28 annual figures at 16 filers are flagged, and 8 bank-quarters move by a basis point or
more. No headline beta is affected. The only beta endpoint that moves by more than a basis
point is First Horizon's tier 3 calibration start, by 10.

Santander's 2015Q4 and 2016Q3 deposit steps, left unexplained by 0032, are the same
reorganisation seen in balances. Santander Holdings USA became an intermediate holding
company on 1 July 2016 and combined the transferred entities retrospectively for all periods
presented (2016Q3 10-Q, 0000811830-16-000088). Its 2015 year-end balance was restated, from
$56.1bn to $65.6bn, while its 2015Q3 and 2016Q2 balances never were. No entity event is
recorded for it: the entity did not change, the basis of some of its published balances did,
and both endpoints of each beta are on the combined basis.

**Alternatives.** Derive every fourth quarter from the annual value consistent with its nine
months. It would correct the quarters above, but it changes the metric's one
implementation (0024), it needs its own tests, and the consistent value is not always the
right one: for Citigroup it restores the deposit insurance 0036 shows does not belong in the
numerator. With no beta in a pre-registered sample at stake, that change can be made on its
own merits later rather than inside an audit. Record the Santander reorganisation as an
entity event. 0032 would measure it by the step from an unrestated June to a combined
September, 19.8 percent, call it material and take Santander out of the headline for a
change in its reporting rather than in its deposit base.

**Consequences.** The eight quarters are listed in methodology 8.4 and carried in section
10. The same mechanism can reach balances as well as flows: a restated year-end beside an
unrestated quarter-end puts a step in the deposit base, which is what Santander's is.
Santander's calibration start is measured on the closing balance alone, so its beta does not
pair the two bases. Other balance steps have not been audited this way.

---

## 0038 — Read the FFIEC bulk Call Reports from archives downloaded by hand

**Date** 2026-10-28
**Status** Accepted. Extends 0016 and 0035.

**Context.** 0011 requires the error of endpoint averaging to be measured against the
quarterly average balances regulatory filings report, and 0035 left it open because the FDIC
BankFind API does not publish them. The Call Report's Schedule RC-K does, and the FFIEC's
Central Data Repository distributes every filer's schedules for a quarter as one bulk
archive. The archives are served from an interactive form rather than a stable address,
and an automated fetch of it was refused in October as circumventing the bot protection
0016 found on the FFIEC's public pages.

**Decision.** The archives are downloaded by hand, one per quarter, and placed unopened in
`data/raw/ffiec/`, which is not committed. The pipeline reads them from there. A reader
parses the RC-K average deposit items and, from RC-E and RC, the quarter-end balances on the
same definitions, and refuses an archive whose name, schedules or items are not as expected
rather than reading what it can. Thirty quarters are held: 2015Q3 to 2019Q3 and 2021Q4 to
2024Q4, which cover both study cycles and the quarter before each.

**Alternatives.** Fetch the archives in the pipeline. That means working around a control
the FFIEC put there to stop automated download, which this project does not do. Read the
averages from the FR Y-9C, whose Schedule HC-K reports them at holding-company level and
would remove the consolidation difference 0035 describes. The Y-9C is distributed by the
Federal Reserve's National Information Center behind the same kind of control, and the
FDIC CERT mapping already built for the Call Reports would not carry over.

**Consequences.** The FFIEC load is the one source a scheduled refresh cannot reproduce on
its own: a clean checkout reproduces it only once the archives are downloaded again, and
the methodology lists the quarters it needs. A missing quarter leaves its averages absent
rather than failing the load, and every measurement says which quarters it covers. The
quarters 2019Q4 to 2021Q3 are not held, so nothing in the trough between the cycles is
measured.

---

## 0039 — Measure each group's averaging error on the base its averages reconcile to

**Date** 2026-10-28
**Status** Accepted. Extends 0011 and 0027.

**Context.** Schedule RC-K's deposit averages are not the interest-bearing base the XBRL
metric divides by. RC-K averages interest-bearing transaction accounts, but it averages
every nontransaction account, interest-bearing or not, and banks that sweep demand balances
into savings for reserve purposes report the swept balances inconsistently. JPMorgan Chase
Bank's RC-K savings average, $1,305bn in 2023Q4, matches its quarter-end savings on RC-E
and exceeds its whole quarter-end interest-bearing domestic base. Zions's 2016Q4 average,
$18.2bn, is less than half its RC-E savings of $44.1bn, because it leaves the swept balances
out. Set against the wrong quarter-end figure, either looks like an averaging error of 20 to
100 percent.

**Decision.** Each group is measured on one of two bases on which RC-K and the quarter-end
schedules share a definition: the whole RC-K total against interest-bearing deposits, or
RC-K's nontransaction and foreign-office averages against RC-E's nontransaction accounts and
RC's interest-bearing deposits in foreign offices. A basis is chosen if the median gap
between the endpoint and the reported average across the group's quarters is within 2
percent, the interest-bearing basis first. A definitional difference holds in every quarter
and moves the median, while averaging error varies from one quarter to the next and largely
does not. The 2 percent is the base reconciliation tolerance of 0027, used again rather than
read from these gaps. A group that reconciles on neither is reported with both gaps and not
measured.

**Alternatives.** Measure every group on the whole RC-K total. For most groups that sets
an average including non-interest-bearing savings against an interest-bearing quarter end,
and records a definition as an error. Subtract each group's median gap and measure only the
variation about it. That would admit every group, but it would also remove any averaging
error that recurs at every quarter end, such as balances that leave at each quarter end and
return, which is exactly what an endpoint average misses.

**Consequences.** 32 of the 43 groups reconcile, 15 on the interest-bearing basis and 17 on
the nontransaction basis, over 880 group-quarters. Eleven do not: Citigroup, PNC, US
Bancorp, State Street, Citizens, M&T, First Citizens, First Horizon, Santander, SVB and USAA,
with median gaps on their closer basis from 2.0 to 9.1 percent. Four of the eleven are within
3 percent, and the analysis reports the measured error with them admitted at a looser
tolerance as a sensitivity rather than as the result. On the nontransaction basis the
interest-bearing transaction accounts are not measured at all, a median of 8 percent of the
RC-K total and up to 37 percent at the 90th percentile, and the error measured is assumed
to apply to them. A recurring quarter-end
effect larger than 2 percent at a group would also leave it unreconciled, so the error
measured on the 32 is a lower bound for any group where one exists.

---

## 0040 — Keep endpoint averaging in the metric and report the measured error beside it

**Date** 2026-10-29
**Status** Accepted. Closes the open item of 0011 and 0035. Corrects a figure in 0039.

**Context.** 0011 adopted endpoint averaging for every denominator and required its error
to be measured against regulatory averages. Measured at the 32 groups whose Call Report
averages reconcile (0039), across 870 group-quarters without a material acquisition, the
endpoint cost of deposits differs from the cost on the reported average by 0.63 basis points
at the median and 4.28 at the 90th percentile. Recomputed on reported averages, Call Report
cycle betas move by 0.004 and 0.003 at the median and order the groups as before. Restating
the headline endpoints that can be restated moves the pre-registered correlation from +0.590
to +0.617, inside its interval. The largest cost gaps are not averaging: Comerica's 2023Q1
is a change in how it reported swept balances and Zions's 2015Q4 a merger of its charters
into the certificate its group is keyed on. First Republic's 2023Q1, its run, is: the
endpoint average understates that quarter's balance by 11 percent.

0039 said JPMorgan Chase Bank's 2023Q4 savings average exceeded its whole quarter-end
interest-bearing domestic base. It does not: the savings average is $1,305bn and the base
$1,392bn. Its domestic RC-K averages in total, $1,898bn, exceed the base, which is the
point 0039 was making. Nothing in 0039's rule or counts depends on the figure.

**Decision.** The metric keeps endpoint averaging, with `avg_method` on every row as before.
The measured error is reported in methodology 7.6 and the restated headline is reported
beside the pre-registered one as a diagnostic.

**Alternatives.** Restate each cost of deposits on its group's reported average inside the
metric. That would put a figure from a second source into the one implementation 0024
keeps, for 32 of 51 members and only in the 28 quarters the archives hold, so the metric
would change basis between members and between quarters of one member; and 0034 fixed the
headline before it was computed. Replace the metric's denominator with RC-K wherever it is
available. RC-K is an institution's figure and the filing a holding company's, and on most
groups it averages a base that includes non-interest-bearing savings, which is the
comparability problem 0012 exists to avoid.

**Consequences.** The open item of 0011 is closed with a measured answer: endpoint
averaging is not where the metric's error lies. The tag mapping's error in 7.4 is larger at
the median and at the 90th percentile. The error is unmeasured at the 11 groups that
reconcile on neither basis, four of them headline filers, and a recurring quarter-end effect
larger than the 2 percent tolerance would place a group among them, so the measurement
describes the 32 groups it covers and not the 11. A scheduled refresh cannot reproduce it
without the archives (0038).

---

## 0041 — Close Milestone 3

**Date** 2026-10-30
**Status** Accepted

**Context.** Milestone 3 exits when the headline figure exists and is defensible. It exists:
the correlation between calibration and test betas across the 22 filers of the pre-registered
sample is +0.590, one-sided p 0.002, 95 percent interval +0.154 to +0.836, computed once on a
plan fixed before it (0034). The case for it being defensible rests on five checks, each made
after the plan and none able to change the headline:

- the four pre-registered variants, +0.534 to +0.629;
- survivorship: adding SVB, and First Republic and Signature recovered from Call Reports,
  +0.640 across 25 filers;
- the tag mapping against Call Reports, 1.1 basis points at the median at tier 1, with the
  four filers above 10 traced to a cause each (0035, 0036);
- the headline recomputed on Call Report betas, +0.601 (methodology 7.5);
- the error of endpoint averaging, 0.6 basis points at the median, and the headline on
  reported averages, +0.617 (0040).

Specification 6 also asks for a stated hypothesis for each material deviator. Each of the
three has one. State Street's was tested after the fact and failed, and it has no supported
one.

**Decision.** Milestone 3 is closed. The work it leaves open is carried, not finished:

- State Street's and Zions's moves between cycles, without a supported hypothesis;
- the consistent-basis fourth-quarter derivation 0037 declined, and the audit of balance
  steps between restated year-ends and unrestated quarter-ends;
- the unexplained deposit steps of methodology 8.3;
- the averaging error at the 11 groups that reconcile on neither basis (0039);
- Zions's regulatory group, which before 2016 holds one of its banks (methodology 10).

USAA is the third institution specification 4 said would be recovered from regulatory
data. Its Call Reports are loaded and enter the validation tables, but it enters no result:
it did not fail, so it is not part of the survivorship question, and 0034 names only First
Republic and Signature.

**Alternatives.** Hold the milestone open until State Street's deviation is explained.
Specification 6 asks for a hypothesis to be stated, not confirmed, and a hypothesis found
after the result and then confirmed would carry little weight. Add USAA to the universe on
its Call Reports. That would make one member's every figure regulatory, against
specification 1, for an institution outside the question.

**Consequences.** Milestone 4 can start: the site's overview, bank explorer and comparison
pages, and `fct_bank_quarter` with the bank-quarter event flags 0033 moved to it. The open
items above are listed in methodology sections 6.1, 8 and 10, which a reader of the site's
methodology page will reach.

---

## 0042 — Mark the pre-registered samples in the warehouse through the persistence library

**Date** 2026-11-02
**Status** Accepted. Extends 0024 and 0034.

**Context.** The site's comparison pages show where each bank sits in the headline sample,
its quartile in each cycle, and which robustness variants admit it. Those are decided by
the sample rules 0034 fixed: tier, coverage, partial cycles, terminal filers and two
acquisition rules. They are implemented once, in `marketscope.persistence`, which the
persistence analysis reads. The site reads the warehouse, not the analysis outputs.

**Decision.** `mart_cross_bank_comparison` is a dbt Python model that calls the library: it
reads the filers as the analysis does and places them with the same functions, so the
headline flag, the variant flags, ranks and quartiles in the warehouse are the analysis's
own. The quartile distance that makes a material deviator moves from the two analysis
scripts into the library beside the rules.

**Alternatives.** Write the rules again in SQL. Two implementations of a pre-registered
sample can drift, and a page that showed a filer in the headline that the reported result
left out would contradict the result on the site that presents it. Load the analysis
output files into the warehouse. That makes the warehouse depend on a script having been
run after the last build, which nothing checks.

**Consequences.** The mart holds 51 rows, one per member, and places the 22 headline
filers, the variants' 24, 30, 20 and 23, and the three deviators exactly as methodology 6.1
reports them. It reads the marts it depends on by name on the session, so they are also
referenced explicitly for dbt to order the build. First Republic and Signature, recovered
from Call Reports into R4, are not members and do not appear; the comparison page must
state them beside the result, as the methodology does.

---

## 0043 — State the persistence result on the site from the warehouse

**Date** 2026-11-02
**Status** Accepted. Extends 0042.

**Context.** The site's overview leads with the headline correlation, its p-value and
interval, the four robustness variants and the survivorship comparison with First Republic
and Signature. The persistence analysis computes them and writes them to a text report.
0042 put the sample each filer enters into the warehouse so the site and the analysis
cannot disagree about membership; the figures computed on those samples were still only in
the report.

**Decision.** `mart_persistence_result` is a dbt Python model with one row per sample: the
headline, R1 to R4, and R4 with the two recovered banks. It computes each through
`marketscope.persistence` on the pre-registered seed, permutation count and resample count.
Reading the two recovered banks moves from the analysis script into the library beside the
sample rules, as the deviator threshold did in 0042. A dbt test holds each sample's size to
the filers the comparison mart admits to it. `mart_recovered_beta` carries First
Republic's and Signature's cycle betas, which 0042 requires the comparison page to state
and which no other mart holds, since neither bank is a member.

**Alternatives.** Write the figures into the page text. They are fixed by a pre-registered
plan, but a page that states +0.59 beside a comparison table rebuilt on a later load would
not show the two had parted. Compute the correlation in the page's SQL from the comparison
mart's ranks. That reproduces the statistic but not the permutation test or the bootstrap
interval, which would then come from somewhere else.

**Consequences.** The mart reproduces methodology 6.1 to the last digit reported: +0.590,
p 0.0020, +0.154 to +0.836 across 22 filers, and +0.640, p 0.0005, across 25 with the
recovered banks. It adds about 15 seconds to a build, nearly all of it the 600,000
permutations. The analysis script's outputs are unchanged.

---

## 0044 — Build the site from a committed Parquet export of the tables it reads

**Date** 2026-11-02
**Status** Accepted

**Context.** Specification 8 calls for a static site at no running cost, and Milestone 4
exits when it deploys publicly. A static build needs its data when it runs. The warehouse
is gitignored and cannot be rebuilt unattended: the FFIEC bulk
archives are downloaded by hand (0038), and the SEC load takes a contact-bearing user agent
that a public workflow would have to hold as a secret.

**Decision.** `python -m marketscope.site_data` writes the nine tables the site reads to
`data/site/` as Parquet, one file per table, rows in key order, and the files are
committed. The export refuses an empty table or a repeated key, checks every written file
against its table's columns, types and row count, and replaces the published set only once
every file has passed. The site builds from these files and nothing else.

**Alternatives.** CSV, which a diff can be read in. Tried against the warehouse: reading
the files back by type inference turned `dim_bank.sic` into an integer and the 8-K item
`2.01` into a float, and columns such as the metric tier survive only because of the values
they happen to hold today. Parquet carries the types with the data. Commit the warehouse
itself: an 80 megabyte binary, rewritten by every load, for 160 kilobytes of published
tables. Rebuild
the warehouse in CI: blocked by the hand-downloaded archives, and a deploy would then
depend on the SEC, FRED and FDIC all answering. Build the site locally and push only its
output: the published pages would then have no committed source a reader could rebuild
them from.

**Consequences.** A change to a published figure arrives as a commit of the export, so the
site cannot move without a reviewable change to the repository. Parquet diffs are not
readable, so that commit's message has to say what moved; the export prints row counts to
help. The export has to be rerun after every `dbt build` that should reach the site, and
nothing yet checks that it was. Milestone 6's scheduled refresh is where that check
belongs.

---

## 0045 — Build the site on Evidence 40, pinned, rather than on Evidence Core

**Date** 2026-11-03
**Status** Accepted

**Context.** Specification 8 names Evidence.dev and a static site at no running cost. In
August 2026 Evidence replaced the open-source framework the specification assumed with
Evidence Core: a new CLI, Markdoc components and ClickHouse SQL. Core self-hosts as a Docker
server with basic authentication, documents no source for local DuckDB or Parquet files,
and drops templated pages, so it has no page per bank and no static output. The previous
framework's last release, `@evidence-dev/evidence` 40.1.8, dates from February 2026 and is
not deprecated on npm.

**Decision.** Build on Evidence 40.1.8 with its DuckDB connector, every Evidence package
pinned to an exact version and the lockfile committed. The connector reads the committed
export of 0044 through an in-memory database. CI builds the site on Node 26, the version it
was checked on, and deploys it to GitHub Pages under `/MarketScope`.

**Alternatives.** Evidence Core, on Docker or on Evidence Studio: a running server and a
login in front of a public site, against specification 8 and 0006. Another static
generator reading the export through DuckDB-WASM, such as Observable Framework: workable,
and the export of 0044 would carry over unchanged, but it replaces the framework the
specification names for no gain the site needs yet.

**Consequences.** The framework receives no further fixes upstream. What is deployed is
static files, so nothing unmaintained runs where the public can reach it; the exposure is
in the build. If Evidence 40 stops building on a supported Node, the pages are rewritten
for another static generator and the data layer is untouched. Specification 10 defers a
custom frontend until Evidence constrains a feature users need; that condition is
unchanged by this entry.

---

## 0046 — Replace Evidence with a React site that reads the export in the browser

**Date** 2026-11-04
**Status** Accepted. Supersedes 0045.

**Context.** The Milestone 4 pages on Evidence 40 read as a report rather than a website:
markdown pages with SQL blocks, a documentation sidebar, and charts that, beyond a line
and a bar, already went through Evidence's raw ECharts escape hatch. What a reader of the
site needs and Evidence does not provide without custom Svelte inside an unmaintained
framework (0045) is ordinary site behaviour: a navigation bar, a searchable and filterable
bank list, charts whose marks open the bank they stand for, one bank highlighted across
several charts, a sample selector that rescopes a table. That is the condition
specification 10 set for building a custom frontend.

**Decision.** `site/` is a static single-page application on Vite, React and TypeScript,
every package pinned to an exact version with the lockfile committed. It fetches the nine
Parquet files of 0044 and reads them in the browser with hyparquet. Each table is decoded
against a typed column spec that refuses a missing column, an empty table, a null in a
required column or a value of the wrong type, and the pages compute their figures from the
decoded rows in TypeScript rather than in SQL. Charts are Apache ECharts 6, the library
the Evidence pages already drew most of their charts with. GitHub Pages has no rewrite
rules, so the build copies `index.html` to `404.html` and the router takes a deep link
from there. CI type-checks, lints, checks formatting and runs the site's tests before it
builds.

**Alternatives.** Restyle Evidence through its layout component: the pages stay markdown
and SQL on a framework that receives no fixes. Observable Framework, named in 0045: static
and close to Evidence's model, but its pages are notebook documents too. DuckDB-WASM in
the browser to keep the SQL: several megabytes of WebAssembly to query 170 kilobytes, and
moving the logic out of page-embedded SQL is part of the point. Astro or another
generator that renders a page per bank at build time: better for search engines, at the
cost of a second rendering path no reader needs yet.

**Consequences.** The export of 0044 is unchanged and nothing in the warehouse or dbt
moves; `tests/test_site_data.py` now holds the site's loader, rather than its SQL sources,
to the exported tables. The figures the Evidence pages computed in SQL, including the Call
Report agreement, the headline sample summary and the bank display names, are
reimplemented in TypeScript and tested against the values the SQL gave on the same
export. The pages render only with JavaScript. A deep link is answered with HTTP status
404 before the app draws it: browsers show the page, but a crawler may treat bank pages as
missing. The script is about 370 kilobytes compressed, most of it ECharts and React.
Specification 10's deferred custom frontend is taken up by this entry.

---

## 0047 — Close Milestone 4

**Date** 2026-11-05
**Status** Accepted

**Context.** Milestone 4 exits when the site deploys publicly. The merge of the React site
to `main` on 4 November ran the site workflow, which checked, built and deployed it to
GitHub Pages at `https://aaron-darcy.github.io/MarketScope/`; the CI workflow on the same
commit passed. The four pages the milestone names are live and read every figure from the
committed export (0044, 0046): the overview, the bank explorer with a page per member, the
cross-bank comparison and the persistence case study. `fct_bank_quarter` carries the
bank-quarter event flags 0033 moved to this milestone.

Specification 8 asks two things of the bank explorer that are not on it. Its filing history
needs the filing records, which nothing exports yet. Its supporting fundamentals beyond
deposits and their cost have no table at all.

**Decision.** Milestone 4 is closed. Carried, not finished:

- the bank explorer's filing history, which comes with Milestone 5's filing-behaviour work,
  since both read the same filings;
- supporting fundamentals other than the deposit base, left until a page needs a figure
  the panel does not already resolve;
- the site at phone widths, which was built for and screenshotted at a desktop width only;
- the methodology page, which links to `docs/methodology.md` on GitHub until Milestone 6.

**Alternatives.** Hold the milestone until the filing history is on the bank pages. It
would mean building the filing tables for one page now and again for the case study, or
building Milestone 5's tables early under Milestone 4's name.

**Consequences.** Milestone 5 can start: the filing-behaviour case study, the data health
page, and the dbt tests and documentation. Its first table is the filing record both its
case study and the bank explorer read.

---

## 0048 — Judge filing delay against each filer's statutory deadline

**Date** 2026-11-07
**Status** Accepted

**Context.** Specification 1.1's secondary question begins with filing delay. Days from a
period's end to its filing is not a measure of delay on its own: a large accelerated filer
has 40 days to file a 10-Q and a filer with no listed equity has 45, and HSBC USA,
Santander Holdings USA and MUFG Americas, which file against debt alone, routinely file on
days a listed bank could not. The deadline depends on the filer's category under Rule
12b-2, which depends on its public float. The submissions endpoint does not publish the
category, but every 10-K tags its float as `dei:EntityPublicFloat`, and the company facts
endpoint carries it for all 51 members from 2008.

The tagged float is not clean. Debt-only registrants and companies before their listing,
Ally to 2013 and Synchrony in 2014, tag zero, which is correct: they have no float. Some
values are wrong: American Express's 2011 float is tagged as $61.7 million, and 10-Qs and
8-Ks repeat floats with stray zeros, Wells Fargo's in 2010 among them.

**Decision.** Each periodic report is judged against the deadline the rules set for it:

- the category is determined at each fiscal year end from the float its 10-K states, read
  from 10-K facts only, under Rule 12b-2's entry thresholds of $700 million and $75
  million and its exit thresholds of $560 million and $50 million, so a filer near a
  threshold does not change category every year;
- a zero float is non-accelerated;
- a 10-K takes the category determined at the end of its own year and a 10-Q the one
  determined at the last year end before it;
- the deadline is 60, 75 or 90 days for a 10-K and 40, 40 or 45 for a 10-Q, moved to the
  next business day off a weekend or federal holiday under Rule 0-3;
- a Form 12b-25 notice filed by the business day after the deadline extends it by 15 days
  for a 10-K and 5 for a 10-Q, and a report filed within the extension is
  `within_extension` rather than `late`, as Rule 12b-25(b) deems it timely.

Periods ending before 15 December 2008, when the last accelerated deadlines took effect,
are not judged. A report whose category cannot be determined is not judged either, and
says so, rather than being given a default category.

The rules live in `marketscope.filing_deadlines`, so the warehouse and the analysis judge
a filing the same way.

**Alternatives.** Measure delay against each filer's own history, as days beyond its
median. It needs no category, but it calls a filer that always files on day 39 punctual
and one that moves from day 30 to day 38 delayed, which is a change of habit rather than
a missed obligation. It is kept in view as a secondary measure. Take the category from the
listing alone. The ticker file describes listings today, so every filer that has since
exited would read as unlisted. Correct the mis-tagged floats by hand. American Express's
category is wrong for one year under the rule above, but the exit threshold keeps it
accelerated rather than non-accelerated, and its 2011 10-K was filed on day 55, inside
any category's deadline; a correction would change no verdict.

**Consequences.** A verdict can depend on the category: a 10-Q filed on day 43 is on time
for a non-accelerated filer and late for any other. Such verdicts are marked, so a
mis-tagged float that moves one can be found. Closures of EDGAR by executive order, such
as national days of mourning, are not business-day exceptions here, so a filing due on
one would be judged a day early.

---

## 0049 — Pre-register the filing behaviour analysis before computing it

**Date** 2026-11-08
**Status** Accepted

**Context.** Specification 1.1 asks whether filing delay, amendments, restatements and
late-filing notices carry early-warning information about subsequent fundamental
deterioration. Every one of those terms admits several definitions, and with a handful of
events a definition chosen after seeing the result could produce almost any answer. The
persistence analysis was fixed before it was computed for the same reason (0034).

What is known before computing: of 3,025 judged reports since 2009, 21 breach their
deadline; 89 reports were amended; 173 filings at 38 filers change a previously published
net income, total assets, equity or total deposits by 1 percent or more; 49 reports at 20
filers came a week or more later than the filer's own median. Only one member, SVB, failed,
so failure cannot be the outcome. No outcome has been computed.

**Decision.** The plan in specification 6.2: four signals, each dated by the filing that
publishes it; excess deposit growth over the following year as the outcome, with a failure
ranked worst; the probability that a signalled member-quarter fares worse than an
unsignalled one as the statistic, judged by a permutation test within calendar quarters at
10,000 permutations, with a bootstrap over members for the interval; seed 20261108.

Each choice in it, and what it rules out:

- **Deposit growth as deterioration.** The warehouse resolves total deposits for every
  member and quarter, and a run on deposits is the deterioration the spring of 2023 made
  concrete. Earnings, capital and credit quality are not resolved and would each need
  their own harmonisation. A bank can deteriorate without losing deposits, so the test is
  of one kind of deterioration.
- **Excess over the median member.** Deposits rose across the industry in 2020 and fell in
  2022 and 2023; growth against the cross-section removes the year a signal fell in.
- **Permutation within calendar quarters.** A test that shuffled signals across years would
  credit a signal with landing in a bad year for everyone.
- **A bootstrap over members.** CIT, Santander and a few others account for many of the
  events, so member-quarters are not independent, and an interval that resampled them
  would be too narrow.
- **A rank statistic.** A failed bank has no deposit balance at the end of the window; a
  rank lets it count as the worst outcome rather than be dropped.
- **Restatement at 1 percent of four headline figures.** Revisions of individual line items
  are mostly reclassification. The threshold was set by reading the count at 0.1, 1 and 5
  percent: 309, 173 and 83 filing events, so a different threshold changes the count but
  not the kind of event.

**Alternatives.** A logistic model of a deposit drawdown on the four signals with filer
controls. With at most a few hundred events and one failure it would be fitted to noise,
and a coefficient table invites a reading as a prediction, which specification 1.2 rules
out. A hazard model of failure: one failure. Delay measured in days past the statutory
deadline alone: 21 breaches, too few to test on their own, which is why delay against the
filer's own habit is a signal beside it.

**Consequences.** The result is computed once, on this plan. A null result is reported as
not shown, with the number of events it rests on, rather than as evidence that filing
behaviour carries nothing. The analysis reads the timeliness table, the revisions table
and the deposit balances already in the warehouse, and adds no source.

---

## 0050 — Report the filing behaviour result as shown, with the member interval beside it

**Date** 2026-11-10
**Status** Accepted

**Context.** The analysis of specification 6.2 was computed once, on the plan of 0049. The
statistic is 0.533 and the one-sided permutation p-value 0.026, so by the rule fixed in
advance the result is shown. The 95 percent interval from resampling members is 0.478 to
0.585 and includes 0.5. The two disagree because they answer different questions. The
permutation test asks whether signals land on weaker quarters more often than a random
assignment within the same calendar quarter would; it treats member-quarters as
exchangeable. The bootstrap asks how much the statistic moves when the members themselves
are redrawn, and with 45 signalled members, a few of them carrying many events, it moves a
great deal.

**Decision.** The result is reported as shown, as the plan says, and the member interval
is printed beside it everywhere the result appears, with a sentence saying it includes
0.5. The deadline-breach signal, whose own interval clears 0.5, is reported as the
signal that carries the result, without a claim of its own, as the plan requires of every
single signal.

**Alternatives.** Report the result as not shown because the interval includes 0.5. That
changes the decision rule after seeing the result, which is what pre-registration exists to
prevent; had the interval excluded 0.5 and the p-value missed, nobody would propose
calling it shown. Report the breach signal as the headline. It was named secondary in
advance, and among four secondary tests one clearing 0.05 is unremarkable.

**Consequences.** The site states the result as weak and shows both figures. The
methodology says that the cases the question was written about, SVB, PacWest and Discover,
cannot be scored, since none has a deposit balance at the end of its window. A future
version of the plan, if there is one, should name a test that respects clustering by
member as the primary one; this one did not, and the interval shows why it matters.

---

## 0051 — Leave `int_bank_universe` out of the warehouse

**Date** 2026-11-15
**Status** Accepted. Amends the layout of 0024.

**Context.** Specification 7.1 has listed `int_bank_universe` since version 1.0, written when
membership was to be decided in SQL from SIC codes. Decision 0015 moved membership to four
reported-behaviour rules and 0018 to a seed committed from `analysis/universe/build_universe.py`,
which applies them in Python against the frames endpoint and is rerun only deliberately.
Since then the universe has reached the warehouse as `raw.universe`, been joined to registrant
metadata in `stg_sec__submissions`, and been given its exits and acquisitions in `dim_bank`.
Nothing has needed a model between the last two.

**Decision.** `int_bank_universe` is not built and leaves the model layout. `dim_bank` is the
member dimension every mart joins to.

**Alternatives.** Build it as a pass-through so the layout matches the specification as
written: a model with no logic of its own is a second name for the same rows. Move the
membership rules into it: they need the frames endpoint across every filer, not the 51 the
warehouse holds, so they cannot run on the warehouse at all.

**Consequences.** The rules that decide membership stay outside dbt, in a script whose
output is reviewed when committed (0018). `dbt docs` shows the universe entering at
`raw.universe` and nowhere being recomputed.

---

## 0052 — Record dbt test results in the warehouse from a run hook

**Date** 2026-11-15
**Status** Accepted

**Context.** Specification 8's data health page shows test results, and Milestone 5 exits
when tests are green and coverage is published. dbt reports results to the console and to
`target/run_results.json`, which is overwritten by every invocation, so a build of one model
leaves a file that describes only that model's tests. The site reads only the committed
export (0044), which reads only the warehouse.

**Decision.** A macro, `record_test_results`, runs at the end of every dbt invocation and
replaces the rows of `dbt_test_results` for the tests that ran: name, status, severity,
failing rows, the models the test reads, and the invocation that produced it. Tests that did
not run keep their last row. The table is not a model, since a model is built during the run
and would always describe the run before.

**Alternatives.** Read `run_results.json` in the export: it describes the last invocation
only, so exporting after a partial build would publish a handful of tests as the whole
suite. A dbt package that records run artefacts, such as Elementary: it adds a schema of its
own tables and a dependency for one table's worth of information. `store_failures`: it keeps
the failing rows of each test, not the outcome of those that pass.

**Consequences.** The table survives `dbt build --full-refresh`, since dbt does not own it,
and a test that is deleted keeps its last row until the table is cleared; the export takes
only tests the current project defines. Run times are kept in the warehouse and not
published, since the export is committed later than the build and a time on the site would
date the build, not the page.

---

## 0053 — Close Milestone 5

**Date** 2026-11-24
**Status** Accepted

**Context.** Milestone 5 delivers the filing behaviour case study, the data health page, and
the dbt tests and documentation, and exits when tests are green and coverage is published.

- The filing behaviour study ran once on the plan of 0049: 0.533, one-sided p 0.026, with a
  member interval of 0.478 to 0.585 reported beside it (0050). Its page is built, and every
  bank page carries the filing history 0047 carried into this milestone.
- The data health page shows the outcome of every test, coverage by tier and year, each
  source's last load and the EDGAR coverage gap, each from a table the warehouse builds.
- A full `dbt build` runs 275 nodes: every test passes except the two warn-severity tests
  whose findings methodology section 10 carries. The sources carry freshness checks.
- Every model and column is described, a test requires it, and the documentation is
  published with the site.

**Decision.** Milestone 5 is closed. Carried, not finished:

- run-on-run change detection of row counts and tier coverage (specification 7.2), which
  needs a run to compare with and belongs to the scheduled refresh;
- the freshness checks, which nothing runs on a schedule and which today report the SEC load
  of 9 September as stale;
- the three most serious deadline breaches, which the filing behaviour outcome cannot score
  (methodology 6.2).

**Alternatives.** Hold the milestone until the freshness checks pass. They fail because the
data has not been reloaded since September, which the refresh of Milestone 6 exists to do;
reloading by hand to pass them would make the milestone's exit say something about a run
that nothing repeats.

**Consequences.** Milestone 6 can start: the scheduled refresh, the methodology page on the
site, and the README. The refresh has to rebuild without the FFIEC archives, which are
downloaded by hand (0038), and that is its first problem.

---

## 0054 — Commit the Call Report items the warehouse reads

**Date** 2026-11-24
**Status** Accepted. Amends 0038 and 0044.

**Context.** Milestone 6 exits when an unattended refresh runs green. A refresh rebuilds the
warehouse from its sources, and one source cannot be fetched: the FFIEC's bulk Call Report
archives, downloaded by hand because the FFIEC's site serves them through an interactive
form (0038). Without them `stg_ffiec__deposit_balances` is empty, the averaging error of
methodology 7.6 is unmeasured, and the tests that hold it fail. The archives carry every
Call Report filer, about 961,000 rows of the items the warehouse keeps, and are hundreds of
megabytes. The warehouse reads the 111 institutions of the pinned regulatory groups: 19,936
rows, 69 kilobytes as Parquet.

**Decision.** `data/ffiec/call_items.parquet` holds the Call Report items of every
institution BankFind returns for the regulatory groups, in key order, and is committed. The
pipeline writes it whenever it reads the archives, and loads it when the archives are
absent. With neither it fails, as before.

**Alternatives.** Leave the averaging error out of an unattended refresh: the refresh would
then publish a warehouse whose validation differs from the one the methodology reports.
Script the download: the FFIEC's form-driven download is not a documented interface, and a
refresh that breaks when the form changes is worse than one that reads a reviewed file.
Commit the archives: hundreds of megabytes for a 69 kilobyte subset.

**Consequences.** A warehouse built from the extract matches one built from the archives in
every table but the pipeline status, which records the smaller load. Checked on the current
build: 22 tables compared, the same rows in each. The quarters the averaging error covers
change only when someone downloads more archives and reruns the pipeline, which rewrites the
extract in the same commit as the result it changes. Raw rows for institutions outside the
groups are no longer reproducible from the repository, and nothing reads them.

---

## 0055 — Refresh weekly into a pull request, and refuse an export that shrinks

**Date** 2026-11-25
**Status** Accepted. Amends 0044.

**Context.** Specification 7 schedules a weekly refresh on GitHub Actions, and Milestone 6
exits when it runs green unattended. The site publishes only what is committed to
`data/site/` (0044), so a refresh that changes a figure changes the repository. Specification
7.2 also asks for row-count and tier-coverage change detection between runs, which decision
0053 carried here. A refresh can go wrong without failing: an SEC request that times out is
retried and then skipped, and a filer that loads half its facts resolves fewer quarters
rather than none.

**Decision.** A workflow runs every Monday. It loads every source, the FFIEC items from the
committed extract (0054), builds the warehouse with `dbt build`, runs `dbt source freshness`,
and exports the site's tables to a staging directory. The new export is compared with the
committed one, and is refused if any table loses more than 2 percent of its rows, a table
disappears, or the tier 1 share of bank-quarters falls by more than 2 points. An accepted
export that differs from the committed one is opened as a pull request with the comparison
in its description, rather than pushed to `main`. A refused one fails the run.

**Alternatives.** Push to `main` directly: the site would then publish figures nobody
reviewed, and 0044 made a change of published figure a reviewable commit for that reason.
Compare against the previous run's warehouse: no warehouse persists between runs, and the
committed export is the record of what was last published, which is what a reader would
see change. Refuse any loss of rows: a filer's restatement can merge two periods or retire
a fact, and a small loss is ordinary; two percent is about a filer's worth of quarters in
the panel.

**Consequences.** A pull request opened by the workflow's own token does not trigger the CI
or site workflows on it, so the checks run when it is merged rather than before; a person
reviewing it sees the comparison but not a fresh test run. The SEC user agent and FRED key
are repository secrets. The study's results are computed on the cycles of 2015 to 2023 and
do not move with a new quarter; what a refresh changes is the latest quarters on the bank
pages, the filing history, and any figure a restatement touches.

---

## 0056 — Record Milestone 6 as built and hold it open for its first unattended run

**Date** 2026-12-04
**Status** Accepted

**Context.** Milestone 6 delivers the methodology, the README and the scheduled refresh, and
exits when an unattended refresh runs green. Each deliverable is built:

- the methodology is current through section 12 and is a page of the site, with the
  decision log beside it and every citation linked;
- the README states both results, the layout and how to reproduce and refresh;
- `python -m marketscope.refresh` loads, builds, checks freshness, exports and compares
  (0055), and `.github/workflows/refresh.yml` runs it every Monday and proposes a changed
  export as a pull request;
- the FFIEC items a rebuild needs are committed (0054), and a warehouse built from them
  matches one built from the archives.

The refresh has run locally end to end with the load stubbed, and with `--skip-load` and
`--skip-freshness` on the current warehouse; both left the committed export unchanged. It
has not run on GitHub. It needs the repository secrets for the SEC user agent and the FRED
key and the setting that lets Actions open pull requests, and its first run will be the
first load since 9 September, so the first comparison will be against an export eleven
weeks old.

**Decision.** Milestone 6 is recorded as built, not passed. It passes on the first scheduled
or manually dispatched run that ends green, whether it opens a pull request or finds nothing
changed. A run that fails is diagnosed and recorded here before the milestone closes.

**Alternatives.** Record it as passed on the local runs. The exit condition is an unattended
run, and a run on a workstation with the load stubbed is neither unattended nor a test of
the load. Hold back the whole milestone until the run: the methodology and README are
finished work, and nothing about them depends on the run.

**Consequences.** The first run's comparison is likely to show new quarters in the panel
and the filing record, since two quarters' 10-Qs have been filed since the last load, and it
may refuse an export if a restatement has moved the tier mix by more than two points; if it
does, the refusal is the change detection working and is read before the threshold is
questioned.

---

## 0057 — Close the filing behaviour sample at the data the plan was fixed on

**Date** 2026-12-06
**Status** Accepted. Amends 0049.

**Context.** The plan of 0049 runs the sample "to the last quarter whose window closes inside
the data", and says the result is computed once. Those two statements came apart on the
first scheduled refresh. Its load reaches 2026Q3, so one more quarter's windows close and
the sample gained a member-quarter: the primary result's p-value moved from 0.026 to 0.028,
and each later load would move it again. The README, the methodology and decision 0050
report 0.026, and the site would have shown a different figure from them.

**Decision.** The sample closes at 2026Q2, the last quarter end the warehouse held when the
plan was fixed, as `OUTCOMES_TO` in the filing behaviour library. A later load adds signals
after it, which `mart_filing_signal` lists unscored, and cannot change the result. A load
that ends before 2026Q2 is refused, since it could not compute the plan at all.

**Alternatives.** Let the result update with each load, as a live figure: a pre-registered
test recomputed on a growing sample is a sequence of tests, and the first to cross a bar
could be reported. Re-register the plan each year on the data then held: possible later, as
a new plan with its own entry, not as a silent extension of this one.

**Consequences.** The result is the one reported on 9 November, and stays so. Restatements
of deposit balances inside the window could still move it, as they would move any figure
the warehouse computes; the refresh's comparison would show the change. Filings and signals
after 2026Q2 appear on the bank pages and in the signal list without entering the result.

---

## 0058 — Test the documented figures against the export they were read from

**Date** 2026-12-06
**Status** Accepted. Amends 0046.

**Context.** The site's tests held its figures to the committed export: 5,760 filings, 300
signals, 1,948 bank-quarters compared with Call Reports, the methodology's coverage counts.
The first scheduled refresh replaced that export with a later load, and seven tests failed
on it, so merging the refresh would have stopped the site's deploy. Not all of the change
was new quarters. Two bank-quarters before 2026Q2 resolved for the first time, Santander
restated three quarters by a fraction of a basis point, and the FDIC revised one 2022Q4 Call
Report. Restatement is what the data does, so no cut-off date keeps a load's figures fixed.

**Decision.** A copy of the export the methodology and README figures were read from, the
load of 9 September 2026, is kept under `site/src/data/fixtures/as-written/`, about 300
kilobytes. Tests that hold the site to a documented figure read that copy. The committed
export, which each refresh replaces, is tested for what must hold of any load: every table
decodes against its spec, the site builds from it, and the coverage table reconciles with
the fact table tier by tier. When the documents are revised to a later load, the copy is
replaced in the same commit.

**Alternatives.** Update the pinned figures in each refresh's pull request: the refresh is
unattended, and figures rewritten by the job that produced them test nothing. Drop the
pinned tests: they caught the port from Evidence computing a figure differently (0046), and
would catch a page that miscomputes one. Pin to a date cut-off: restatements reach back
past any date.

**Consequences.** The documents and the site can now disagree, by design, wherever a later
load restated a figure; the methodology states the load its figures come from. The copy
duplicates the export once in the repository.

---

## 0059 — Close Milestone 6

**Date** 2026-12-06
**Status** Accepted

**Context.** Decision 0056 held Milestone 6 open until the refresh ran green unattended on
GitHub. It has now run three times from `main`, each loading every source, building the
warehouse, passing the freshness checks and opening a pull request whose comparison
accepted the new export: 40 bank-quarters and 39 filings added, no table smaller, the tier
1 share unchanged at 73.6 percent. The first run also found two faults the local runs could
not: the filing behaviour result moved with the load, fixed by closing its sample (0057),
and the site's tests pinned one load's figures, so merging a refresh would have stopped the
deploy, fixed by testing documented figures against the export they came from (0058). CI
failed once on a newer pandas type stub and was fixed the same day.

**Decision.** Milestone 6 is closed, and with it the project's milestone plan. The
refresh's pull requests are reviewed and merged by hand, as 0055 intends.

**Alternatives.** Wait for the first scheduled Monday run rather than a dispatched one. The
workflow and its inputs are the same either way; 0056 named both.

**Consequences.** On the third run's export the persistence result is unchanged and the
filing behaviour result is 0.533 with a p-value of 0.027, against 0.026 as reported, because
one quarter inside the closed sample gained a deposit balance in the new load. The
documents report the load of 9 September and the site the latest merged load; where they
differ, a restatement is the reason. Carried: the averaging error at 11 groups, the
unexplained deviators, and the breaches the filing outcome cannot score, as methodology
sections 6, 8 and 10 describe.

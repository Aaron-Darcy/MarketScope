# MarketScope

Deposit repricing analytics for US bank holding companies, built from primary SEC EDGAR
filings and Federal Reserve data.

**Research question**

> Does deposit repricing behaviour observed during one monetary-tightening cycle help
> explain cross-bank funding-cost pressure during the next?

Banks do not pass policy rate changes through to depositors at the same speed. The rate at
which a bank's funding cost follows the federal funds rate — its deposit beta — is a
central determinant of net interest margin, and it varies widely with funding mix. This
project measures deposit beta for US bank holding companies directly from XBRL filing
data, calibrates it over the 2015–2019 tightening cycle, and tests whether the resulting
cross-bank ordering holds during the far faster 2022–2023 cycle.

**Status: every milestone built; the last awaits its first unattended run.** The site is
live at <https://aaron-darcy.github.io/MarketScope/>: an overview, a bank explorer with each
bank's cost of deposits and filing history, the cross-bank comparison, the persistence and
filing behaviour case studies, a data health page, the methodology and the decision log,
with the dbt documentation beside them. Every figure is read from the warehouse through a
committed export. Cost of deposits is resolved for 3,066 bank-quarters across the largest
fifty deposit-taking US filers and one pinned terminal filer, each at a stated
comparability tier, and every member has a tiered beta in both study cycles, with a flag
where a material acquisition changed the deposit base inside the cycle. Every revision to a
published value is recorded, and so is every merger, exit and failure, each citing the
filing that reports it. A weekly refresh is written and tested locally; Milestone 6 closes
on its first green run on GitHub (decision 0056). The data were last loaded on 9 September
2026.

**Headline result, pre-registered before it was computed:** across the 22 filers that meet
the sample rules, the Spearman correlation between calibration-cycle and test-cycle deposit
betas is **+0.59** (one-sided permutation p = 0.002; 95 percent bootstrap interval 0.15 to
0.84). Banks that repriced deposits faster than their peers in 2015–2019 tended to do so
again in 2022–2023, most clearly at the fast end, where five of the six fastest repricers
stayed among the six fastest. All four pre-registered robustness variants agree, at 0.53 to
0.63.

**Filing behaviour, the secondary question, also pre-registered:** a quarter in which a
bank files late, amends a report or restates a headline figure is followed by weaker deposit
growth than one without slightly more often than chance would have it, 0.533 against 0.5
(one-sided p = 0.026). Resampling banks rather than bank-quarters gives an interval of 0.48
to 0.58, which takes in 0.5, so the result is reported as shown and weak. Missed deadlines
carry most of it. See [docs/methodology.md](docs/methodology.md) section 6.2.

**Validated against regulatory filings.** At tier 1 the XBRL cost of deposits agrees with
the figure computed from the same banks' Call Reports to a median of 1.1 basis points, and
within 10 in 87 percent of 1,948 bank-quarters. Recomputed entirely on Call Report figures,
the headline correlation is +0.60, so the persistence belongs to the banks rather than to
how their filings are tagged. Adding SVB, and First Republic and Signature recovered from
their Call Reports, raises it to +0.64 across 25 filers: leaving out the failed banks, as an
EDGAR-only sample must, slightly understates it. The four filers that disagree with their
Call Reports by more than 10 basis points are traced to a cause each: consolidation scope at
Capital One, American Express and Morgan Stanley, and at Citigroup deposit insurance
assessments booked as deposit interest until 2021, which moves the headline by 0.01 when
removed. Endpoint averaging, used because no filer tags an average deposit balance, is
measured against the Call Reports' own quarterly averages: it moves the cost of deposits by
0.6 basis points at the median, and restated on reported averages the headline correlation
is +0.62. See [docs/methodology.md](docs/methodology.md) sections 6.1 and 7 and
[docs/specification.md](docs/specification.md).

---

## Why the measurement is non-trivial

The two cycles differ in both size and pace — roughly 225bp over 36 months against
roughly 525bp over 16 months — so absolute beta levels are not expected to transfer
between them. The testable claim concerns relative ordering, which is why rank persistence
rather than regression fit is the primary reported result.

Constructing a comparable cost-of-deposits series from XBRL is itself the substantive
work:

- **Concept availability varies by filer.** Deposit interest expense may be tagged as a
  single concept, decomposed into time, savings, money-market and NOW components, or
  bundled with short-term borrowings.
- **Numerator and denominator must correspond.** Interest expense on interest-bearing
  deposits divided by total deposits is not the same measure as one divided by average
  interest-bearing deposits. Metrics are therefore assigned a comparability tier and never
  silently mixed.
- **Average balances are untagged.** No filer tags one, so every denominator averages two
  quarter ends and the row is marked accordingly. The error this introduces is measured
  against Call Report averages rather than assumed small.
- **Fourth-quarter flows usually have to be derived** as the fiscal year less the first
  three quarters, since most filers do not file a fourth 10-Q.
- **Failed banks stop filing.** Silicon Valley Bank leaves the data after 2022 and PacWest
  after 2023Q3. A pipeline that quietly drops them produces a survivorship-biased answer
  that understates the effect being measured, so terminal filers are retained and every
  headline result is reported both with and without them.
- **Some banks never file at all.** First Republic and Signature registered no securities,
  so they have no 10-K and no XBRL in EDGAR — measured at 3 of the largest 50 US depository
  groups, alongside 7 more that are US arms of foreign banking organisations. The gap is
  sized against FDIC data rather than assumed.
- **Industry codes do not identify banks.** Screening EDGAR on bank SIC codes loses Goldman
  Sachs, Morgan Stanley and Charles Schwab, which carry broker-dealer codes. Membership is
  decided by what a filer reports instead.
- **A tag does not guarantee its scope.** Santander, Raymond James and Flagstar tag a single
  deposit line under the concept meant for the whole interest-bearing base, and BNY Mellon's
  10-K uses the concept its 10-Qs use for total deposit expense for domestic offices alone.
  Every implausible beta the first build produced traced to one of these. Bases are now
  reconciled to total deposits, and a fourth quarter a filing reports is preferred to one
  derived from the year.
- **The most recent filing is not always the same bank.** After Columbia Banking's 2023
  reverse merger, its filings report Umpqua's history as Columbia's own. Every change of
  published value is kept, every merger is recorded from the filing that reports it, and a
  beta whose cycle spans a material acquisition is shown separately.

Derived figures are cross-checked against FFIEC and FDIC regulatory filings, which carry
the same concepts in standardised form, so the accuracy of the tag mapping can be stated
as a measured error rate rather than asserted.

---

## Data sources

| Source | Use | Licence |
|---|---|---|
| SEC EDGAR XBRL company facts | Deposit balances, interest expense, fundamentals | Public domain |
| SEC EDGAR submissions | Filing history, form type, filing dates | Public domain |
| FRED | Federal funds rate, Treasury yields | Free, key required |
| FFIEC / FDIC | Independent validation of derived metrics | Public domain |

No paid or redistribution-restricted market data is used.

---

## Repository layout

```
src/marketscope/       ingestion clients, the metric, the analyses' rules, export, refresh
analysis/feasibility/  Milestone 0 profiling and validation
analysis/universe/     universe construction and EDGAR coverage audit
analysis/milestone2/   panel, tiers, revisions and entity events
analysis/milestone3/   persistence result and regulatory validation
analysis/milestone5/   filing behaviour result
data/seeds/            the committed universe
data/ffiec/            the Call Report items the warehouse reads, extracted from the archives
data/site/             the tables the site reads, exported from the warehouse
transform/dbt/         warehouse models, tests and documentation
site/                  static React site
docs/                  specification, methodology, decision record, changelog
tests/
```

---

## Running locally

Requires Python 3.11 or later.

```
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
copy .env.example .env
```

Set `MARKETSCOPE_SEC_USER_AGENT` in `.env` to a string containing real contact details.
The SEC rejects requests without one and limits callers to ten requests per second; both
constraints are enforced in `marketscope.ingestion.http`.

Load the committed universe, its filings, the rate series and the Call Report deposit
figures used for validation into DuckDB. The FFIEC's bulk Call Report archives, which
measure the averaging error, cannot be fetched by the pipeline and are read from
`data/raw/ffiec/` once downloaded by hand; methodology section 1.1 lists the quarters.
Without them the pipeline loads the committed extract of the items the warehouse reads,
`data/ffiec/call_items.parquet`, which it rewrites whenever it reads the archives:

```
python -m marketscope.pipeline
cd transform/dbt && dbt build
```

The universe itself is committed to `data/seeds/universe.csv` and ingestion reads it, so a
load covers a fixed set of filers. Rebuilding it is a separate, deliberate act:

```
python analysis/universe/build_universe.py --check       # fail if the build has drifted
python analysis/universe/build_universe.py --write-seed  # adopt the new membership
```

Size what EDGAR cannot reach, against FDIC data:

```
python analysis/universe/reference_audit.py
```

The site builds from an export of the tables it reads, committed under `data/site/`, not
from the warehouse. Refresh it after a build whose results should reach the site:

```
python -m marketscope.site_data
```

The site is a static React application that reads the export in the browser (decision
0046). It needs Node 22.12 or later; CI builds it on Node 26:

```
cd site
npm ci
npm run dev        # http://localhost:5173/MarketScope/
npm run check      # types, lint, formatting and tests
npm run build      # static files in site/build
```

`.github/workflows/site.yml` builds it on every change to `site/` or `data/site/` and
deploys `main` to GitHub Pages, which has to be enabled once in the repository's settings
with GitHub Actions as the source.

Responses are cached under `data/cache`, so repeated runs during development do not
re-request from the SEC.

The whole refresh, from load to a compared export, is one command (decision 0055). It
replaces `data/site/` only if the new export loses no table, no table loses more than 2
percent of its rows, and the tier 1 share of bank-quarters falls by no more than two
points:

```
python -m marketscope.refresh --summary refresh.md
```

After a change to the models, `--skip-load` rebuilds and compares from the warehouse as it
stands, and `--skip-freshness` lets an old load through. The scheduled run uses neither.

`.github/workflows/refresh.yml` runs it every Monday and opens a pull request when the
export changes. It needs two repository secrets, `MARKETSCOPE_SEC_USER_AGENT` and
`MARKETSCOPE_FRED_API_KEY`, and the repository setting that allows GitHub Actions to
create pull requests.

Checks:

```
ruff check .
mypy
pytest
```

---

## Documentation

- [docs/specification.md](docs/specification.md) — scope, metric definition, milestones,
  gate criteria
- [docs/decisions.md](docs/decisions.md) — decision record, also published on the site
  as a searchable [decision log](https://aaron-darcy.github.io/MarketScope/decisions)
- [docs/methodology.md](docs/methodology.md) — how each figure is produced, the data
  problems behind it, and what is not yet handled, also the site's
  [methodology page](https://aaron-darcy.github.io/MarketScope/methodology)
- [docs/changelog.md](docs/changelog.md) — change history
- The [warehouse documentation](https://aaron-darcy.github.io/MarketScope/dbt/) generated
  by dbt, with every model and column described

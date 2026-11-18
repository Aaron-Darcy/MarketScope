import { nullable, required, type RowOf, type TableSpec } from './schema';

// Only the columns the site reads are declared. Nullability follows the dbt models: a column
// declared required that arrives null is a change upstream the pages were not written for.

export const dimBank = {
  cik: required('integer'),
  registrant_name: required('string'),
  rank: nullable('integer'),
  pinned_reason: nullable('string'),
  sic_description: required('string'),
  last_filed_period: required('date'),
  exit_type: nullable('string'),
  exit_date: nullable('date'),
  exit_counterparty: nullable('string'),
} satisfies TableSpec;

export const dimRateCycle = {
  cycle_key: required('integer'),
  cycle_name: nullable('string'),
  start_quarter: required('date'),
  end_quarter: required('date'),
  start_rate_fraction: required('number'),
  end_rate_fraction: required('number'),
  months: required('integer'),
} satisfies TableSpec;

export const bankEntityEvents = {
  cik: required('integer'),
  event_date: required('date'),
  event_type: required('string'),
  counterparty: nullable('string'),
  deposit_step: nullable('number'),
  material: nullable('boolean'),
  evidence_accession: required('string'),
  evidence_form: required('string'),
} satisfies TableSpec;

export const fctBankQuarter = {
  cik: required('integer'),
  quarter_end: required('date'),
  cost_of_deposits: nullable('number'),
  metric_tier: nullable('string'),
  interest_bearing_deposits: nullable('number'),
  noninterest_bearing_deposits: nullable('number'),
  policy_rate_fraction: nullable('number'),
  regulatory_cost_of_deposits: nullable('number'),
} satisfies TableSpec;

export const fctDepositBeta = {
  cik: required('integer'),
  cycle_name: required('string'),
  start_quarter: required('date'),
  measured_end_quarter: required('date'),
  partial_cycle: required('boolean'),
  metric_tier: nullable('string'),
  tier_changes_in_cycle: required('boolean'),
  start_cost_of_deposits: nullable('number'),
  end_cost_of_deposits: nullable('number'),
  start_rate_fraction: required('number'),
  end_rate_fraction: required('number'),
  deposit_beta: nullable('number'),
  material_event_in_cycle: required('boolean'),
} satisfies TableSpec;

export const martBankOverview = {
  cik: required('integer'),
  rank: nullable('integer'),
  exit_type: nullable('string'),
  exit_date: nullable('date'),
  first_cost_quarter: required('date'),
  last_cost_quarter: required('date'),
  cost_quarters: required('integer'),
  tier_1_share: required('number'),
  calibration_beta: nullable('number'),
  test_beta: nullable('number'),
  median_regulatory_gap_bp: nullable('number'),
} satisfies TableSpec;

export const martCrossBankComparison = {
  cik: required('integer'),
  calibration_beta: nullable('number'),
  test_beta: nullable('number'),
  calibration_tier: nullable('string'),
  test_tier: nullable('string'),
  in_headline: required('boolean'),
  in_r1: required('boolean'),
  in_r2: required('boolean'),
  in_r3: required('boolean'),
  in_r4: required('boolean'),
  calibration_rank: nullable('number'),
  test_rank: nullable('number'),
  calibration_quartile: nullable('integer'),
  test_quartile: nullable('integer'),
  quartile_shift: nullable('integer'),
  material_deviator: nullable('boolean'),
} satisfies TableSpec;

export const martPersistenceResult = {
  sample: required('string'),
  description: required('string'),
  filers: required('integer'),
  spearman: required('number'),
  p_value: required('number'),
  interval_low: required('number'),
  interval_high: required('number'),
  supported: required('boolean'),
} satisfies TableSpec;

export const martRecoveredBeta = {
  bank: required('string'),
  calibration_beta: required('number'),
  test_beta: required('number'),
  test_end: required('date'),
} satisfies TableSpec;

export const fctFiling = {
  cik: required('integer'),
  report_type: required('string'),
  period_end: required('date'),
  accession_number: nullable('string'),
  filing_date: nullable('date'),
  days_after_period: nullable('integer'),
  filer_category: nullable('string'),
  deadline: nullable('date'),
  verdict: nullable('string'),
  days_past_deadline: nullable('integer'),
  notice_filing_date: nullable('date'),
  amendments: required('integer'),
  first_amendment_date: nullable('date'),
  unjudged_reason: nullable('string'),
  is_last_report: required('boolean'),
} satisfies TableSpec;

export const martFilingBehaviour = {
  sample: required('string'),
  description: required('string'),
  member_quarters: required('integer'),
  signalled: required('integer'),
  members_signalled: required('integer'),
  statistic: required('number'),
  p_value: required('number'),
  interval_low: required('number'),
  interval_high: required('number'),
  shown: required('boolean'),
} satisfies TableSpec;

export const martFilingSignal = {
  cik: required('integer'),
  signal: required('string'),
  dated: required('date'),
  quarter: required('date'),
  detail: required('string'),
  excess_deposit_growth: nullable('number'),
  failed_in_window: required('boolean'),
  scored: required('boolean'),
} satisfies TableSpec;

export const martDataQuality = {
  calendar_year: required('integer'),
  metric_tier: required('string'),
  bank_quarters: required('integer'),
  banks: required('integer'),
} satisfies TableSpec;

export const martPipelineStatus = {
  source: required('string'),
  description: required('string'),
  loaded_on: required('date'),
  rows: required('integer'),
  first_data: nullable('date'),
  latest_data: nullable('date'),
  lag_at_load_days: nullable('integer'),
} satisfies TableSpec;

export const martEdgarCoverage = {
  rank: required('integer'),
  institution: required('string'),
  insured_deposits: required('number'),
  coverage: required('string'),
  note: nullable('string'),
} satisfies TableSpec;

export const dbtTestResults = {
  test_name: required('string'),
  status: required('string'),
  severity: required('string'),
  failures: nullable('integer'),
  models: required('string'),
  message: nullable('string'),
} satisfies TableSpec;

export const TABLES = {
  dim_bank: dimBank,
  dim_rate_cycle: dimRateCycle,
  bank_entity_events: bankEntityEvents,
  fct_bank_quarter: fctBankQuarter,
  fct_deposit_beta: fctDepositBeta,
  mart_bank_overview: martBankOverview,
  mart_cross_bank_comparison: martCrossBankComparison,
  mart_persistence_result: martPersistenceResult,
  mart_recovered_beta: martRecoveredBeta,
  fct_filing: fctFiling,
  mart_filing_behaviour: martFilingBehaviour,
  mart_filing_signal: martFilingSignal,
  mart_data_quality: martDataQuality,
  mart_pipeline_status: martPipelineStatus,
  mart_edgar_coverage: martEdgarCoverage,
  dbt_test_results: dbtTestResults,
} as const;

export type TableName = keyof typeof TABLES;

export type Tables = { readonly [T in TableName]: readonly RowOf<(typeof TABLES)[T]>[] };

export type BankRow = RowOf<typeof dimBank>;
export type CycleRow = RowOf<typeof dimRateCycle>;
export type EventRow = RowOf<typeof bankEntityEvents>;
export type QuarterRow = RowOf<typeof fctBankQuarter>;
export type BetaRow = RowOf<typeof fctDepositBeta>;
export type OverviewRow = RowOf<typeof martBankOverview>;
export type ComparisonRow = RowOf<typeof martCrossBankComparison>;
export type ResultRow = RowOf<typeof martPersistenceResult>;
export type RecoveredRow = RowOf<typeof martRecoveredBeta>;
export type FilingRow = RowOf<typeof fctFiling>;
export type FilingResultRow = RowOf<typeof martFilingBehaviour>;
export type SignalRow = RowOf<typeof martFilingSignal>;
export type CoverageRow = RowOf<typeof martDataQuality>;
export type SourceRow = RowOf<typeof martPipelineStatus>;
export type ReachRow = RowOf<typeof martEdgarCoverage>;
export type TestRow = RowOf<typeof dbtTestResults>;

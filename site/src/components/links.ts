export const REPOSITORY = 'https://github.com/Aaron-Darcy/MarketScope';

/** The route of the methodology page, which renders docs/methodology.md. */
export const METHODOLOGY = '/methodology';

/** The generated dbt documentation, built beside the site by its workflow. */
export const WAREHOUSE_DOCS = `${import.meta.env.BASE_URL}dbt/`;

export function filingUrl(cik: number, accession: string): string {
  return `https://www.sec.gov/Archives/edgar/data/${String(cik)}/${accession.replaceAll('-', '')}/`;
}

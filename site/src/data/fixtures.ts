import { readFile } from 'node:fs/promises';

import { readTables } from './parquet';
import type { Tables } from './tables';

/**
 * `committed` is the export in data/site/, which each refresh replaces. `as-written` is a
 * copy of the export the methodology and README figures were read from, the load of 9
 * September 2026, kept so tests can hold the site to those figures after a refresh has
 * added quarters or a filer has restated one (decision 0058).
 */
export type Export = 'committed' | 'as-written';

const DIRECTORIES: Readonly<Record<Export, string>> = {
  committed: '../../../data/site/',
  'as-written': './fixtures/as-written/',
};

export async function readExport(which: Export): Promise<Tables> {
  return readTables(async (table) => {
    const bytes = await readFile(new URL(`${DIRECTORIES[which]}${table}.parquet`, import.meta.url));
    return bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
  });
}

import { readFile } from 'node:fs/promises';

import { describe, expect, it } from 'vitest';

import { renderDocument, slug } from './document';

describe('slug', () => {
  it('derives the anchor GitHub gives a heading', () => {
    expect(slug('6.2 Filing behaviour')).toBe('62-filing-behaviour');
    expect(slug('10. Open data quality findings')).toBe('10-open-data-quality-findings');
    expect(slug('Gate criterion G4: failed')).toBe('gate-criterion-g4-failed');
    expect(slug('Endpoint averaging against Call Report averages')).toBe(
      'endpoint-averaging-against-call-report-averages',
    );
  });
});

describe('renderDocument', () => {
  it('anchors every heading and numbers a repeated one', () => {
    const { html, headings } = renderDocument('## Result\n\ntext\n\n## Result\n');
    expect(headings.map((h) => h.id)).toEqual(['result', 'result-1']);
    expect(html).toContain('<h2 id="result-1">Result</h2>');
  });

  it('wraps a table so it scrolls within the page', () => {
    const { html } = renderDocument('| a | b |\n|---|---|\n| 1 | 2 |\n');
    expect(html).toMatch(/^<div class="table-scroll"><table>[\s\S]*<\/table><\/div>/);
  });

  it('gives the methodology the anchors the site links to', async () => {
    const markdown = await readFile(
      new URL('../../../docs/methodology.md', import.meta.url),
      'utf-8',
    );
    const ids = renderDocument(markdown).headings.map((h) => h.id);
    expect(ids).toEqual(
      expect.arrayContaining([
        '62-filing-behaviour',
        '10-open-data-quality-findings',
        '7-validation-completed-so-far',
        '12-pipeline-health',
      ]),
    );
  });
});

import { readFile } from 'node:fs/promises';

import { describe, expect, it } from 'vitest';

import { decisionEntries, linkDecisions, renderDocument, slug } from './document';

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

describe('decisionEntries', () => {
  it('splits the record into its numbered entries in order', async () => {
    const markdown = await readFile(
      new URL('../../../docs/decisions.md', import.meta.url),
      'utf-8',
    );
    const entries = decisionEntries(markdown);
    expect(entries[0]?.number).toBe('0001');
    expect(entries.map((e) => Number(e.number))).toEqual(entries.map((_, i) => i + 1));
    const superseded = entries.find((e) => e.number === '0046');
    expect(superseded?.status).toBe('Accepted. Supersedes 0045.');
    expect(superseded?.id).toBe(
      '0046--replace-evidence-with-a-react-site-that-reads-the-export-in-the-browser',
    );
    expect(superseded?.html).not.toContain('Status');
  });

  it('refuses an entry without its date and status', () => {
    const record = ['## 0001 — A choice', '', 'No header.', ''].join('\n');
    expect(() => decisionEntries(record)).toThrow('decision 0001 has no date or status');
  });
});

describe('linkDecisions', () => {
  const href = (n: string) => `/decisions#${n}`;

  it('links a decision however it is cited', () => {
    expect(
      linkDecisions('<p>as before (0044), decision 0049 and decisions 0038 and 0039.</p>', href),
    ).toBe(
      '<p>as before (<a href="/decisions#0044">0044</a>), decision <a href="/decisions#0049">0049</a> and decisions <a href="/decisions#0038">0038</a> and <a href="/decisions#0039">0039</a>.</p>',
    );
  });

  it('leaves figures, years, code and existing links alone', () => {
    const html = '<p>a cost of 0.0016 in 2015, <code>(0044)</code> and <a href="x">(0044)</a></p>';
    expect(linkDecisions(html, href)).toBe(html);
  });
});

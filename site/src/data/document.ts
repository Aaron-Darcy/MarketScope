import { Marked, type Tokens } from 'marked';

export interface Heading {
  readonly depth: number;
  readonly text: string;
  readonly id: string;
}

// A decision cited as "(0044)", "decision 0044", "decisions 0038 and 0039" or "0034, 0042".
// Four digits beginning 00 after one of those, so a year or a figure such as 0.0016 is not
// taken for a decision.
const CITATION = /(?<=\(|decisions? |, | and )(00\d\d)(?=[),.;: ]|$)/g;

/**
 * Link every decision cited in the text of rendered HTML, leaving code, existing links and
 * the markup itself alone.
 */
export function linkDecisions(html: string, href: (number: string) => string): string {
  let shielded = 0;
  return html
    .split(/(<[^>]+>)/)
    .map((part) => {
      if (part.startsWith('<')) {
        if (/^<(code|pre|a)[\s>]/.test(part)) shielded += 1;
        else if (/^<\/(code|pre|a)>/.test(part)) shielded -= 1;
        return part;
      }
      return shielded > 0
        ? part
        : part.replace(CITATION, (number) => `<a href="${href(number)}">${number}</a>`);
    })
    .join('');
}

export interface RenderedDocument {
  readonly html: string;
  readonly headings: readonly Heading[];
}

/**
 * A heading's anchor as GitHub derives it, so a link written against the document on GitHub,
 * such as `#62-filing-behaviour`, finds the same heading here.
 */
export function slug(text: string): string {
  return text
    .toLowerCase()
    .trim()
    .replace(/[^\p{L}\p{N}\s_-]/gu, '')
    .replace(/\s/g, '-');
}

/**
 * Render one of the repository's Markdown documents with an anchor on every heading.
 *
 * The documents are committed with the code, not supplied by readers, so their HTML is
 * rendered as written. Tables are wrapped so a wide one scrolls inside the page rather than
 * widening it.
 */
export function renderDocument(markdown: string): RenderedDocument {
  const headings: Heading[] = [];
  const seen = new Map<string, number>();
  const marked = new Marked({
    renderer: {
      heading({ tokens, depth }: Tokens.Heading): string {
        const text = tokens.map((token) => token.raw).join('');
        const base = slug(text);
        const repeat = seen.get(base) ?? 0;
        seen.set(base, repeat + 1);
        const id = repeat === 0 ? base : `${base}-${String(repeat)}`;
        headings.push({ depth, text, id });
        return `<h${String(depth)} id="${id}">${this.parser.parseInline(tokens)}</h${String(depth)}>\n`;
      },
    },
  });
  const html = marked
    .parse(markdown, { async: false })
    .replaceAll('<table>', '<div class="table-scroll"><table>')
    .replaceAll('</table>', '</table></div>');
  return { html, headings };
}

export interface Decision {
  readonly number: string;
  readonly title: string;
  readonly id: string;
  readonly date: string;
  readonly status: string;
  readonly html: string;
  /** The entry's text, lower-cased, for searching. */
  readonly text: string;
}

const ENTRY = /^## (\d{4}) — (.+)$/;

/** The decision record split into its numbered entries, each rendered on its own. */
export function decisionEntries(markdown: string): Decision[] {
  const entries: Decision[] = [];
  const blocks = markdown.split(/^(?=## \d{4} — )/m).filter((block) => block.startsWith('## '));
  for (const block of blocks) {
    const [heading = '', ...rest] = block.split('\n');
    const match = ENTRY.exec(heading.trim());
    if (!match?.[1] || !match[2]) throw new Error(`not a decision heading: ${heading}`);
    const body = rest.join('\n').replace(/\n---\s*$/, '');
    const date = /\*\*Date\*\* (\S+)/.exec(body)?.[1];
    const status = /\*\*Status\*\* (.+)/.exec(body)?.[1];
    if (!date || !status) throw new Error(`decision ${match[1]} has no date or status`);
    entries.push({
      number: match[1],
      title: match[2],
      id: slug(heading.slice(3)),
      date,
      status,
      html: renderDocument(body.replace(/\*\*(Date|Status)\*\* .+\n/g, '')).html,
      text: `${match[1]} ${match[2]} ${body}`.toLowerCase(),
    });
  }
  return entries;
}

import { Marked, type Tokens } from 'marked';

export interface Heading {
  readonly depth: number;
  readonly text: string;
  readonly id: string;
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

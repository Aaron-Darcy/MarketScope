import { useMemo } from 'react';

import methodology from '../../../docs/methodology.md?raw';
import { REPOSITORY } from '../components/links';
import { PageHeader, useDocumentTitle } from '../components/ui';
import { decisionHref, useDocumentLinks } from '../components/documentLinks';
import { linkDecisions, renderDocument } from '../data/document';

/** `docs/methodology.md` itself, rendered, so the page and the document cannot disagree. */
export function Methodology() {
  useDocumentTitle('Methodology');
  // The page header carries the document's title, so its own first heading is left out.
  const { html, headings } = useMemo(() => renderDocument(methodology.replace(/^# .*\n/, '')), []);
  const sections = headings.filter((heading) => heading.depth === 2);
  const linked = useMemo(() => linkDecisions(html, decisionHref), [html]);
  const onClick = useDocumentLinks();

  return (
    <>
      <PageHeader
        eyebrow="Methodology"
        title="How every figure is produced"
        lede={
          <>
            The repository’s methodology, as committed: each step from filing to figure, what it
            assumes, and where the result is known to be weak. The{' '}
            <a href={`${REPOSITORY}/blob/main/docs/specification.md`}>specification</a> says what is
            measured and the{' '}
            <a href={`${REPOSITORY}/blob/main/docs/decisions.md`}>decision record</a> why.
          </>
        }
      />
      <div className="container article-layout">
        <nav className="toc" aria-label="Sections">
          <div className="eyebrow">Sections</div>
          {sections.map((heading) => (
            <a key={heading.id} href={`#${heading.id}`}>
              {heading.text}
            </a>
          ))}
        </nav>
        <article
          className="article document"
          onClick={onClick}
          dangerouslySetInnerHTML={{ __html: linked }}
        />
      </div>
    </>
  );
}

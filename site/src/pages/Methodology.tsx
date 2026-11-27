import { useEffect, useMemo } from 'react';
import { useLocation } from 'react-router';

import methodology from '../../../docs/methodology.md?raw';
import { REPOSITORY } from '../components/links';
import { PageHeader, useDocumentTitle } from '../components/ui';
import { renderDocument } from '../data/document';

/** `docs/methodology.md` itself, rendered, so the page and the document cannot disagree. */
export function Methodology() {
  useDocumentTitle('Methodology');
  const { hash } = useLocation();
  // The page header carries the document's title, so its own first heading is left out.
  const { html, headings } = useMemo(() => renderDocument(methodology.replace(/^# .*\n/, '')), []);
  const sections = headings.filter((heading) => heading.depth === 2);

  // The layout's scroll restoration runs after this page's effects and returns to the top,
  // so a link to a section scrolls to it a frame later, once restoration has run.
  useEffect(() => {
    if (!hash) return;
    const frame = requestAnimationFrame(() => {
      // The page scrolls smoothly, which across fifteen thousand pixels on arrival would be
      // a long animation to the section the reader asked for.
      document
        .getElementById(decodeURIComponent(hash.slice(1)))
        ?.scrollIntoView({ behavior: 'instant' });
    });
    return () => {
      cancelAnimationFrame(frame);
    };
  }, [hash]);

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
        <article className="article document" dangerouslySetInnerHTML={{ __html: html }} />
      </div>
    </>
  );
}

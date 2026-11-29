import { useMemo, useState } from 'react';

import decisions from '../../../docs/decisions.md?raw';
import { PageHeader, useDocumentTitle } from '../components/ui';
import { decisionHref, useDocumentLinks } from '../components/documentLinks';
import { decisionEntries, linkDecisions } from '../data/document';
import { longDate } from '../data/format';

/** `docs/decisions.md`, entry by entry, searchable, newest first. */
export function Decisions() {
  useDocumentTitle('Decision log');
  const entries = useMemo(() => decisionEntries(decisions).reverse(), []);
  const [query, setQuery] = useState('');
  const onClick = useDocumentLinks();
  const words = query.toLowerCase().split(/\s+/).filter(Boolean);
  const shown = entries.filter((entry) => words.every((word) => entry.text.includes(word)));

  return (
    <>
      <PageHeader
        eyebrow="Decision log"
        title="Every choice with a plausible alternative"
        lede="Numbered, dated and never edited: a decision that changes is superseded by a later entry. Each records the context, what was decided, what else was considered, and what the choice costs."
      />
      <div className="container decisions">
        <div className="decision-search">
          <input
            type="search"
            value={query}
            onChange={(event) => {
              setQuery(event.target.value);
            }}
            placeholder="Search the decisions, such as survivorship or 0044"
            aria-label="Search the decisions"
          />
          <span className="muted">
            {shown.length} of {entries.length}
          </span>
        </div>
        {shown.map((entry) => (
          <article
            key={entry.number}
            id={entry.number}
            className="card decision document"
            onClick={onClick}
          >
            <header>
              <span className="decision-number">{entry.number}</span>
              <h2 id={entry.id}>{entry.title}</h2>
              <div className="muted">
                {longDate(entry.date)} · {entry.status}
              </div>
            </header>
            <div dangerouslySetInnerHTML={{ __html: linkDecisions(entry.html, decisionHref) }} />
          </article>
        ))}
      </div>
    </>
  );
}

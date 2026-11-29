import { useCallback, type MouseEvent } from 'react';
import { useNavigate } from 'react-router';

const BASE = import.meta.env.BASE_URL;

/** The site's address for a decision, as a rendered document links to it. */
export function decisionHref(number: string): string {
  return `${BASE}decisions#${number}`;
}

/**
 * A click handler for HTML rendered from a document, whose links are plain anchors: a link
 * into the site is followed by the router, so it does not reload the application.
 */
export function useDocumentLinks(): (event: MouseEvent<HTMLElement>) => void {
  const navigate = useNavigate();
  return useCallback(
    (event: MouseEvent<HTMLElement>) => {
      if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey) return;
      const anchor = (event.target as HTMLElement).closest('a');
      const href = anchor?.getAttribute('href');
      if (!href?.startsWith(BASE)) return;
      event.preventDefault();
      void navigate(`/${href.slice(BASE.length)}`);
    },
    [navigate],
  );
}

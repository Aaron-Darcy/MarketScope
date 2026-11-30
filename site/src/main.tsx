import { lazy, StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { createBrowserRouter, RouterProvider } from 'react-router';

import { ThemeProvider } from './app/theme';
import { Layout } from './components/Layout';
import './styles.css';

// Each page is its own chunk, loaded when first opened, inside the layout's Suspense
// boundary: the methodology and the decision log need neither ECharts nor the export, and
// the chart pages need neither document.
const BankPage = lazy(async () => ({ default: (await import('./pages/BankPage')).BankPage }));
const Banks = lazy(async () => ({ default: (await import('./pages/Banks')).Banks }));
const Comparison = lazy(async () => ({ default: (await import('./pages/Comparison')).Comparison }));
const Decisions = lazy(async () => ({ default: (await import('./pages/Decisions')).Decisions }));
const Filings = lazy(async () => ({ default: (await import('./pages/Filings')).Filings }));
const Health = lazy(async () => ({ default: (await import('./pages/Health')).Health }));
const Methodology = lazy(async () => ({
  default: (await import('./pages/Methodology')).Methodology,
}));
const NotFound = lazy(async () => ({ default: (await import('./pages/NotFound')).NotFound }));
const Overview = lazy(async () => ({ default: (await import('./pages/Overview')).Overview }));
const Persistence = lazy(async () => ({
  default: (await import('./pages/Persistence')).Persistence,
}));

const router = createBrowserRouter(
  [
    {
      element: <Layout />,
      children: [
        { index: true, element: <Overview /> },
        { path: 'banks', element: <Banks /> },
        { path: 'banks/:cik', element: <BankPage /> },
        { path: 'comparison', element: <Comparison /> },
        { path: 'persistence', element: <Persistence /> },
        { path: 'filings', element: <Filings /> },
        { path: 'health', element: <Health /> },
        { path: 'methodology', element: <Methodology /> },
        { path: 'decisions', element: <Decisions /> },
        { path: '*', element: <NotFound /> },
      ],
    },
  ],
  { basename: import.meta.env.BASE_URL },
);

const root = document.getElementById('root');
if (!root) throw new Error('index.html has no #root element');

createRoot(root).render(
  <StrictMode>
    <ThemeProvider>
      <RouterProvider router={router} />
    </ThemeProvider>
  </StrictMode>,
);

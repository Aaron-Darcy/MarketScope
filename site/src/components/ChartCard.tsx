import { useCallback, type ReactNode } from 'react';
import { useNavigate } from 'react-router';

import { Chart, type ChartClick } from '../charts/Chart';
import type { Built } from '../charts/shared';

interface ChartCardProps {
  readonly title?: string;
  readonly subtitle?: ReactNode;
  readonly built: Built;
  readonly height: number;
  readonly label: string;
  readonly footer?: ReactNode;
}

/** A chart in a card; a click on a mark that stands for a bank opens that bank's page. */
export function ChartCard({ title, subtitle, built, height, label, footer }: ChartCardProps) {
  const navigate = useNavigate();
  const { bankAt } = built;
  const onClick = useCallback(
    ({ seriesIndex, dataIndex }: ChartClick) => {
      const bank = bankAt?.(seriesIndex, dataIndex);
      if (bank) void navigate(`/banks/${String(bank.cik)}`);
    },
    [bankAt, navigate],
  );
  return (
    <figure className="card chart-card">
      {(title ?? subtitle) && (
        <figcaption className="card-head">
          {title && <h3>{title}</h3>}
          {subtitle && <p>{subtitle}</p>}
        </figcaption>
      )}
      <Chart
        option={built.option}
        height={height}
        label={label}
        onClick={bankAt ? onClick : undefined}
      />
      {footer && <div className="card-foot">{footer}</div>}
    </figure>
  );
}

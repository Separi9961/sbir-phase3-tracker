import React from 'react';

interface KpiCardProps {
  label: string;
  value: string;
  sublabel: string;
  accent?: 'navy' | 'blue' | 'teal' | 'amber';
}

const ACCENT_BORDER: Record<NonNullable<KpiCardProps['accent']>, string> = {
  navy: 'border-t-slate-900',
  blue: 'border-t-blue-800',
  teal: 'border-t-teal-700',
  amber: 'border-t-amber-700',
};

export const KpiCard: React.FC<KpiCardProps> = ({
  label,
  value,
  sublabel,
  accent = 'blue',
}) => {
  return (
    <div
      className={`rounded-lg border border-slate-300 border-t-4 ${ACCENT_BORDER[accent]} bg-white p-4 shadow-sm`}
    >
      <div className="text-xs font-semibold uppercase tracking-wide text-slate-600">{label}</div>
      <div className="mt-1.5 text-2xl font-bold tracking-tight text-slate-900 tabular-nums">
        {value}
      </div>
      <div className="mt-1 text-xs text-slate-700">{sublabel}</div>
    </div>
  );
};

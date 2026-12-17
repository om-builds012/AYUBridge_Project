import React from 'react';
import { AlertTriangle, CheckCircle2, HelpCircle, MinusCircle } from 'lucide-react';
import type { MappingStatus } from '../types/api';

const STATUS_META: Record<
  MappingStatus,
  { label: string; classes: string; icon: React.ComponentType<{ className?: string }> }
> = {
  validated: {
    label: 'Validated',
    classes: 'bg-emerald-50 text-emerald-800 border-emerald-200',
    icon: CheckCircle2,
  },
  partial: {
    label: 'Partial',
    classes: 'bg-amber-50 text-amber-800 border-amber-200',
    icon: AlertTriangle,
  },
  unmapped: {
    label: 'Unmapped',
    classes: 'bg-slate-100 text-slate-700 border-slate-300',
    icon: MinusCircle,
  },
  unverified: {
    label: 'Unverified',
    classes: 'bg-indigo-50 text-indigo-800 border-indigo-200',
    icon: HelpCircle,
  },
};

export const StatusBadge: React.FC<{ status: MappingStatus | string }> = ({ status }) => {
  const key = (status?.toLowerCase() as MappingStatus) || 'unmapped';
  const meta = STATUS_META[key] || STATUS_META.unmapped;
  const Icon = meta.icon;

  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-semibold border ${meta.classes}`}>
      <Icon className="w-3.5 h-3.5" />
      {meta.label}
    </span>
  );
};

export const DataSourceBadge: React.FC<{ isDemo: boolean; isLive?: boolean }> = ({ isDemo, isLive }) => {
  if (isLive && !isDemo) {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[11px] font-semibold bg-teal-50 text-teal-800 border border-teal-200">
        <span className="w-1.5 h-1.5 rounded-full bg-teal-500 animate-pulse" />
        LIVE WHO API
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[11px] font-semibold bg-amber-50 text-amber-800 border border-amber-200">
      DEMO DATASET
    </span>
  );
};

import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Building2, CheckCircle2, ShieldAlert } from 'lucide-react';
import { MemoryTransparencyPanel } from '../components/MemoryTransparencyPanel';
import { api } from '../services/api';

export function VendorsPage() {
  const { data: vendors, isLoading } = useQuery({ queryKey: ['vendors'], queryFn: api.listVendors });
  const [selectedId, setSelectedId] = useState<string>('');
  const activeId = selectedId || vendors?.[0]?.id || '';

  const { data: detail, isLoading: isDetailLoading } = useQuery({
    queryKey: ['vendor-detail', activeId],
    queryFn: () => api.getVendorDetail(activeId),
    enabled: Boolean(activeId),
  });

  if (isLoading) {
    return <div className="h-48 bg-white border border-[#E2E6E9] rounded-lg animate-pulse" />;
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 min-w-0">
      <div className="bg-white border border-[#E2E6E9] rounded-lg p-4 space-y-2 h-fit">
        <h2 className="text-sm font-semibold text-[#18212B] pb-2 border-b border-[#E2E6E9]">
          Supplier Directory
        </h2>
        {(vendors || []).map((v) => {
          const active = v.id === activeId;
          return (
            <button
              key={v.id}
              onClick={() => setSelectedId(v.id)}
              className={`w-full text-left p-3 rounded-md border transition cursor-pointer ${
                active
                  ? 'border-[#159A78] bg-emerald-50/40'
                  : 'border-[#E2E6E9] hover:bg-[#F6F7F5]'
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-semibold text-[#18212B]">{v.name}</span>
                <span className="text-[11px] font-mono-num font-medium text-[#159A78]">
                  {(v.reliability_score * 100).toFixed(0)}%
                </span>
              </div>
              <div className="flex items-center justify-between mt-1 text-[11px] text-[#68737D]">
                <span>{v.category}</span>
                <span className="capitalize">{v.rehabilitation_status.replace('_', ' ')}</span>
              </div>
            </button>
          );
        })}
      </div>

      <div className="lg:col-span-2 min-w-0 space-y-5">
        {isDetailLoading && (
          <div className="space-y-4 animate-pulse">
            <div className="h-56 bg-white border border-[#E2E6E9] rounded-lg" />
            <div className="h-48 bg-white border border-[#E2E6E9] rounded-lg" />
          </div>
        )}
        {!isDetailLoading && detail && (
          <>
            <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E2E6E9] pb-3">
                <div className="flex items-center gap-2">
                  <Building2 className="w-4 h-4 text-[#159A78]" />
                  <h2 className="text-base font-semibold text-[#18212B]">{detail.vendor.name}</h2>
                </div>
                <span className="text-xs px-2.5 py-1 rounded bg-[#F6F7F5] border border-[#E2E6E9] font-medium">
                  Status: {detail.vendor.rehabilitation_status}
                </span>
              </div>
              <div className="grid grid-cols-3 gap-4 text-xs">
                <div className="p-3 rounded bg-[#F6F7F5]">
                  <p className="text-[#68737D]">Reliability Score</p>
                  <p className="text-lg font-semibold font-mono-num mt-0.5">
                    {(detail.vendor.reliability_score * 100).toFixed(1)}%
                  </p>
                </div>
                <div className="p-3 rounded bg-[#F6F7F5]">
                  <p className="text-[#68737D]">On-Time Delivery</p>
                  <p className="text-lg font-semibold font-mono-num mt-0.5">
                    {(detail.vendor.on_time_rate * 100).toFixed(1)}%
                  </p>
                </div>
                <div className="p-3 rounded bg-[#F6F7F5]">
                  <p className="text-[#68737D]">Quality Acceptance</p>
                  <p className="text-lg font-semibold font-mono-num mt-0.5">
                    {(detail.vendor.quality_acceptance_rate * 100).toFixed(1)}%
                  </p>
                </div>
              </div>
              <div className="space-y-2">
                <h3 className="text-xs font-semibold uppercase tracking-wider text-[#68737D]">
                  Verified Outcome Timeline ({detail.outcomes.length})
                </h3>
                {detail.outcomes.map((o: any) => (
                  <div
                    key={o.id}
                    className="p-3 rounded border border-[#E2E6E9] text-xs flex items-start justify-between gap-3"
                  >
                    <div>
                      <p className="font-medium text-[#18212B]">
                        Final ₹{o.final_price.toLocaleString()} (Quoted ₹{o.quoted_price.toLocaleString()}) ·{' '}
                        {o.actual_delivery_days}d / {o.promised_delivery_days}d promised
                      </p>
                      <p className="text-[#68737D] mt-0.5">{o.notes}</p>
                    </div>
                    {o.quality_accepted ? (
                      <CheckCircle2 className="w-4 h-4 text-[#159A78] shrink-0" />
                    ) : (
                      <ShieldAlert className="w-4 h-4 text-[#C94B4B] shrink-0" />
                    )}
                  </div>
                ))}
              </div>
            </div>
            <MemoryTransparencyPanel memory={detail.memory_transparency} />
          </>
        )}
      </div>
    </div>
  );
}

import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { PlusCircle } from 'lucide-react';
import { api } from '../services/api';

export function HistoryPage() {
  const qc = useQueryClient();
  const { data: outcomes } = useQuery({ queryKey: ['outcomes'], queryFn: api.listOutcomes });
  const { data: vendors } = useQuery({ queryKey: ['vendors'], queryFn: api.listVendors });

  const [vendorId, setVendorId] = useState('');
  const [quoted, setQuoted] = useState('45000');
  const [finalPrice, setFinalPrice] = useState('45000');
  const [actualDays, setActualDays] = useState('11');
  const [qualityOk, setQualityOk] = useState(true);
  const [rework, setRework] = useState('0');
  const [strategy, setStrategy] = useState('SLA-backed Net 30 with CMM report');
  const [notes, setNotes] = useState('Verified clean delivery; zero defects.');
  const [statusMsg, setStatusMsg] = useState('');

  const activeVendor = vendorId || vendors?.[0]?.id || '';

  const recordMutation = useMutation({
    mutationFn: () =>
      api.recordOutcome({
        vendor_id: activeVendor,
        quoted_price: Number(quoted),
        final_price: Number(finalPrice),
        promised_delivery_days: 12,
        actual_delivery_days: Number(actualDays),
        quality_accepted: qualityOk,
        rework_cost: Number(rework),
        delivery_delay_cost: 0,
        additional_expenses: 0,
        negotiation_strategy_used: strategy,
        negotiation_succeeded: qualityOk,
        human_decision: 'verified',
        verified_by: 'procurement-lead',
        notes,
      }),
    onSuccess: (res) => {
      setStatusMsg(
        `Outcome verified & retained (Memory ID: ${res.hindsight_memory_id}). Vendor reliability updated to ${(
          res.updated_vendor_reliability * 100
        ).toFixed(1)}% (${res.updated_rehabilitation_status}).`
      );
      qc.invalidateQueries();
    },
  });

  return (
    <div className="space-y-6">
      <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4">
        <div className="flex items-center gap-2 border-b border-[#E2E6E9] pb-3">
          <PlusCircle className="w-4 h-4 text-[#159A78]" />
          <h2 className="text-sm font-semibold text-[#18212B]">
            Stage 2: Record Verified Purchasing Outcome (Outcome-to-Memory Pipeline)
          </h2>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
          <div>
            <label className="block text-[#68737D] mb-1">Supplier</label>
            <select
              value={activeVendor}
              onChange={(e) => setVendorId(e.target.value)}
              className="w-full border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
            >
              {(vendors || []).map((v) => (
                <option key={v.id} value={v.id}>
                  {v.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-[#68737D] mb-1">Quoted Price (₹)</label>
            <input
              type="number"
              value={quoted}
              onChange={(e) => setQuoted(e.target.value)}
              className="w-full border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
            />
          </div>
          <div>
            <label className="block text-[#68737D] mb-1">Actual Final Price (₹)</label>
            <input
              type="number"
              value={finalPrice}
              onChange={(e) => setFinalPrice(e.target.value)}
              className="w-full border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
            />
          </div>
          <div>
            <label className="block text-[#68737D] mb-1">Actual Delivery (Days)</label>
            <input
              type="number"
              value={actualDays}
              onChange={(e) => setActualDays(e.target.value)}
              className="w-full border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
            />
          </div>
          <div>
            <label className="block text-[#68737D] mb-1">Rework / Hidden Cost (₹)</label>
            <input
              type="number"
              value={rework}
              onChange={(e) => setRework(e.target.value)}
              className="w-full border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
            />
          </div>
          <div>
            <label className="block text-[#68737D] mb-1">Negotiation Strategy</label>
            <input
              value={strategy}
              onChange={(e) => setStrategy(e.target.value)}
              className="w-full border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
            />
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-4">
          <label className="flex items-center gap-2 text-xs cursor-pointer">
            <input
              type="checkbox"
              checked={qualityOk}
              onChange={(e) => setQualityOk(e.target.checked)}
            />
            Incoming QC Inspection Passed
          </label>
          <button
            onClick={() => recordMutation.mutate()}
            disabled={recordMutation.isPending}
            className="px-4 py-2 rounded bg-[#159A78] text-white text-xs font-medium hover:bg-[#118264] cursor-pointer"
          >
            {recordMutation.isPending ? 'Retaining...' : 'Verify & Retain in Hindsight'}
          </button>
        </div>

        {statusMsg && (
          <div className="text-xs p-3 rounded bg-emerald-50 border border-emerald-200 text-[#159A78]">
            {statusMsg}
          </div>
        )}
      </div>

      <div className="bg-white border border-[#E2E6E9] rounded-lg overflow-hidden">
        <div className="px-5 py-3 border-b border-[#E2E6E9]">
          <h3 className="text-sm font-semibold">Verified Procurement History</h3>
        </div>
        <div className="divide-y divide-[#E2E6E9]">
          {(outcomes || []).map((o: any) => (
            <div key={o.id} className="px-5 py-3 text-xs flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="font-medium text-[#18212B]">
                  {o.vendor_name} — Final ₹{o.final_price.toLocaleString()} ({o.actual_delivery_days}d)
                </p>
                <p className="text-[#68737D]">{o.notes}</p>
              </div>
              <span className="font-mono-num text-[11px] px-2 py-0.5 rounded bg-[#F6F7F5] text-[#68737D]">
                {o.hindsight_memory_id || o.id}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

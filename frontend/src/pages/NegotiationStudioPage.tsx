import { useState } from 'react';
import { useMutation, useQuery } from '@tanstack/react-query';
import { Handshake, Mail, ShieldCheck, Sparkles } from 'lucide-react';
import { api } from '../services/api';

export function NegotiationStudioPage() {
  const { data: requests } = useQuery({ queryKey: ['requests'], queryFn: api.listRequests });
  const { data: vendors } = useQuery({ queryKey: ['vendors'], queryFn: api.listVendors });

  const [reqId, setReqId] = useState('');
  const [vendorId, setVendorId] = useState('');
  const [objective, setObjective] = useState(
    'Reduce landed cost below TCO benchmark and enforce zero-cost defect replacement SLA'
  );
  const [emailApproved, setEmailApproved] = useState(false);

  const activeReq = reqId || requests?.[0]?.id || '';
  const activeVendor = vendorId || vendors?.[0]?.id || '';

  const strategyMutation = useMutation({
    mutationFn: () =>
      api.generateNegotiationStrategy({
        request_id: activeReq,
        vendor_id: activeVendor,
        objective,
      }),
    onSuccess: () => setEmailApproved(false),
  });

  const strategy = strategyMutation.data;

  return (
    <div className="space-y-6">
      <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4">
        <div className="flex items-center gap-2 border-b border-[#E2E6E9] pb-3">
          <Handshake className="w-4 h-4 text-[#159A78]" />
          <h2 className="text-sm font-semibold text-[#18212B]">AI Negotiation Studio</h2>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 text-xs">
          <div className="min-w-0">
            <label className="block text-[#68737D] mb-1.5 font-medium">Procurement Request</label>
            <select
              value={activeReq}
              onChange={(e) => setReqId(e.target.value)}
              className="w-full h-9 border border-[#E2E6E9] rounded px-3 bg-[#F6F7F5] text-[#18212B] truncate"
            >
              {(requests || []).map((r: any) => (
                <option key={r.id} value={r.id}>
                  {r.title}
                </option>
              ))}
            </select>
          </div>
          <div className="min-w-0">
            <label className="block text-[#68737D] mb-1.5 font-medium">Target Supplier</label>
            <select
              value={activeVendor}
              onChange={(e) => setVendorId(e.target.value)}
              className="w-full h-9 border border-[#E2E6E9] rounded px-3 bg-[#F6F7F5] text-[#18212B] truncate"
            >
              {(vendors || []).map((v) => (
                <option key={v.id} value={v.id}>
                  {v.name}
                </option>
              ))}
            </select>
          </div>
          <div className="min-w-0">
            <label className="block text-[#68737D] mb-1.5 font-medium">Negotiation Objective</label>
            <input
              value={objective}
              onChange={(e) => setObjective(e.target.value)}
              className="w-full h-9 border border-[#E2E6E9] rounded px-3 bg-[#F6F7F5] text-[#18212B]"
            />
          </div>
        </div>
        <button
          onClick={() => strategyMutation.mutate()}
          disabled={strategyMutation.isPending || !activeReq || !activeVendor}
          className="px-4 py-2 rounded bg-[#159A78] text-white text-xs font-medium hover:bg-[#118264] transition flex items-center gap-1.5 cursor-pointer disabled:opacity-60"
        >
          <Sparkles className="w-3.5 h-3.5" />
          {strategyMutation.isPending ? 'Synthesizing Strategy...' : 'Generate Evidence-Backed Strategy'}
        </button>
      </div>

      {strategy && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4">
            <div className="grid grid-cols-3 gap-3 text-xs">
              <div className="p-3 rounded bg-[#F6F7F5]">
                <p className="text-[#68737D]">Quoted</p>
                <p className="text-base font-semibold font-mono-num">
                  ₹{strategy.quoted_price.toLocaleString()}
                </p>
              </div>
              <div className="p-3 rounded bg-emerald-50 border border-emerald-200">
                <p className="text-[#159A78]">Target Price</p>
                <p className="text-base font-semibold font-mono-num text-[#159A78]">
                  ₹{strategy.recommended_target_price.toLocaleString()}
                </p>
              </div>
              <div className="p-3 rounded bg-amber-50 border border-amber-200">
                <p className="text-[#D99A32]">Fallback Ceiling</p>
                <p className="text-base font-semibold font-mono-num text-[#D99A32]">
                  ₹{strategy.fallback_price.toLocaleString()}
                </p>
              </div>
            </div>

            <div className="space-y-2 text-xs">
              <h3 className="font-semibold text-[#18212B]">Negotiation Leverage Points</h3>
              <ul className="list-disc pl-4 space-y-1 text-[#68737D]">
                {strategy.leverage_points.map((p, i) => (
                  <li key={i}>{p}</li>
                ))}
              </ul>
            </div>

            <div className="space-y-2 text-xs">
              <h3 className="font-semibold text-[#18212B]">Historical Strategy Replay</h3>
              {strategy.historical_strategies_replayed.map((h) => (
                <div key={h.outcome_id} className="p-2.5 rounded border border-[#E2E6E9] flex justify-between gap-2">
                  <div>
                    <p className="font-medium text-[#18212B]">{h.strategy}</p>
                    <p className="text-[#68737D]">{h.notes}</p>
                  </div>
                  <span
                    className={`shrink-0 h-fit px-2 py-0.5 rounded text-[10px] font-medium ${
                      h.succeeded ? 'bg-emerald-50 text-[#159A78]' : 'bg-red-50 text-[#C94B4B]'
                    }`}
                  >
                    {h.succeeded ? 'Succeeded' : 'Failed'}
                  </span>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4">
            <div className="flex items-center justify-between border-b border-[#E2E6E9] pb-3">
              <div className="flex items-center gap-2">
                <Mail className="w-4 h-4 text-[#159A78]" />
                <h3 className="text-sm font-semibold">Draft Negotiation Email</h3>
              </div>
              <span className="text-[11px] px-2 py-0.5 rounded bg-amber-50 text-[#D99A32] border border-amber-200">
                Human Approval Required
              </span>
            </div>
            <pre className="whitespace-pre-wrap text-xs font-sans bg-[#F6F7F5] p-4 rounded border border-[#E2E6E9] text-[#18212B] leading-relaxed">
              {strategy.draft_email}
            </pre>
            <div className="flex items-center justify-between">
              <button
                onClick={() => setEmailApproved(true)}
                className="px-4 py-2 rounded bg-[#101418] text-white text-xs font-medium hover:bg-[#181E24] flex items-center gap-1.5 cursor-pointer"
              >
                <ShieldCheck className="w-3.5 h-3.5 text-[#159A78]" />
                {emailApproved ? 'Approved for Dispatch (Queued)' : 'Approve Email Draft'}
              </button>
              {emailApproved && (
                <span className="text-xs text-[#159A78] font-medium">
                  Human approval logged.
                </span>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

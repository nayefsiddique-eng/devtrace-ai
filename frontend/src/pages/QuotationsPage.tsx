import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Check, FlaskConical, Upload, X } from 'lucide-react';
import { MemoryTransparencyPanel } from '../components/MemoryTransparencyPanel';
import { api } from '../services/api';
import type { DecisionRecommendation } from '../types';

export function QuotationsPage() {
  const qc = useQueryClient();
  const { data: requests } = useQuery({ queryKey: ['requests'], queryFn: api.listRequests });
  const [selectedReqId, setSelectedReqId] = useState<string>('');
  const activeId = selectedReqId || requests?.[0]?.id || '';

  const { data: evalData, isLoading } = useQuery({
    queryKey: ['evaluate', activeId],
    queryFn: () => api.evaluateRequest(activeId),
    enabled: Boolean(activeId),
  });

  const [cfVendorId, setCfVendorId] = useState('');
  const [cfPrice, setCfPrice] = useState('');
  const [cfGuarantee, setCfGuarantee] = useState(false);
  const [cfResult, setCfResult] = useState<DecisionRecommendation | null>(null);
  const [uploadMsg, setUploadMsg] = useState('');

  const approveMutation = useMutation({
    mutationFn: (vars: { vendor_id: string; decision: 'approved' | 'rejected' }) =>
      api.approveRequest(activeId, {
        vendor_id: vars.vendor_id,
        decision: vars.decision,
        actor: 'procurement-lead',
        note: 'Reviewed via Intelligent Quotation Comparison',
      }),
    onSuccess: () => qc.invalidateQueries(),
  });

  const cfMutation = useMutation({
    mutationFn: () =>
      api.runCounterfactual(activeId, {
        request_id: activeId,
        vendor_id: cfVendorId || evalData?.cheapest_quoted_vendor_id || '',
        simulated_quoted_price: cfPrice ? Number(cfPrice) : undefined,
        simulated_replacement_guarantee: cfGuarantee,
      }),
    onSuccess: (res) => setCfResult(res),
  });

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !activeId) return;
    try {
      const res = await api.uploadQuotation(activeId, file);
      setUploadMsg(
        `Imported ${res.imported_count} quotation(s). Security flags: ${res.security_flags.length}`
      );
      qc.invalidateQueries();
    } catch (err: any) {
      setUploadMsg(`Upload error: ${err.message}`);
    }
  };

  const displayEval = cfResult || evalData;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white border border-[#E2E6E9] rounded-lg p-4">
        <div className="flex flex-wrap items-center gap-2 sm:gap-3 min-w-0 w-full sm:w-auto">
          <label className="text-xs font-medium text-[#68737D] shrink-0">Procurement Request:</label>
          <select
            value={activeId}
            onChange={(e) => {
              setSelectedReqId(e.target.value);
              setCfResult(null);
            }}
            className="text-xs border border-[#E2E6E9] rounded px-3 py-1.5 bg-[#F6F7F5] text-[#18212B] max-w-full truncate"
          >
            {(requests || []).map((r: any) => (
              <option key={r.id} value={r.id}>
                {r.title} ({r.status})
              </option>
            ))}
          </select>
        </div>

        <label className="px-3 py-1.5 rounded border border-[#E2E6E9] bg-[#F6F7F5] hover:bg-slate-100 text-xs font-medium cursor-pointer flex items-center gap-1.5">
          <Upload className="w-3.5 h-3.5 text-[#159A78]" />
          Import CSV / PDF Quote
          <input type="file" accept=".csv,.pdf" className="hidden" onChange={handleFileUpload} />
        </label>
      </div>

      {uploadMsg && (
        <div className="text-xs px-4 py-2 rounded bg-emerald-50 border border-emerald-200 text-[#159A78]">
          {uploadMsg}
        </div>
      )}

      {isLoading || !displayEval ? (
        <div className="h-48 bg-white border border-[#E2E6E9] rounded-lg animate-pulse" />
      ) : (
        <>
          {/* TCO Comparison Table */}
          <div className="bg-white border border-[#E2E6E9] rounded-lg overflow-hidden">
            <div className="px-5 py-4 border-b border-[#E2E6E9] flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-sm font-semibold text-[#18212B]">
                  Deterministic True Cost of Ownership (TCO) Comparison
                </h2>
                <p className="text-xs text-[#68737D] mt-0.5">{displayEval.executive_summary}</p>
              </div>
              {displayEval.recommended_vendor_id && (
                <div className="flex items-center gap-2">
                  <button
                    onClick={() =>
                      approveMutation.mutate({
                        vendor_id: displayEval.recommended_vendor_id!,
                        decision: 'approved',
                      })
                    }
                    className="px-3 py-1.5 rounded bg-[#159A78] text-white text-xs font-medium hover:bg-[#118264] flex items-center gap-1 cursor-pointer"
                  >
                    <Check className="w-3.5 h-3.5" /> Approve {displayEval.recommended_vendor_name?.split(' (')[0]}
                  </button>
                  <button
                    onClick={() =>
                      approveMutation.mutate({
                        vendor_id: displayEval.recommended_vendor_id!,
                        decision: 'rejected',
                      })
                    }
                    className="px-3 py-1.5 rounded border border-[#E2E6E9] text-xs text-[#C94B4B] hover:bg-red-50 flex items-center gap-1 cursor-pointer"
                  >
                    <X className="w-3.5 h-3.5" /> Reject
                  </button>
                </div>
              )}
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-[#F6F7F5] text-[#68737D] border-b border-[#E2E6E9]">
                  <tr>
                    <th className="px-4 py-3 font-medium">Supplier</th>
                    <th className="px-4 py-3 font-medium">Quoted Price</th>
                    <th className="px-4 py-3 font-medium">Historical Hidden Cost</th>
                    <th className="px-4 py-3 font-medium">True Adjusted TCO</th>
                    <th className="px-4 py-3 font-medium">Reliability</th>
                    <th className="px-4 py-3 font-medium">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E2E6E9]">
                  {displayEval.tco_comparisons.map((t) => {
                    const isBest = t.vendor_id === displayEval.recommended_vendor_id;
                    return (
                      <tr key={t.vendor_id} className={isBest ? 'bg-emerald-50/40' : ''}>
                        <td className="px-4 py-3 font-medium text-[#18212B]">
                          {t.vendor_name}
                          {isBest && (
                            <span className="ml-2 text-[10px] px-1.5 py-0.5 rounded bg-[#159A78] text-white">
                              Recommended
                            </span>
                          )}
                        </td>
                        <td className="px-4 py-3 font-mono-num">
                          ₹{t.quoted_price.toLocaleString()}{' '}
                          <span className="text-[10px] text-[#68737D]">(#{t.price_rank})</span>
                        </td>
                        <td className="px-4 py-3 font-mono-num text-[#D99A32]">
                          +₹{t.total_historical_hidden_cost.toLocaleString()}
                        </td>
                        <td className="px-4 py-3 font-mono-num font-semibold text-[#18212B]">
                          ₹{t.total_adjusted_cost.toLocaleString()}{' '}
                          <span className="text-[10px] text-[#159A78]">(#{t.tco_rank})</span>
                        </td>
                        <td className="px-4 py-3 font-mono-num">
                          {(t.reliability_score * 100).toFixed(0)}%
                        </td>
                        <td className="px-4 py-3">
                          <span className="px-2 py-0.5 rounded text-[11px] bg-slate-100 text-[#18212B]">
                            {t.rehabilitation_status}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>

          {/* Counterfactual Simulator + Memory Transparency */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4">
              <div className="flex items-center justify-between border-b border-[#E2E6E9] pb-3">
                <div className="flex items-center gap-2">
                  <FlaskConical className="w-4 h-4 text-[#159A78]" />
                  <h3 className="text-sm font-semibold">Counterfactual Decision Simulator</h3>
                </div>
                {cfResult && (
                  <button
                    onClick={() => setCfResult(null)}
                    className="text-xs text-[#68737D] hover:text-[#18212B] cursor-pointer"
                  >
                    Clear Simulation
                  </button>
                )}
              </div>
              <p className="text-xs text-[#68737D]">
                Test what-if commercial changes without mutating verified records. Clearly labelled as simulated.
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                <div>
                  <label className="block text-[#68737D] mb-1">Target Supplier</label>
                  <select
                    value={cfVendorId || displayEval.cheapest_quoted_vendor_id}
                    onChange={(e) => setCfVendorId(e.target.value)}
                    className="w-full border border-[#E2E6E9] rounded px-2.5 py-1.5 bg-[#F6F7F5]"
                  >
                    {displayEval.tco_comparisons.map((t) => (
                      <option key={t.vendor_id} value={t.vendor_id}>
                        {t.vendor_name}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-[#68737D] mb-1">Simulated Quoted Price (₹)</label>
                  <input
                    type="number"
                    placeholder="e.g. 39000"
                    value={cfPrice}
                    onChange={(e) => setCfPrice(e.target.value)}
                    className="w-full border border-[#E2E6E9] rounded px-2.5 py-1.5 bg-[#F6F7F5]"
                  />
                </div>
              </div>
              <label className="flex items-center gap-2 text-xs text-[#18212B] cursor-pointer">
                <input
                  type="checkbox"
                  checked={cfGuarantee}
                  onChange={(e) => setCfGuarantee(e.target.checked)}
                />
                Supplier signs zero-cost defect replacement guarantee (eliminates rework exposure)
              </label>
              <button
                onClick={() => cfMutation.mutate()}
                className="px-4 py-2 rounded bg-[#101418] text-white text-xs font-medium hover:bg-[#181E24] transition cursor-pointer"
              >
                Run Simulated Scenario
              </button>
            </div>

            <MemoryTransparencyPanel memory={displayEval.memory_transparency} />
          </div>
        </>
      )}
    </div>
  );
}

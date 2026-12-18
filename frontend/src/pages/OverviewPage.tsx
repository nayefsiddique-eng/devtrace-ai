import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  AlertTriangle,
  ArrowRight,
  Brain,
  CheckCircle2,
  RefreshCw,
  ShieldAlert,
  TrendingDown,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../services/api';

export function OverviewPage({ onNavigate }: { onNavigate: (tab: string) => void }) {
  const qc = useQueryClient();
  const { data: dash, isLoading } = useQuery({ queryKey: ['dashboard'], queryFn: api.dashboard });
  const { data: requests } = useQuery({ queryKey: ['requests'], queryFn: api.listRequests });

  const activeReqId = requests?.[0]?.id;
  const { data: evalData } = useQuery({
    queryKey: ['evaluate', activeReqId],
    queryFn: () => api.evaluateRequest(activeReqId),
    enabled: Boolean(activeReqId),
  });

  const rehabMutation = useMutation({
    mutationFn: api.demoRehabilitate,
    onSuccess: () => {
      qc.invalidateQueries();
    },
  });

  const resetMutation = useMutation({
    mutationFn: api.demoReset,
    onSuccess: () => {
      qc.invalidateQueries();
    },
  });

  if (isLoading || !dash) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="h-24 bg-white rounded-lg border border-[#E2E6E9]" />
        <div className="grid grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 bg-white rounded-lg border border-[#E2E6E9]" />
          ))}
        </div>
      </div>
    );
  }

  const kpis = dash.kpis;
  const chartData =
    evalData?.tco_comparisons.map((t) => ({
      name: t.vendor_name.split(' (')[0],
      'Quoted Price': t.quoted_price,
      'Hidden Costs': t.total_historical_hidden_cost,
      'True TCO': t.total_adjusted_cost,
    })) || [];

  return (
    <div className="space-y-6">
      {/* Interactive Judge Mode Strip */}
      <div className="bg-[#101418] text-white rounded-lg p-4 border border-[#181E24] flex flex-wrap items-center justify-between gap-4">
        <div className="space-y-0.5">
          <div className="flex items-center gap-2">
            <span className="text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded bg-[#159A78]/20 text-[#159A78] border border-[#159A78]/40">
              Interactive Judge Mode
            </span>
            <span className="text-xs text-slate-400">Synthetic Demo Dataset</span>
          </div>
          <p className="text-sm font-medium">
            Test Hidden Cost Detection (Stage 1) &amp; Adaptive Vendor Rehabilitation (Stage 3)
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => onNavigate('quotations')}
            className="px-3 py-1.5 rounded bg-[#181E24] border border-slate-700 text-xs hover:bg-slate-800 transition cursor-pointer"
          >
            Inspect Stage 1 TCO
          </button>
          <button
            onClick={() => rehabMutation.mutate()}
            disabled={rehabMutation.isPending}
            className="px-3 py-1.5 rounded bg-[#159A78] text-white text-xs font-medium hover:bg-[#118264] transition flex items-center gap-1.5 cursor-pointer disabled:opacity-60"
          >
            <CheckCircle2 className="w-3.5 h-3.5" />
            {rehabMutation.isPending ? 'Applying...' : 'Trigger Stage 3 Rehabilitation'}
          </button>
          <button
            onClick={() => resetMutation.mutate()}
            disabled={resetMutation.isPending}
            className="px-3 py-1.5 rounded bg-[#181E24] border border-slate-700 text-xs text-slate-300 hover:text-white transition flex items-center gap-1 cursor-pointer"
          >
            <RefreshCw className="w-3 h-3" /> Reset Demo
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white border border-[#E2E6E9] rounded-lg p-4">
          <p className="text-xs text-[#68737D]">Verified Expenditure</p>
          <p className="text-2xl font-semibold font-mono-num mt-1 text-[#18212B]">
            ₹{kpis.total_procurement_expenditure_inr.toLocaleString()}
          </p>
          <p className="text-[11px] text-[#68737D] mt-1">
            Across {kpis.verified_outcomes_count} verified outcomes
          </p>
        </div>

        <div className="bg-white border border-[#E2E6E9] rounded-lg p-4">
          <p className="text-xs text-[#68737D]">Savings Opportunity (Active)</p>
          <p className="text-2xl font-semibold font-mono-num mt-1 text-[#159A78]">
            ₹{kpis.potential_savings_opportunities_inr.toLocaleString()}
          </p>
          <p className="text-[11px] text-[#159A78] mt-1 flex items-center gap-1">
            <TrendingDown className="w-3 h-3" /> Hidden-cost avoidance
          </p>
        </div>

        <div className="bg-white border border-[#E2E6E9] rounded-lg p-4">
          <p className="text-xs text-[#68737D]">Avg Supplier Reliability</p>
          <p className="text-2xl font-semibold font-mono-num mt-1 text-[#18212B]">
            {(kpis.average_supplier_reliability * 100).toFixed(1)}%
          </p>
          <p className="text-[11px] text-[#68737D] mt-1">Recency-weighted metric</p>
        </div>

        <div className="bg-white border border-[#E2E6E9] rounded-lg p-4">
          <p className="text-xs text-[#68737D]">Unfulfilled Commitments</p>
          <p className="text-2xl font-semibold font-mono-num mt-1 text-[#D99A32]">
            {kpis.unfulfilled_commitments_count}
          </p>
          <p className="text-[11px] text-[#68737D] mt-1">
            {kpis.active_negotiations_count} awaiting human approval
          </p>
        </div>
      </div>

      {/* Main Chart + Intelligence Feed */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 min-w-0">
        <div className="lg:col-span-2 min-w-0 bg-white border border-[#E2E6E9] rounded-lg p-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-sm font-semibold text-[#18212B]">
                Quoted Price vs. True Cost of Ownership (Active Request)
              </h2>
              <p className="text-xs text-[#68737D]">
                {evalData?.request_title || 'Loading active procurement request...'}
              </p>
            </div>
            <button
              onClick={() => onNavigate('quotations')}
              className="text-xs font-medium text-[#159A78] hover:underline flex items-center gap-1 cursor-pointer"
            >
              Full Comparison <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E6E9" />
                <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#68737D' }} />
                <YAxis tick={{ fontSize: 11, fill: '#68737D' }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="Quoted Price" fill="#68737D" radius={[3, 3, 0, 0]} />
                <Bar dataKey="Hidden Costs" fill="#D99A32" radius={[3, 3, 0, 0]} />
                <Bar dataKey="True TCO" fill="#159A78" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-[#18212B]">Memory &amp; Risk Feed</h2>
            <Brain className="w-4 h-4 text-[#159A78]" />
          </div>
          {evalData && (
            <div className="space-y-3 text-xs">
              <div className="p-3 rounded bg-[#F6F7F5] border border-[#E2E6E9]">
                <p className="font-semibold text-[#18212B]">Recommendation</p>
                <p className="text-[#68737D] mt-1 leading-relaxed">{evalData.executive_summary}</p>
              </div>
              {evalData.key_risks.slice(0, 2).map((r, i) => (
                <div key={i} className="flex items-start gap-2 text-[#18212B]">
                  <AlertTriangle className="w-3.5 h-3.5 text-[#D99A32] shrink-0 mt-0.5" />
                  <span>{r}</span>
                </div>
              ))}
              {evalData.memory_transparency.abstention_recommended && (
                <div className="flex items-start gap-2 text-[#C94B4B]">
                  <ShieldAlert className="w-3.5 h-3.5 shrink-0 mt-0.5" />
                  <span>{evalData.memory_transparency.abstention_reason}</span>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { ArrowRight, Brain, CheckCircle2, RefreshCw, ShieldAlert } from 'lucide-react';
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api } from '../services/api';

export function OverviewPage({ onNavigate }: { onNavigate: (tab: string) => void }) {
  const qc = useQueryClient();
  const { data: dash, isLoading } = useQuery({ queryKey: ['dashboard'], queryFn: api.dashboard });

  const resetMutation = useMutation({
    mutationFn: api.demoReset,
    onSuccess: () => qc.invalidateQueries(),
  });

  if (isLoading || !dash) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="h-24 bg-white rounded-lg border border-[#E2E6E9]" />
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 bg-white rounded-lg border border-[#E2E6E9]" />
          ))}
        </div>
      </div>
    );
  }

  const kpis = dash.kpis;
  const chartData = (dash.repositories || []).map((r: any) => ({
    name: r.name,
    'Stability (%)': Math.round(r.stability_score * 100),
    'Regression Rate (%)': Math.round(r.regression_rate * 100),
  }));

  return (
    <div className="space-y-6">
      <div className="bg-[#101418] text-white rounded-lg p-4 border border-[#181E24] flex flex-wrap items-center justify-between gap-4">
        <div className="space-y-0.5">
          <div className="flex items-center gap-2">
            <span className="text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded bg-[#3B82F6]/20 text-[#93C5FD] border border-[#3B82F6]/40">
              Live Regression Demo
            </span>
            <span className="text-xs text-slate-400">Synthetic Multi-Tenant Codebase</span>
          </div>
          <p className="text-sm font-medium">
            Compare PR #204 (Cross-Org IDOR Regression) vs. PR #205 (AuthContext Protected)
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => onNavigate('review')}
            className="px-3 py-1.5 rounded bg-[#2563EB] text-white text-xs font-medium hover:bg-[#1D4ED8] transition flex items-center gap-1.5 cursor-pointer"
          >
            Inspect Change Review <ArrowRight className="w-3.5 h-3.5" />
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

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white border border-[#E2E6E9] rounded-lg p-4">
          <p className="text-xs text-[#68737D]">Connected Repositories</p>
          <p className="text-2xl font-semibold font-mono-num mt-1 text-[#18212B]">
            {kpis.connected_repositories}
          </p>
          <p className="text-[11px] text-[#68737D] mt-1">{kpis.reviewed_changes} PRs in review</p>
        </div>
        <div className="bg-white border border-[#E2E6E9] rounded-lg p-4">
          <p className="text-xs text-[#68737D]">Regressions Flagged</p>
          <p className="text-2xl font-semibold font-mono-num mt-1 text-[#C94B4B]">
            {kpis.potential_regressions_flagged}
          </p>
          <p className="text-[11px] text-[#C94B4B] mt-1 flex items-center gap-1">
            <ShieldAlert className="w-3 h-3" /> Memory-grounded alerts
          </p>
        </div>
        <div className="bg-white border border-[#E2E6E9] rounded-lg p-4">
          <p className="text-xs text-[#68737D]">Verified Fixes Retained</p>
          <p className="text-2xl font-semibold font-mono-num mt-1 text-[#159A78]">
            {kpis.verified_fixes}
          </p>
          <p className="text-[11px] text-[#159A78] mt-1 flex items-center gap-1">
            <CheckCircle2 className="w-3 h-3" /> {kpis.historical_incidents} total incidents
          </p>
        </div>
        <div className="bg-white border border-[#E2E6E9] rounded-lg p-4">
          <p className="text-xs text-[#68737D]">Pending Human Review</p>
          <p className="text-2xl font-semibold font-mono-num mt-1 text-[#18212B]">
            {kpis.pending_reviews}
          </p>
          <p className="text-[11px] text-[#68737D] mt-1">Approval required to merge</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 min-w-0">
        <div className="lg:col-span-2 min-w-0 bg-white border border-[#E2E6E9] rounded-lg p-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-sm font-semibold text-[#18212B]">
                Repository Stability &amp; Regression Posture
              </h2>
              <p className="text-xs text-[#68737D]">Recency-weighted stability across connected services</p>
            </div>
            <button
              onClick={() => onNavigate('repositories')}
              className="text-xs font-medium text-[#2563EB] hover:underline flex items-center gap-1 cursor-pointer"
            >
              View Repositories <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E6E9" />
                <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#68737D' }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#68737D' }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="Stability (%)" fill="#2563EB" radius={[3, 3, 0, 0]} isAnimationActive={false} />
                <Bar dataKey="Regression Rate (%)" fill="#D99A32" radius={[3, 3, 0, 0]} isAnimationActive={false} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-[#18212B]">Recent Learning Activity</h2>
            <Brain className="w-4 h-4 text-[#3B82F6]" />
          </div>
          <div className="space-y-2.5 text-xs">
            {(dash.recent_activity || []).slice(0, 5).map((a: any) => (
              <div key={a.id} className="p-2.5 rounded bg-[#F6F7F5] border border-[#E2E6E9]">
                <p className="font-medium text-[#18212B]">{a.action}</p>
                <p className="text-[#68737D] mt-0.5">
                  {a.actor} · {a.entity_type}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

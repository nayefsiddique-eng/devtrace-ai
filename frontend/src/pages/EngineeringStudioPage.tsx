import { useState } from 'react';
import { useMutation, useQuery } from '@tanstack/react-query';
import { Compass, Sparkles } from 'lucide-react';
import { api } from '../services/api';

export function EngineeringStudioPage() {
  const { data: repos } = useQuery({ queryKey: ['repositories'], queryFn: api.listRepositories });
  const [repoId, setRepoId] = useState('');
  const [title, setTitle] = useState('Add Multi-Tenant Export Microservice');
  const [proposedChange, setProposedChange] = useState(
    'Expose /api/exports endpoint scoped by organisation ID for CSV invoice downloads.'
  );
  const [constraints, setConstraints] = useState('Zero cross-tenant data leakage; preserve backward compatibility');

  const activeRepo = repoId || repos?.[0]?.id || '';

  const adviseMutation = useMutation({
    mutationFn: () =>
      api.adviseDecision({
        repo_id: activeRepo,
        title,
        proposed_change: proposedChange,
        constraints,
      }),
  });

  const advice = adviseMutation.data;

  return (
    <div className="space-y-6">
      <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4">
        <div className="flex items-center gap-2 border-b border-[#E2E6E9] pb-3">
          <Compass className="w-4 h-4 text-[#3B82F6]" />
          <h2 className="text-sm font-semibold text-[#18212B]">Engineering Decision Studio</h2>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 text-xs">
          <div className="min-w-0">
            <label className="block text-[#68737D] mb-1.5 font-medium">Target Repository</label>
            <select
              value={activeRepo}
              onChange={(e) => setRepoId(e.target.value)}
              className="w-full h-9 border border-[#E2E6E9] rounded px-3 bg-[#F6F7F5]"
            >
              {(repos || []).map((r) => (
                <option key={r.id} value={r.id}>
                  {r.name}
                </option>
              ))}
            </select>
          </div>
          <div className="min-w-0">
            <label className="block text-[#68737D] mb-1.5 font-medium">Decision / Proposal Title</label>
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full h-9 border border-[#E2E6E9] rounded px-3 bg-[#F6F7F5]"
            />
          </div>
          <div className="min-w-0">
            <label className="block text-[#68737D] mb-1.5 font-medium">Constraints</label>
            <input
              value={constraints}
              onChange={(e) => setConstraints(e.target.value)}
              className="w-full h-9 border border-[#E2E6E9] rounded px-3 bg-[#F6F7F5]"
            />
          </div>
        </div>

        <div className="text-xs">
          <label className="block text-[#68737D] mb-1.5 font-medium">Proposed Technical Change</label>
          <textarea
            rows={3}
            value={proposedChange}
            onChange={(e) => setProposedChange(e.target.value)}
            className="w-full border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
          />
        </div>

        <button
          onClick={() => adviseMutation.mutate()}
          disabled={adviseMutation.isPending || !activeRepo}
          className="px-4 py-2 rounded bg-[#2563EB] text-white text-xs font-medium hover:bg-[#1D4ED8] flex items-center gap-1.5 cursor-pointer"
        >
          <Sparkles className="w-3.5 h-3.5" />
          {adviseMutation.isPending ? 'Recalling ADRs & Incidents...' : 'Consult Engineering Memory'}
        </button>
      </div>

      {advice && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4 text-xs">
            <h3 className="text-sm font-semibold text-[#18212B]">Recommended Approach</h3>
            <p className="text-[#18212B] leading-relaxed bg-[#F6F7F5] p-3 rounded border border-[#E2E6E9]">
              {advice.recommended_approach}
            </p>
            <div>
              <p className="font-semibold text-[#18212B] mb-1">Failed Approaches to Avoid</p>
              <ul className="list-disc pl-4 space-y-1 text-[#C94B4B]">
                {advice.failed_approaches_to_avoid.map((f, i) => (
                  <li key={i}>{f}</li>
                ))}
              </ul>
            </div>
            <div>
              <p className="font-semibold text-[#18212B] mb-1">Suggested Regression Tests</p>
              <div className="flex flex-wrap gap-1.5">
                {advice.suggested_regression_tests.map((t) => (
                  <span key={t} className="font-mono-num px-2 py-0.5 rounded bg-slate-100 border border-[#E2E6E9]">
                    {t}
                  </span>
                ))}
              </div>
            </div>
          </div>

          <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-3 text-xs">
            <h3 className="text-sm font-semibold text-[#18212B]">Recalled Architectural Decisions (ADRs)</h3>
            {advice.historical_adrs_recalled.map((a) => (
              <div key={a.id} className="p-3 rounded border border-[#E2E6E9] space-y-1">
                <p className="font-semibold text-[#18212B]">{a.title}</p>
                <p className="text-[#68737D]">{a.decision}</p>
                <p className="text-[11px] text-[#159A78]">Status: {a.outcome_status}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

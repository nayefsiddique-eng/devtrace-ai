import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { GitBranch, Plus } from 'lucide-react';
import { api } from '../services/api';

export function RepositoriesPage() {
  const qc = useQueryClient();
  const { data: repos, isLoading } = useQuery({ queryKey: ['repositories'], queryFn: api.listRepositories });
  const [ghInput, setGhInput] = useState('');
  const [msg, setMsg] = useState('');

  const importMutation = useMutation({
    mutationFn: () => api.importGithubRepo(ghInput.trim()),
    onSuccess: (res) => {
      setMsg(`Imported ${res.full_name} (${res.imported_commits} recent commits).`);
      setGhInput('');
      qc.invalidateQueries({ queryKey: ['repositories'] });
    },
    onError: (err: any) => setMsg(`Import notice: ${err.message}`),
  });

  if (isLoading) {
    return <div className="h-48 bg-white border border-[#E2E6E9] rounded-lg animate-pulse" />;
  }

  return (
    <div className="space-y-6">
      <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-3">
        <div className="flex items-center gap-2">
          <GitBranch className="w-4 h-4 text-[#3B82F6]" />
          <h2 className="text-sm font-semibold text-[#18212B]">Connect GitHub Repository</h2>
        </div>
        <div className="flex flex-wrap gap-2">
          <input
            value={ghInput}
            onChange={(e) => setGhInput(e.target.value)}
            placeholder="owner/repository (e.g. fastapi/fastapi)"
            className="flex-1 min-w-[220px] text-xs border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
          />
          <button
            onClick={() => importMutation.mutate()}
            disabled={!ghInput.trim() || importMutation.isPending}
            className="px-4 py-2 rounded bg-[#2563EB] text-white text-xs font-medium hover:bg-[#1D4ED8] flex items-center gap-1.5 cursor-pointer disabled:opacity-60"
          >
            <Plus className="w-3.5 h-3.5" />
            {importMutation.isPending ? 'Importing...' : 'Import Repository'}
          </button>
        </div>
        {msg && <p className="text-xs text-[#68737D]">{msg}</p>}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {(repos || []).map((r) => (
          <div key={r.id} className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-3">
            <div className="flex items-start justify-between gap-2">
              <div>
                <h3 className="text-sm font-semibold text-[#18212B]">{r.name}</h3>
                <p className="text-xs font-mono-num text-[#68737D]">{r.full_name}</p>
              </div>
              <span className="text-[11px] px-2 py-0.5 rounded bg-[#F6F7F5] border border-[#E2E6E9]">
                {r.rehabilitation_status}
              </span>
            </div>
            <div className="grid grid-cols-3 gap-2 text-xs">
              <div className="p-2.5 rounded bg-[#F6F7F5]">
                <p className="text-[#68737D]">Stability</p>
                <p className="font-semibold font-mono-num text-[#159A78]">
                  {(r.stability_score * 100).toFixed(0)}%
                </p>
              </div>
              <div className="p-2.5 rounded bg-[#F6F7F5]">
                <p className="text-[#68737D]">Regressions</p>
                <p className="font-semibold font-mono-num text-[#D99A32]">
                  {(r.regression_rate * 100).toFixed(0)}%
                </p>
              </div>
              <div className="p-2.5 rounded bg-[#F6F7F5]">
                <p className="text-[#68737D]">Incidents</p>
                <p className="font-semibold font-mono-num">{r.total_incidents}</p>
              </div>
            </div>
            <p className="text-xs text-[#68737D]">{r.notes}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

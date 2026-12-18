import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { AlertTriangle, Check, CheckCircle2, ShieldAlert, Upload, X } from 'lucide-react';
import { MemoryTransparencyPanel } from '../components/MemoryTransparencyPanel';
import { api } from '../services/api';

export function ChangeReviewPage() {
  const qc = useQueryClient();
  const { data: reviews } = useQuery({ queryKey: ['reviews'], queryFn: api.listReviews });
  const { data: repos } = useQuery({ queryKey: ['repositories'], queryFn: api.listRepositories });
  const [selectedId, setSelectedId] = useState('');
  const activeId = selectedId || reviews?.[0]?.id || '';
  const activeReview = (reviews || []).find((r: any) => r.id === activeId);

  const { data: analysis, isLoading } = useQuery({
    queryKey: ['analyze-review', activeId],
    queryFn: () => api.analyzeReview(activeId),
    enabled: Boolean(activeId),
  });

  const [uploadMsg, setUploadMsg] = useState('');
  const [approvalMsg, setApprovalMsg] = useState('');

  const approveMutation = useMutation({
    mutationFn: (decision: 'approved' | 'changes_requested' | 'rejected') =>
      api.approveReview(activeId, {
        decision,
        actor: 'maya-new-engineer',
        note: 'Reviewed in Change Review',
      }),
    onSuccess: (res) => {
      const warns = res.preventive_warnings?.length
        ? ` Warnings: ${res.preventive_warnings.join(' ')}`
        : '';
      setApprovalMsg(`Review marked as ${res.status}.${warns}`);
      qc.invalidateQueries();
    },
    onError: (err: any) => setApprovalMsg(`Error: ${err.message}`),
  });

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    const repoId = repos?.[0]?.id;
    if (!file || !repoId) return;
    try {
      const res = await api.uploadCodeDiff(repoId, `Patch: ${file.name}`, file);
      setSelectedId(res.id);
      setUploadMsg(`Uploaded ${file.name}. Security flags: ${res.security_flags.length}`);
      qc.invalidateQueries({ queryKey: ['reviews'] });
    } catch (err: any) {
      setUploadMsg(`Upload error: ${err.message}`);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white border border-[#E2E6E9] rounded-lg p-4">
        <div className="flex flex-wrap items-center gap-2 min-w-0">
          <label className="text-xs font-medium text-[#68737D]">Pull Request:</label>
          <select
            value={activeId}
            onChange={(e) => {
              setSelectedId(e.target.value);
              setApprovalMsg('');
            }}
            className="text-xs border border-[#E2E6E9] rounded px-3 py-1.5 bg-[#F6F7F5] max-w-full truncate"
          >
            {(reviews || []).map((r: any) => (
              <option key={r.id} value={r.id}>
                {r.title} ({r.status})
              </option>
            ))}
          </select>
        </div>

        <label className="px-3 py-1.5 rounded border border-[#E2E6E9] bg-[#F6F7F5] hover:bg-slate-100 text-xs font-medium cursor-pointer flex items-center gap-1.5">
          <Upload className="w-3.5 h-3.5 text-[#3B82F6]" />
          Upload Code / Diff
          <input type="file" accept=".py,.ts,.tsx,.js,.diff,.patch,.txt" className="hidden" onChange={handleUpload} />
        </label>
      </div>

      {uploadMsg && (
        <div className="text-xs px-4 py-2 rounded bg-blue-50 border border-blue-200 text-[#2563EB]">
          {uploadMsg}
        </div>
      )}
      {approvalMsg && (
        <div className="text-xs px-4 py-2 rounded bg-amber-50 border border-amber-200 text-[#18212B]">
          {approvalMsg}
        </div>
      )}

      {isLoading || !analysis ? (
        <div className="h-48 bg-white border border-[#E2E6E9] rounded-lg animate-pulse" />
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <div className="space-y-5">
            <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4">
              <div className="flex flex-wrap items-start justify-between gap-2 border-b border-[#E2E6E9] pb-3">
                <div>
                  <h2 className="text-sm font-semibold text-[#18212B]">{analysis.title}</h2>
                  <p className="text-xs font-mono-num text-[#68737D]">
                    {analysis.repo_name} · {analysis.component_path}
                  </p>
                </div>
                {analysis.verdict === 'regression_flagged' ? (
                  <span className="inline-flex items-center gap-1 text-xs font-medium px-2.5 py-1 rounded bg-red-50 text-[#C94B4B] border border-red-200">
                    <ShieldAlert className="w-3.5 h-3.5" /> Regression Flagged ({analysis.risk_level})
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1 text-xs font-medium px-2.5 py-1 rounded bg-emerald-50 text-[#159A78] border border-emerald-200">
                    <CheckCircle2 className="w-3.5 h-3.5" /> {analysis.verdict.replace('_', ' ')}
                  </span>
                )}
              </div>

              <p className="text-xs text-[#18212B] leading-relaxed">{analysis.executive_summary}</p>

              {activeReview && (
                <pre className="text-[11px] font-mono-num bg-[#101418] text-slate-200 p-3.5 rounded overflow-x-auto">
                  {activeReview.diff_content}
                </pre>
              )}

              {analysis.avoid_failed_fixes.length > 0 && (
                <div className="p-3 rounded bg-amber-50/70 border border-amber-200 text-xs space-y-1">
                  <p className="font-semibold text-[#18212B] flex items-center gap-1.5">
                    <AlertTriangle className="w-3.5 h-3.5 text-[#D99A32]" /> Failed Fixes to Avoid
                  </p>
                  {analysis.avoid_failed_fixes.map((f, i) => (
                    <p key={i} className="text-[#68737D]">
                      {f}
                    </p>
                  ))}
                </div>
              )}

              {analysis.recommended_regression_tests.length > 0 && (
                <div className="text-xs space-y-1">
                  <p className="font-semibold text-[#18212B]">Recommended Regression Tests</p>
                  <div className="flex flex-wrap gap-1.5">
                    {analysis.recommended_regression_tests.map((t) => (
                      <span key={t} className="font-mono-num text-[11px] px-2 py-0.5 rounded bg-slate-100 border border-[#E2E6E9]">
                        {t}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              <div className="flex flex-wrap gap-2 pt-2 border-t border-[#E2E6E9]">
                <button
                  onClick={() => approveMutation.mutate('approved')}
                  className="px-3 py-1.5 rounded bg-[#159A78] text-white text-xs font-medium hover:bg-[#118264] flex items-center gap-1 cursor-pointer"
                >
                  <Check className="w-3.5 h-3.5" /> Approve Merge
                </button>
                <button
                  onClick={() => approveMutation.mutate('changes_requested')}
                  className="px-3 py-1.5 rounded border border-[#E2E6E9] text-xs text-[#D99A32] hover:bg-amber-50 cursor-pointer"
                >
                  Request Changes
                </button>
                <button
                  onClick={() => approveMutation.mutate('rejected')}
                  className="px-3 py-1.5 rounded border border-[#E2E6E9] text-xs text-[#C94B4B] hover:bg-red-50 flex items-center gap-1 cursor-pointer"
                >
                  <X className="w-3.5 h-3.5" /> Reject
                </button>
              </div>
            </div>
          </div>

          <MemoryTransparencyPanel memory={analysis.memory_transparency} />
        </div>
      )}
    </div>
  );
}

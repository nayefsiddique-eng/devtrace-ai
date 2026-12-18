import { useQuery } from '@tanstack/react-query';
import { CheckCircle2, ShieldAlert } from 'lucide-react';
import { api } from '../services/api';

export function RegressionIntelligencePage() {
  const { data: incidents, isLoading } = useQuery({ queryKey: ['incidents'], queryFn: api.listIncidents });

  if (isLoading) {
    return <div className="h-48 bg-white border border-[#E2E6E9] rounded-lg animate-pulse" />;
  }

  return (
    <div className="bg-white border border-[#E2E6E9] rounded-lg overflow-hidden">
      <div className="px-5 py-4 border-b border-[#E2E6E9]">
        <h2 className="text-sm font-semibold text-[#18212B]">Regression Intelligence &amp; Guardrail Patterns</h2>
        <p className="text-xs text-[#68737D]">
          Verified root causes, failed fixes to avoid, and regression tests actively enforced on new pull requests.
        </p>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-[#F6F7F5] text-[#68737D] border-b border-[#E2E6E9]">
            <tr>
              <th className="px-4 py-3 font-medium">Pattern Key</th>
              <th className="px-4 py-3 font-medium">Component</th>
              <th className="px-4 py-3 font-medium">Failed Fix to Avoid</th>
              <th className="px-4 py-3 font-medium">Regression Test</th>
              <th className="px-4 py-3 font-medium">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#E2E6E9]">
            {(incidents || []).map((inc: any) => (
              <tr key={inc.id}>
                <td className="px-4 py-3 font-mono-num text-[#2563EB] break-all max-w-[180px]">{inc.pattern_key}</td>
                <td className="px-4 py-3 font-mono-num break-all max-w-[180px]">{inc.component_path}</td>
                <td className="px-4 py-3 text-[#68737D] max-w-[240px]">{inc.failed_fix_attempted || '—'}</td>
                <td className="px-4 py-3 font-mono-num break-all max-w-[200px]">{inc.regression_test_name || '—'}</td>
                <td className="px-4 py-3">
                  {inc.feedback_status === 'resolved' ? (
                    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-emerald-50 text-[#159A78]">
                      <CheckCircle2 className="w-3 h-3" /> Resolved
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-amber-50 text-[#D99A32]">
                      <ShieldAlert className="w-3 h-3" /> {inc.feedback_status}
                    </span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

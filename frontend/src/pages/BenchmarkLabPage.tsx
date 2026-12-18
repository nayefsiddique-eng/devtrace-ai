import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { BarChart3, CheckCircle2, Play, XCircle } from 'lucide-react';
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api } from '../services/api';

export function BenchmarkLabPage() {
  const qc = useQueryClient();
  const { data, isLoading } = useQuery({ queryKey: ['benchmarks'], queryFn: api.getBenchmarks });

  const runMutation = useMutation({
    mutationFn: () =>
      api.runBenchmarks(['static_rules_only', 'stateless_llm', 'conventional_rag', 'hindsight_memory']),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['benchmarks'] }),
  });

  if (isLoading || !data) {
    return <div className="h-48 bg-white border border-[#E2E6E9] rounded-lg animate-pulse" />;
  }

  const runs = data.runs || [];
  const modes = ['static_rules_only', 'stateless_llm', 'conventional_rag', 'hindsight_memory'];
  const labels: Record<string, string> = {
    static_rules_only: 'Static Rules',
    stateless_llm: 'Stateless Review',
    conventional_rag: 'Conventional RAG',
    hindsight_memory: 'Hindsight Memory',
  };
  const summary = modes.map((m) => {
    const sub = runs.filter((r: any) => r.mode === m).slice(0, 32);
    const acc = sub.length ? Math.round((sub.filter((r: any) => r.correct).length / sub.length) * 100) : 0;
    const fps = sub.filter((r: any) => r.false_positive).length;
    return {
      mode: labels[m] || m,
      'Accuracy (%)': acc,
      'False Positives': fps,
    };
  });
  const latest = runs.slice(0, 20);

  return (
    <div className="space-y-6">
      <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <BarChart3 className="w-4 h-4 text-[#3B82F6]" />
            <h2 className="text-sm font-semibold text-[#18212B]">Four-Way Regression Benchmark Laboratory</h2>
          </div>
          <p className="text-xs text-[#68737D] mt-0.5">
            Measured across {data.scenarios?.length || 32} engineering scenarios (cross-framework regressions,
            protected lookalikes, obsolete fixes, and cold-start abstention).
          </p>
        </div>
        <button
          onClick={() => runMutation.mutate()}
          disabled={runMutation.isPending}
          className="px-4 py-2 rounded bg-[#2563EB] text-white text-xs font-medium hover:bg-[#1D4ED8] flex items-center gap-1.5 cursor-pointer"
        >
          <Play className="w-3.5 h-3.5" />
          {runMutation.isPending ? 'Running Suite...' : 'Re-Run Fresh Benchmark'}
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 min-w-0">
        <div className="min-w-0 bg-white border border-[#E2E6E9] rounded-lg p-5">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[#68737D] mb-4">
            Detection &amp; Abstention Accuracy (%)
          </h3>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={summary}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E6E9" />
                <XAxis dataKey="mode" interval={0} tick={{ fontSize: 10 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="Accuracy (%)" fill="#2563EB" radius={[3, 3, 0, 0]} isAnimationActive={false} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="min-w-0 bg-white border border-[#E2E6E9] rounded-lg p-5">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[#68737D] mb-4">
            False Positives on Protected Code (Lower is Better)
          </h3>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={summary}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E6E9" />
                <XAxis dataKey="mode" interval={0} tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="False Positives" fill="#D99A32" radius={[3, 3, 0, 0]} isAnimationActive={false} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="bg-white border border-[#E2E6E9] rounded-lg overflow-hidden">
        <div className="px-5 py-3 border-b border-[#E2E6E9]">
          <h3 className="text-sm font-semibold">Latest Benchmark Runs</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-[#F6F7F5] text-[#68737D] border-b border-[#E2E6E9]">
              <tr>
                <th className="px-4 py-3 font-medium">Scenario</th>
                <th className="px-4 py-3 font-medium">Mode</th>
                <th className="px-4 py-3 font-medium">Predicted</th>
                <th className="px-4 py-3 font-medium">Expected</th>
                <th className="px-4 py-3 font-medium">False Positive</th>
                <th className="px-4 py-3 font-medium">Result</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2E6E9]">
              {latest.map((r: any) => (
                <tr key={r.id}>
                  <td className="px-4 py-2.5 font-medium">{r.scenario_id}</td>
                  <td className="px-4 py-2.5 font-mono-num">{r.mode}</td>
                  <td className="px-4 py-2.5">{r.predicted_label}</td>
                  <td className="px-4 py-2.5">{r.expected_label}</td>
                  <td className="px-4 py-2.5">{r.false_positive ? 'Yes' : 'No'}</td>
                  <td className="px-4 py-2.5">
                    {r.correct ? (
                      <CheckCircle2 className="w-4 h-4 text-[#159A78]" />
                    ) : (
                      <XCircle className="w-4 h-4 text-[#C94B4B]" />
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { BarChart3, CheckCircle2, Play, XCircle } from 'lucide-react';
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

export function BenchmarkLabPage() {
  const qc = useQueryClient();
  const { data, isLoading } = useQuery({ queryKey: ['benchmarks'], queryFn: api.getBenchmarks });

  const runMutation = useMutation({
    mutationFn: () =>
      api.runBenchmarks(['price_only', 'stateless_tco', 'competitive_retrieval', 'hindsight_memory']),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['benchmarks'] }),
  });

  if (isLoading || !data) {
    return <div className="h-48 bg-white border border-[#E2E6E9] rounded-lg animate-pulse" />;
  }

  const runs = data.runs || [];
  const modes = ['price_only', 'stateless_tco', 'competitive_retrieval', 'hindsight_memory'];
  const labelMap: Record<string, string> = {
    price_only: 'Price-Only',
    stateless_tco: 'Stateless TCO',
    competitive_retrieval: 'Competitive Retrieval',
    hindsight_memory: 'Hindsight Memory',
  };
  const summary = modes.map((m) => {
    const subset = runs.filter((r: any) => r.mode === m).slice(0, 32);
    const acc = subset.length
      ? Math.round((subset.filter((r: any) => r.correct).length / subset.length) * 100)
      : 0;
    const avgErr = subset.length
      ? Math.round(subset.reduce((s: number, r: any) => s + r.cost_error_inr, 0) / subset.length)
      : 0;
    return {
      mode: labelMap[m] || m,
      'Accuracy (%)': acc,
      'Avg Cost Error (₹)': avgErr,
    };
  });
  const latest = runs.slice(0, 24);

  return (
    <div className="space-y-6">
      <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <BarChart3 className="w-4 h-4 text-[#159A78]" />
            <h2 className="text-sm font-semibold text-[#18212B]">
              Four-Way Intelligence Benchmark Laboratory
            </h2>
          </div>
          <p className="text-xs text-[#68737D] mt-0.5">
            Measured across {data.scenarios?.length || 32} independent scenarios comparing Price-Only,
            Stateless TCO, Competitive Retrieval, and Hindsight Memory.
          </p>
        </div>
        <button
          onClick={() => runMutation.mutate()}
          disabled={runMutation.isPending}
          className="px-4 py-2 rounded bg-[#159A78] text-white text-xs font-medium hover:bg-[#118264] flex items-center gap-1.5 cursor-pointer"
        >
          <Play className="w-3.5 h-3.5" />
          {runMutation.isPending ? 'Running Suite...' : 'Re-Run Fresh Benchmark'}
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 min-w-0">
        <div className="min-w-0 bg-white border border-[#E2E6E9] rounded-lg p-5">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[#68737D] mb-4">
            Decision Accuracy (%)
          </h3>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={summary}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E6E9" />
                <XAxis dataKey="mode" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="Accuracy (%)" fill="#159A78" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="min-w-0 bg-white border border-[#E2E6E9] rounded-lg p-5">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[#68737D] mb-4">
            Mean Cost Estimation Error (₹ — Lower is Better)
          </h3>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={summary}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E6E9" />
                <XAxis dataKey="mode" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="Avg Cost Error (₹)" fill="#D99A32" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="bg-white border border-[#E2E6E9] rounded-lg overflow-hidden">
        <div className="px-5 py-3 border-b border-[#E2E6E9]">
          <h3 className="text-sm font-semibold">Latest Recorded Benchmark Runs</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-[#F6F7F5] text-[#68737D] border-b border-[#E2E6E9]">
              <tr>
                <th className="px-4 py-3 font-medium">Scenario</th>
                <th className="px-4 py-3 font-medium">Mode</th>
                <th className="px-4 py-3 font-medium">Recommended</th>
                <th className="px-4 py-3 font-medium">Expected</th>
                <th className="px-4 py-3 font-medium">Cost Error</th>
                <th className="px-4 py-3 font-medium">Latency</th>
                <th className="px-4 py-3 font-medium">Result</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2E6E9]">
              {latest.map((r: any) => (
                <tr key={r.id}>
                  <td className="px-4 py-2.5 font-medium">{r.scenario_id}</td>
                  <td className="px-4 py-2.5 font-mono-num">{r.mode}</td>
                  <td className="px-4 py-2.5">{r.recommended_vendor}</td>
                  <td className="px-4 py-2.5">{r.expected_vendor}</td>
                  <td className="px-4 py-2.5 font-mono-num">₹{r.cost_error_inr.toLocaleString()}</td>
                  <td className="px-4 py-2.5 font-mono-num">{r.latency_ms} ms</td>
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

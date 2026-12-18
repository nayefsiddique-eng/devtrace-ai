import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Brain, Network, Search } from 'lucide-react';
import { MemoryTransparencyPanel } from '../components/MemoryTransparencyPanel';
import { api } from '../services/api';

export function MemoryExplorerPage() {
  const [query, setQuery] = useState('IDOR authentication regression test failed fix');
  const [submittedQ, setSubmittedQ] = useState(query);

  const { data, isLoading } = useQuery({
    queryKey: ['memory-explore', submittedQ],
    queryFn: () => api.exploreMemory(submittedQ),
  });

  const nodes = data?.graph?.nodes || [];
  const edges = data?.graph?.edges || [];

  return (
    <div className="space-y-6">
      <form
        onSubmit={(e) => {
          e.preventDefault();
          setSubmittedQ(query);
        }}
        className="bg-white border border-[#E2E6E9] rounded-lg p-4 flex flex-wrap gap-3 items-center"
      >
        <Brain className="w-4 h-4 text-[#3B82F6]" />
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search Hindsight engineering memory bank..."
          className="flex-1 min-w-[220px] text-xs border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
        />
        <button
          type="submit"
          className="px-4 py-2 rounded bg-[#101418] text-white text-xs font-medium hover:bg-[#181E24] flex items-center gap-1.5 cursor-pointer"
        >
          <Search className="w-3.5 h-3.5" /> Recall &amp; Reflect
        </button>
      </form>

      {isLoading || !data ? (
        <div className="h-48 bg-white border border-[#E2E6E9] rounded-lg animate-pulse" />
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <MemoryTransparencyPanel memory={data.memory_transparency} />

          <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4">
            <div className="flex items-center justify-between border-b border-[#E2E6E9] pb-3">
              <div className="flex items-center gap-2">
                <Network className="w-4 h-4 text-[#3B82F6]" />
                <h3 className="text-sm font-semibold text-[#18212B]">Engineering Provenance Graph</h3>
              </div>
              <span className="text-[11px] font-mono-num text-[#68737D]">
                {nodes.length} nodes · {edges.length} edges
              </span>
            </div>
            <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
              {nodes.map((n: any) => (
                <div key={n.id} className="p-2.5 rounded border border-[#E2E6E9] text-xs flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span
                      className={`w-2 h-2 rounded-full ${
                        n.type === 'organization'
                          ? 'bg-[#101418]'
                          : n.type === 'repository'
                          ? 'bg-[#2563EB]'
                          : 'bg-[#159A78]'
                      }`}
                    />
                    <span className="font-medium text-[#18212B]">{n.label}</span>
                  </div>
                  <span className="text-[11px] font-mono-num text-[#68737D]">
                    {n.type}
                    {n.status ? ` · ${n.status}` : ''}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

import { AlertTriangle, Brain, CheckCircle2, Clock, Database, ShieldAlert } from 'lucide-react';
import type { MemoryTransparencyPayload } from '../types';

export function MemoryTransparencyPanel({ memory }: { memory: MemoryTransparencyPayload }) {
  const confidenceBadge = {
    high: 'bg-emerald-50 text-[#159A78] border-emerald-200',
    medium: 'bg-amber-50 text-[#D99A32] border-amber-200',
    low: 'bg-amber-50 text-[#D99A32] border-amber-200',
    insufficient_evidence: 'bg-red-50 text-[#C94B4B] border-red-200',
  }[memory.confidence_level];

  return (
    <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#E2E6E9] pb-3">
        <div className="flex items-center gap-2">
          <Brain className="w-4 h-4 text-[#159A78]" />
          <h3 className="text-sm font-semibold text-[#18212B]">Hindsight Memory Transparency</h3>
          <span className="text-[11px] font-mono-num px-2 py-0.5 rounded bg-slate-100 text-[#68737D]">
            bank: {memory.bank_id}
          </span>
        </div>
        <div className="flex items-center gap-2">
          <span
            className={`text-[11px] font-medium px-2 py-0.5 rounded border ${
              memory.hindsight_connected
                ? 'bg-emerald-50 text-[#159A78] border-emerald-200'
                : 'bg-slate-100 text-[#68737D] border-[#E2E6E9]'
            }`}
          >
            <Database className="w-3 h-3 inline mr-1" />
            {memory.hindsight_connected ? 'Hindsight Live' : 'Verified DB Fallback'}
          </span>
          <span className={`text-[11px] font-medium px-2 py-0.5 rounded border ${confidenceBadge}`}>
            Confidence: {memory.confidence_level.replace('_', ' ')}
          </span>
        </div>
      </div>

      {memory.abstention_recommended && (
        <div className="flex items-start gap-2.5 p-3 rounded-md bg-red-50/70 border border-red-200 text-xs text-[#C94B4B]">
          <ShieldAlert className="w-4 h-4 shrink-0 mt-0.5" />
          <div>
            <p className="font-semibold">Abstention Recommended — Insufficient Evidence</p>
            <p className="mt-0.5 text-[#18212B]">{memory.abstention_reason}</p>
          </div>
        </div>
      )}

      {memory.contradictions_detected.length > 0 && (
        <div className="flex items-start gap-2.5 p-3 rounded-md bg-amber-50/70 border border-amber-200 text-xs">
          <AlertTriangle className="w-4 h-4 text-[#D99A32] shrink-0 mt-0.5" />
          <div>
            <p className="font-semibold text-[#18212B]">Contradictory Evidence & Rehabilitation Detected</p>
            {memory.contradictions_detected.map((c, idx) => (
              <p key={idx} className="mt-0.5 text-[#68737D]">
                {c}
              </p>
            ))}
          </div>
        </div>
      )}

      <div className="bg-[#F6F7F5] rounded-md p-3 border border-[#E2E6E9]">
        <p className="text-[11px] uppercase tracking-wider font-semibold text-[#68737D] mb-1">
          Reflect Synthesis
        </p>
        <p className="text-xs text-[#18212B] leading-relaxed">{memory.reflection_summary}</p>
      </div>

      <div>
        <p className="text-[11px] uppercase tracking-wider font-semibold text-[#68737D] mb-2">
          Retrieved Historical Memories ({memory.retrieved_memories.length})
        </p>
        {memory.retrieved_memories.length === 0 ? (
          <p className="text-xs text-[#68737D] italic">
            No historical memories found in this organisation&apos;s bank.
          </p>
        ) : (
          <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
            {memory.retrieved_memories.map((m) => (
              <div
                key={m.memory_id}
                className={`p-2.5 rounded border text-xs ${
                  m.contradicts_prior
                    ? 'border-amber-200 bg-amber-50/40'
                    : 'border-[#E2E6E9] bg-white'
                }`}
              >
                <div className="flex items-center justify-between gap-2 mb-1">
                  <span className="font-mono-num text-[11px] text-[#68737D] flex items-center gap-1">
                    <Clock className="w-3 h-3" />
                    {m.timestamp ? new Date(m.timestamp).toLocaleDateString() : 'Recorded'} · {m.source}
                  </span>
                  {m.contradicts_prior ? (
                    <span className="text-[10px] font-medium px-1.5 py-0.5 rounded bg-amber-100 text-[#D99A32]">
                      Rehabilitation Signal
                    </span>
                  ) : (
                    <span className="text-[10px] font-medium px-1.5 py-0.5 rounded bg-emerald-50 text-[#159A78] flex items-center gap-1">
                      <CheckCircle2 className="w-2.5 h-2.5" /> Verified
                    </span>
                  )}
                </div>
                <p className="text-[#18212B] leading-snug">{m.text}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

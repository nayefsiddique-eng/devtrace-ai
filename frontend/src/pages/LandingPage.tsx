import { ArrowRight, Brain, CheckCircle2, LineChart, ShieldCheck, Sparkles } from 'lucide-react';
import { BrandLogo } from '../components/BrandLogo';

export function LandingPage({ onLaunchWorkspace }: { onLaunchWorkspace: () => void }) {
  return (
    <div className="min-h-screen bg-[#F6F7F5] text-[#18212B]">
      <header className="border-b border-[#E2E6E9] bg-white">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <BrandLogo dark={false} />
          <div className="flex items-center gap-4">
            <span className="hidden sm:inline text-xs text-[#68737D]">
              Powered by Vectorize Hindsight
            </span>
            <button
              onClick={onLaunchWorkspace}
              className="px-4 py-2 rounded-md bg-[#101418] text-white text-xs font-medium hover:bg-[#181E24] transition flex items-center gap-1.5 cursor-pointer"
            >
              Launch Judge Workspace <ArrowRight className="w-3.5 h-3.5 text-[#159A78]" />
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-16 space-y-16">
        <section className="max-w-3xl space-y-5">
          <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded border border-[#E2E6E9] bg-white text-[11px] font-medium text-[#68737D]">
            <Sparkles className="w-3.5 h-3.5 text-[#159A78]" />
            Outcome-Aware Procurement &amp; Negotiation Intelligence
          </div>
          <h1 className="text-3xl sm:text-4xl font-semibold tracking-tight text-[#18212B] leading-tight">
            The cheapest quotation is rarely the cheapest decision.
          </h1>
          <p className="text-base text-[#68737D] leading-relaxed">
            NEGOTIA AI retains verified supplier outcomes, rework expenses, delivery delays, and negotiation
            history inside Vectorize Hindsight—transforming institutional memory into deterministic Total Cost
            of Ownership and adaptive supplier recommendations.
          </p>
          <div className="flex flex-wrap gap-3 pt-2">
            <button
              onClick={onLaunchWorkspace}
              className="px-5 py-2.5 rounded-md bg-[#159A78] text-white text-sm font-medium hover:bg-[#118264] transition flex items-center gap-2 cursor-pointer"
            >
              Enter Command Centre <ArrowRight className="w-4 h-4" />
            </button>
            <button
              onClick={onLaunchWorkspace}
              className="px-5 py-2.5 rounded-md bg-white border border-[#E2E6E9] text-[#18212B] text-sm font-medium hover:bg-slate-50 transition cursor-pointer"
            >
              Run 3-Stage Live Demo
            </button>
          </div>
        </section>

        <section className="grid md:grid-cols-3 gap-5">
          <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-2">
            <Brain className="w-5 h-5 text-[#159A78]" />
            <h2 className="text-sm font-semibold">Retain · Recall · Reflect</h2>
            <p className="text-xs text-[#68737D] leading-relaxed">
              Every verified purchase outcome is retained in an org-isolated Hindsight memory bank and recalled
              with temporal awareness when new bids arrive.
            </p>
          </div>
          <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-2">
            <LineChart className="w-5 h-5 text-[#159A78]" />
            <h2 className="text-sm font-semibold">Deterministic True Cost Engine</h2>
            <p className="text-xs text-[#68737D] leading-relaxed">
              Rework, late-delivery penalties, and warranty gaps are computed deterministically in Python—never
              left to LLM arithmetic.
            </p>
          </div>
          <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-2">
            <ShieldCheck className="w-5 h-5 text-[#159A78]" />
            <h2 className="text-sm font-semibold">Adaptive Rehabilitation &amp; Abstention</h2>
            <p className="text-xs text-[#68737D] leading-relaxed">
              Vendors who improve their manufacturing quality are rehabilitated by recent evidence; cold-start
              bids with zero history trigger explicit abstention.
            </p>
          </div>
        </section>

        <section className="bg-[#101418] text-white rounded-lg p-6 border border-[#181E24] flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="space-y-1.5">
            <p className="text-xs font-medium text-[#159A78] uppercase tracking-wider">
              Signature Demonstration Preview
            </p>
            <h3 className="text-lg font-semibold">
              Supplier A (₹45,000 + ₹14,000 hidden = ₹59,000) vs Supplier B (₹48,000 + ₹1,000 = ₹49,000)
            </h3>
            <p className="text-xs text-slate-400">
              Watch NEGOTIA AI prevent a ₹10,000 hidden-cost loss in Stage 1, retain a verified outcome in Stage 2,
              and rehabilitate Supplier A in Stage 3 when new evidence contradicts old failures.
            </p>
          </div>
          <button
            onClick={onLaunchWorkspace}
            className="shrink-0 px-4 py-2.5 rounded-md bg-[#159A78] text-white text-xs font-medium hover:bg-[#118264] transition flex items-center gap-1.5 cursor-pointer"
          >
            <CheckCircle2 className="w-4 h-4" /> Open Interactive Demo
          </button>
        </section>
      </main>
    </div>
  );
}

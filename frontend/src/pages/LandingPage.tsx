import { ArrowRight, Brain, CheckCircle2, GitBranch, ShieldAlert, Sparkles } from 'lucide-react';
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
              Launch Engineering Workspace <ArrowRight className="w-3.5 h-3.5 text-[#3B82F6]" />
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-16 space-y-16">
        <section className="max-w-3xl space-y-5">
          <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded border border-[#E2E6E9] bg-white text-[11px] font-medium text-[#68737D]">
            <Sparkles className="w-3.5 h-3.5 text-[#3B82F6]" />
            Adaptive Engineering Memory &amp; Regression Prevention
          </div>
          <h1 className="text-3xl sm:text-4xl font-semibold tracking-tight text-[#18212B] leading-tight">
            Every bug fixed becomes a lesson remembered.
          </h1>
          <p className="text-base text-[#68737D] leading-relaxed">
            DEVTRACE AI retains verified software incidents, root causes, failed fixes, and architectural
            decisions inside Vectorize Hindsight—catching subtle security and logic regressions in new pull
            requests while distinguishing properly protected code from true vulnerabilities.
          </p>
          <div className="flex flex-wrap gap-3 pt-2">
            <button
              onClick={onLaunchWorkspace}
              className="px-5 py-2.5 rounded-md bg-[#2563EB] text-white text-sm font-medium hover:bg-[#1D4ED8] transition flex items-center gap-2 cursor-pointer"
            >
              Open Command Centre <ArrowRight className="w-4 h-4" />
            </button>
            <button
              onClick={onLaunchWorkspace}
              className="px-5 py-2.5 rounded-md bg-white border border-[#E2E6E9] text-[#18212B] text-sm font-medium hover:bg-slate-50 transition cursor-pointer"
            >
              Inspect Live IDOR Regression Demo
            </button>
          </div>
        </section>

        <section className="grid md:grid-cols-3 gap-5">
          <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-2">
            <Brain className="w-5 h-5 text-[#3B82F6]" />
            <h2 className="text-sm font-semibold">Retain · Recall · Reflect</h2>
            <p className="text-xs text-[#68737D] leading-relaxed">
              Verified incident resolutions and ADRs are retained in org-isolated Hindsight banks so new
              engineers inherit institutional lessons immediately.
            </p>
          </div>
          <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-2">
            <ShieldAlert className="w-5 h-5 text-[#3B82F6]" />
            <h2 className="text-sm font-semibold">Context-Aware Regression Guard</h2>
            <p className="text-xs text-[#68737D] leading-relaxed">
              Combines safe static analysis (never executing imported code) with Hindsight memory to flag
              reintroduced IDORs without false-positiving protected handlers.
            </p>
          </div>
          <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-2">
            <GitBranch className="w-5 h-5 text-[#159A78]" />
            <h2 className="text-sm font-semibold">Failed-Fix Memory &amp; Abstention</h2>
            <p className="text-xs text-[#68737D] leading-relaxed">
              Warns teams away from patches that previously failed under similar constraints and explicitly
              abstains when repository history is empty.
            </p>
          </div>
        </section>

        <section className="bg-[#101418] text-white rounded-lg p-6 border border-[#181E24] flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="space-y-1.5">
            <p className="text-xs font-medium text-[#3B82F6] uppercase tracking-wider">
              Signature Demonstration Scenario
            </p>
            <h3 className="text-lg font-semibold">
              PR #204 (Unauthenticated X-Org-Id Regression) vs. PR #205 (AuthContext Protected)
            </h3>
            <p className="text-xs text-slate-400">
              See DEVTRACE AI recall a historical cross-org IDOR, warn against a failed regex-only fix,
              recommend a targeted pytest, and clear PR #205 without false positives.
            </p>
          </div>
          <button
            onClick={onLaunchWorkspace}
            className="shrink-0 px-4 py-2.5 rounded-md bg-[#2563EB] text-white text-xs font-medium hover:bg-[#1D4ED8] transition flex items-center gap-1.5 cursor-pointer"
          >
            <CheckCircle2 className="w-4 h-4 text-[#159A78]" /> Launch Demo Workspace
          </button>
        </section>
      </main>
    </div>
  );
}

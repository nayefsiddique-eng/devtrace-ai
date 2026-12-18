import { useState } from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AnimatePresence, motion } from 'framer-motion';
import {
  BarChart3,
  Brain,
  Building2,
  ClipboardCheck,
  FileSpreadsheet,
  Handshake,
  History,
  LayoutDashboard,
  Menu,
  Settings,
  UserCheck,
} from 'lucide-react';
import { BrandLogo } from './components/BrandLogo';
import { BenchmarkLabPage } from './pages/BenchmarkLabPage';
import { CommitmentsPage } from './pages/CommitmentsPage';
import { HistoryPage } from './pages/HistoryPage';
import { LandingPage } from './pages/LandingPage';
import { MemoryExplorerPage } from './pages/MemoryExplorerPage';
import { NegotiationStudioPage } from './pages/NegotiationStudioPage';
import { OverviewPage } from './pages/OverviewPage';
import { QuotationsPage } from './pages/QuotationsPage';
import { SettingsPage } from './pages/SettingsPage';
import { VendorsPage } from './pages/VendorsPage';
import { getOrgId } from './services/api';

const queryClient = new QueryClient({
  defaultOptions: { queries: { staleTime: 10_000, retry: 1 } },
});

const NAV_ITEMS = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'quotations', label: 'Quotations', icon: FileSpreadsheet },
  { id: 'vendors', label: 'Vendors', icon: Building2 },
  { id: 'negotiation', label: 'Negotiation Studio', icon: Handshake },
  { id: 'commitments', label: 'Commitments', icon: ClipboardCheck },
  { id: 'history', label: 'Procurement History', icon: History },
  { id: 'memory', label: 'Memory Intelligence', icon: Brain },
  { id: 'benchmarks', label: 'Benchmark Lab', icon: BarChart3 },
  { id: 'settings', label: 'Settings', icon: Settings },
];

function WorkspaceShell({ onBackToLanding }: { onBackToLanding: () => void }) {
  const [activeTab, setActiveTab] = useState('overview');
  const [collapsed, setCollapsed] = useState(() =>
    typeof window !== 'undefined' ? window.innerWidth < 900 : false
  );
  const [manager, setManager] = useState('rohan-new-lead');

  const renderPage = () => {
    switch (activeTab) {
      case 'overview':
        return <OverviewPage onNavigate={setActiveTab} />;
      case 'quotations':
        return <QuotationsPage />;
      case 'vendors':
        return <VendorsPage />;
      case 'negotiation':
        return <NegotiationStudioPage />;
      case 'commitments':
        return <CommitmentsPage />;
      case 'history':
        return <HistoryPage />;
      case 'memory':
        return <MemoryExplorerPage />;
      case 'benchmarks':
        return <BenchmarkLabPage />;
      case 'settings':
        return <SettingsPage />;
      default:
        return <OverviewPage onNavigate={setActiveTab} />;
    }
  };

  const currentItem = NAV_ITEMS.find((i) => i.id === activeTab) || NAV_ITEMS[0];

  return (
    <div className="min-h-screen flex bg-[#F6F7F5] text-[#18212B]">
      {/* Dark Obsidian Sidebar */}
      <aside
        className={`${
          collapsed ? 'w-16' : 'w-60'
        } bg-[#101418] text-slate-200 flex flex-col border-r border-[#181E24] transition-all duration-200 shrink-0`}
      >
        <div className="h-14 px-4 flex items-center justify-between border-b border-[#181E24]">
          {!collapsed && (
            <button onClick={onBackToLanding} className="cursor-pointer text-left">
              <BrandLogo dark />
            </button>
          )}
          <button
            onClick={() => setCollapsed(!collapsed)}
            aria-label="Toggle sidebar"
            className="p-1.5 rounded hover:bg-[#181E24] text-slate-400 hover:text-white cursor-pointer"
          >
            <Menu className="w-4 h-4" />
          </button>
        </div>

        <nav className="flex-1 py-3 px-2 space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`w-full flex items-center gap-3 px-3 py-2 rounded-md text-xs font-medium transition cursor-pointer ${
                  active
                    ? 'bg-[#181E24] text-white border-l-2 border-[#159A78]'
                    : 'text-slate-400 hover:text-white hover:bg-[#181E24]/60'
                }`}
              >
                <Icon className={`w-4 h-4 shrink-0 ${active ? 'text-[#159A78]' : ''}`} />
                {!collapsed && <span className="truncate">{item.label}</span>}
              </button>
            );
          })}
        </nav>

        {!collapsed && (
          <div className="p-3 border-t border-[#181E24] text-[11px] text-slate-400">
            <p className="font-medium text-slate-300">Org Bank</p>
            <p className="font-mono-num truncate">{getOrgId()}</p>
          </div>
        )}
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0 overflow-x-hidden">
        <header className="h-14 bg-white border-b border-[#E2E6E9] px-6 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <h1 className="text-sm font-semibold text-[#18212B]">{currentItem.label}</h1>
          </div>

          <div className="flex items-center gap-3 text-xs">
            <div className="flex items-center gap-1.5 px-2.5 py-1 rounded bg-[#F6F7F5] border border-[#E2E6E9]">
              <UserCheck className="w-3.5 h-3.5 text-[#159A78]" />
              <span className="text-[#68737D]">Manager:</span>
              <select
                value={manager}
                onChange={(e) => setManager(e.target.value)}
                className="bg-transparent font-medium text-[#18212B] focus:outline-none cursor-pointer"
              >
                <option value="rohan-new-lead">Rohan (New Hire — Inherits Memory)</option>
                <option value="ananya-prev-lead">Ananya (Previous Lead)</option>
              </select>
            </div>
          </div>
        </header>

        <main className="flex-1 p-6 max-w-7xl w-full mx-auto">
          <AnimatePresence mode="wait">
            <motion.div
              key={activeTab}
              initial={{ opacity: 0, y: 4 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.15 }}
            >
              {renderPage()}
            </motion.div>
          </AnimatePresence>
        </main>
      </div>
    </div>
  );
}

export default function App() {
  const [showWorkspace, setShowWorkspace] = useState(false);

  return (
    <QueryClientProvider client={queryClient}>
      {showWorkspace ? (
        <WorkspaceShell onBackToLanding={() => setShowWorkspace(false)} />
      ) : (
        <LandingPage onLaunchWorkspace={() => setShowWorkspace(true)} />
      )}
    </QueryClientProvider>
  );
}

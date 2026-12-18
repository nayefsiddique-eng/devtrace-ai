import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Building, Server, Shield } from 'lucide-react';
import { api, getOrgId, getRole, setOrgId, setRole } from '../services/api';

export function SettingsPage() {
  const qc = useQueryClient();
  const { data: settings } = useQuery({ queryKey: ['settings'], queryFn: api.getSettings });
  const { data: health } = useQuery({ queryKey: ['health'], queryFn: api.health });
  const [orgInput, setOrgInput] = useState(getOrgId());
  const [roleInput, setRoleInput] = useState<'procurement_lead' | 'viewer'>(getRole());

  const handleOrgSwitch = (e: React.FormEvent) => {
    e.preventDefault();
    if (!orgInput.trim()) return;
    setOrgId(orgInput.trim());
    setRole(roleInput);
    qc.invalidateQueries();
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4">
          <div className="flex items-center gap-2 border-b border-[#E2E6E9] pb-3">
            <Building className="w-4 h-4 text-[#159A78]" />
            <h2 className="text-sm font-semibold">Organisation Isolation &amp; Institutional Memory</h2>
          </div>
          <p className="text-xs text-[#68737D]">
            Switch organisation ID to verify strict memory bank isolation, or keep the current organisation
            while changing managers to demonstrate institutional memory retention.
          </p>
          <form onSubmit={handleOrgSwitch} className="flex flex-wrap gap-2">
            <input
              value={orgInput}
              onChange={(e) => setOrgInput(e.target.value)}
              className="flex-1 min-w-[160px] text-xs border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
            />
            <select
              value={roleInput}
              onChange={(e) => setRoleInput(e.target.value as 'procurement_lead' | 'viewer')}
              className="text-xs border border-[#E2E6E9] rounded px-2.5 py-2 bg-[#F6F7F5]"
            >
              <option value="procurement_lead">procurement_lead</option>
              <option value="viewer">viewer (Read-Only)</option>
            </select>
            <button
              type="submit"
              className="px-4 py-2 rounded bg-[#101418] text-white text-xs font-medium hover:bg-[#181E24] cursor-pointer"
            >
              Apply Session
            </button>
          </form>
        </div>

        <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-3 text-xs">
          <div className="flex items-center gap-2 border-b border-[#E2E6E9] pb-3">
            <Server className="w-4 h-4 text-[#159A78]" />
            <h2 className="text-sm font-semibold">Integration Health</h2>
          </div>
          <div className="flex justify-between">
            <span className="text-[#68737D]">Hindsight Endpoint:</span>
            <span className="font-mono-num">{health?.hindsight_base_url || '...'}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-[#68737D]">Hindsight Status:</span>
            <span className="font-medium text-[#159A78]">{health?.hindsight_status || '...'}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-[#68737D]">Memory Bank ID:</span>
            <span className="font-mono-num">{settings?.hindsight_bank_id || '...'}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-[#68737D]">LLM Provider:</span>
            <span className="font-mono-num">
              {settings?.llm_provider} ({settings?.llm_model}) ·{' '}
              {settings?.llm_configured ? 'Key Configured' : 'Deterministic Mode'}
            </span>
          </div>
        </div>
      </div>

      <div className="bg-white border border-[#E2E6E9] rounded-lg overflow-hidden">
        <div className="px-5 py-3 border-b border-[#E2E6E9] flex items-center gap-2">
          <Shield className="w-4 h-4 text-[#159A78]" />
          <h3 className="text-sm font-semibold">Security &amp; Decision Audit Log</h3>
        </div>
        <div className="divide-y divide-[#E2E6E9] max-h-72 overflow-y-auto">
          {(settings?.audit_logs || []).map((a: any) => (
            <div key={a.id} className="px-5 py-2.5 text-xs flex items-center justify-between gap-3">
              <div>
                <span className="font-medium text-[#18212B]">{a.action}</span>{' '}
                <span className="text-[#68737D]">
                  by {a.actor} on {a.entity_type}:{a.entity_id}
                </span>
              </div>
              <span className="font-mono-num text-[11px] text-[#68737D]">
                {a.created_at ? new Date(a.created_at).toLocaleString() : ''}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

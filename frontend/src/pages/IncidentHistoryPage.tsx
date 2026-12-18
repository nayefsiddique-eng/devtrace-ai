import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { PlusCircle } from 'lucide-react';
import { api } from '../services/api';

export function IncidentHistoryPage() {
  const qc = useQueryClient();
  const { data: incidents } = useQuery({ queryKey: ['incidents'], queryFn: api.listIncidents });
  const { data: repos } = useQuery({ queryKey: ['repositories'], queryFn: api.listRepositories });

  const [repoId, setRepoId] = useState('');
  const [title, setTitle] = useState('Unauthenticated Export Endpoint Fixed');
  const [componentPath, setComponentPath] = useState('billing/api/export_routes.py');
  const [patternKey, setPatternKey] = useState('idor_unauthenticated_org_header');
  const [rootCause, setRootCause] = useState('Client-supplied X-Org-Id header accepted without AuthContext binding.');
  const [verifiedFix, setVerifiedFix] = useState('Added Depends(get_auth_context) and enforced auth.org_id.');
  const [testName, setTestName] = useState('test_billing_export_blocks_spoofed_org_403');
  const [feedbackStatus, setFeedbackStatus] = useState('resolved');
  const [msg, setMsg] = useState('');

  const activeRepo = repoId || repos?.[0]?.id || '';

  const recordMutation = useMutation({
    mutationFn: () =>
      api.recordIncident({
        repo_id: activeRepo,
        component_path: componentPath,
        title,
        incident_type: 'security',
        severity: 'critical',
        pattern_key: patternKey,
        root_cause: rootCause,
        verified_fix: verifiedFix,
        regression_test_name: testName,
        feedback_status: feedbackStatus,
        verified_by: 'maya-new-engineer',
      }),
    onSuccess: (res) => {
      setMsg(
        `Feedback '${feedbackStatus}' recorded (Memory ID: ${res.hindsight_memory_id || 'not retained'}). ` +
          `Repo stability updated to ${(res.updated_stability_score * 100).toFixed(0)}%.`
      );
      qc.invalidateQueries();
    },
    onError: (err: any) => setMsg(`Error: ${err.message}`),
  });

  return (
    <div className="space-y-6">
      <div className="bg-white border border-[#E2E6E9] rounded-lg p-5 space-y-4">
        <div className="flex items-center gap-2 border-b border-[#E2E6E9] pb-3">
          <PlusCircle className="w-4 h-4 text-[#3B82F6]" />
          <h2 className="text-sm font-semibold text-[#18212B]">
            Feedback &amp; Outcome Centre (Verified Outcome-to-Memory Pipeline)
          </h2>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
          <div>
            <label className="block text-[#68737D] mb-1">Repository</label>
            <select
              value={activeRepo}
              onChange={(e) => setRepoId(e.target.value)}
              className="w-full border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
            >
              {(repos || []).map((r) => (
                <option key={r.id} value={r.id}>
                  {r.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-[#68737D] mb-1">Component Path</label>
            <input
              value={componentPath}
              onChange={(e) => setComponentPath(e.target.value)}
              className="w-full border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
            />
          </div>
          <div>
            <label className="block text-[#68737D] mb-1">Engineer Feedback Status</label>
            <select
              value={feedbackStatus}
              onChange={(e) => setFeedbackStatus(e.target.value)}
              className="w-full border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
            >
              <option value="resolved">resolved (Retains in Hindsight)</option>
              <option value="confirmed">confirmed (Retains in Hindsight)</option>
              <option value="false_positive">false_positive (Not Retained)</option>
              <option value="not_applicable">not_applicable (Not Retained)</option>
              <option value="requires_investigation">requires_investigation (Not Retained)</option>
            </select>
          </div>
          <div>
            <label className="block text-[#68737D] mb-1">Incident Title</label>
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
            />
          </div>
          <div>
            <label className="block text-[#68737D] mb-1">Verified Fix</label>
            <input
              value={verifiedFix}
              onChange={(e) => setVerifiedFix(e.target.value)}
              className="w-full border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
            />
          </div>
          <div>
            <label className="block text-[#68737D] mb-1">Regression Test</label>
            <input
              value={testName}
              onChange={(e) => setTestName(e.target.value)}
              className="w-full border border-[#E2E6E9] rounded px-3 py-2 bg-[#F6F7F5]"
            />
          </div>
        </div>

        <button
          onClick={() => recordMutation.mutate()}
          disabled={recordMutation.isPending}
          className="px-4 py-2 rounded bg-[#2563EB] text-white text-xs font-medium hover:bg-[#1D4ED8] cursor-pointer"
        >
          {recordMutation.isPending ? 'Saving...' : 'Submit Verified Engineering Outcome'}
        </button>
        {msg && <div className="text-xs p-3 rounded bg-emerald-50 border border-emerald-200 text-[#159A78]">{msg}</div>}
      </div>

      <div className="bg-white border border-[#E2E6E9] rounded-lg overflow-hidden">
        <div className="px-5 py-3 border-b border-[#E2E6E9]">
          <h3 className="text-sm font-semibold">Incident &amp; Remediation Log</h3>
        </div>
        <div className="divide-y divide-[#E2E6E9]">
          {(incidents || []).map((inc: any) => (
            <div key={inc.id} className="px-5 py-3 text-xs flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="font-medium text-[#18212B]">
                  [{inc.repo_name}] {inc.title}
                </p>
                <p className="text-[#68737D]">{inc.verified_fix || inc.root_cause}</p>
              </div>
              <span className="font-mono-num text-[11px] px-2 py-0.5 rounded bg-[#F6F7F5] text-[#68737D]">
                {inc.feedback_status} · {inc.hindsight_memory_id || 'unretained'}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

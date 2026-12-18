import { useQuery } from '@tanstack/react-query';
import { AlertTriangle, CheckCircle2, Clock } from 'lucide-react';
import { api } from '../services/api';

export function CommitmentsPage() {
  const { data: commitments, isLoading } = useQuery({
    queryKey: ['commitments'],
    queryFn: api.listCommitments,
  });

  if (isLoading) {
    return <div className="h-48 bg-white border border-[#E2E6E9] rounded-lg animate-pulse" />;
  }

  return (
    <div className="bg-white border border-[#E2E6E9] rounded-lg overflow-hidden">
      <div className="px-5 py-4 border-b border-[#E2E6E9]">
        <h2 className="text-sm font-semibold text-[#18212B]">Commitment Intelligence Tracker</h2>
        <p className="text-xs text-[#68737D]">
          Comparing supplier promises (delivery, warranty, quality) against verified receiving outcomes.
        </p>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-[#F6F7F5] text-[#68737D] border-b border-[#E2E6E9]">
            <tr>
              <th className="px-4 py-3 font-medium">Supplier</th>
              <th className="px-4 py-3 font-medium">Type</th>
              <th className="px-4 py-3 font-medium">Promised</th>
              <th className="px-4 py-3 font-medium">Verified Actual</th>
              <th className="px-4 py-3 font-medium">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#E2E6E9]">
            {(commitments || []).map((c: any) => (
              <tr key={c.id}>
                <td className="px-4 py-3 font-medium text-[#18212B]">{c.vendor_name}</td>
                <td className="px-4 py-3 capitalize">{c.commitment_type}</td>
                <td className="px-4 py-3">{c.promised_value}</td>
                <td className="px-4 py-3 text-[#68737D]">{c.verified_value || 'Pending verification'}</td>
                <td className="px-4 py-3">
                  {c.status === 'fulfilled' && (
                    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-emerald-50 text-[#159A78]">
                      <CheckCircle2 className="w-3 h-3" /> Fulfilled
                    </span>
                  )}
                  {c.status === 'violated' && (
                    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-red-50 text-[#C94B4B]">
                      <AlertTriangle className="w-3 h-3" /> Violated
                    </span>
                  )}
                  {c.status === 'pending' && (
                    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-amber-50 text-[#D99A32]">
                      <Clock className="w-3 h-3" /> Pending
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

export default function IssuesTable({ issues, selectedIssue, onSelectIssue, onInvestigate, investigating, loading }) {
  if (loading) {
    return <div className="h-64 animate-pulse rounded-[2rem] bg-white/80 shadow-glow" />;
  }

  return (
    <section className="rounded-[2rem] border border-slate-200/80 bg-white/90 p-6 shadow-glow backdrop-blur">
      <div className="flex flex-col gap-2 border-b border-slate-200 pb-4">
        <p className="text-sm font-semibold uppercase tracking-[0.24em] text-cyan-700">Issues</p>
        <h2 className="text-2xl font-semibold text-slate-900">Shipment exceptions from Excel data</h2>
      </div>

      <div className="mt-6 overflow-hidden rounded-2xl border border-slate-200">
        <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase tracking-[0.18em] text-slate-500">
            <tr>
              <th className="px-4 py-3">Shipment</th>
              <th className="px-4 py-3">Dispatch</th>
              <th className="px-4 py-3">Origin</th>
              <th className="px-4 py-3">Destination</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Delay Hrs</th>
              <th className="px-4 py-3 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 bg-white">
            {issues.length === 0 ? (
              <tr>
                <td className="px-4 py-8 text-slate-500" colSpan="7">
                  No issues found for the selected period.
                </td>
              </tr>
            ) : (
              issues.map((issue) => {
                const isSelected = selectedIssue?.shipment_id === issue.shipment_id;
                return (
                  <tr
                    key={`${issue.shipment_id}-${issue.dispatch_time || 'na'}`}
                    onClick={() => onSelectIssue(issue)}
                    className={`cursor-pointer transition hover:bg-cyan-50 ${isSelected ? 'bg-cyan-50' : ''}`}
                  >
                    <td className="px-4 py-3 font-medium text-slate-900">{issue.shipment_id || '-'}</td>
                    <td className="px-4 py-3 text-slate-700">{issue.dispatch_time ? new Date(issue.dispatch_time).toLocaleString() : '-'}</td>
                    <td className="px-4 py-3 text-slate-700">{issue.origin_warehouse_name || issue.origin_city || issue.origin_warehouse_id || '-'}</td>
                    <td className="px-4 py-3 text-slate-700">{issue.destination_warehouse_name || issue.destination_city || issue.destination_warehouse_id || '-'}</td>
                    <td className="px-4 py-3 text-slate-700">{issue.status || '-'}</td>
                    <td className="px-4 py-3 text-slate-700">{issue.delay_hours ?? '-'}</td>
                    <td className="px-4 py-3 text-right">
                      <button
                        type="button"
                        onClick={(event) => {
                          event.stopPropagation();
                          onSelectIssue(issue);
                          onInvestigate(issue);
                        }}
                        disabled={investigating}
                        className="inline-flex items-center rounded-full bg-slate-950 px-4 py-2 text-xs font-semibold uppercase tracking-[0.18em] text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-70"
                      >
                        Investigate
                      </button>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}

export default function InvestigationReport({ report, open, onClose }) {
  if (!open || !report) {
    return null;
  }

  return (
    <div className="fixed inset-0 z-40 flex justify-end bg-slate-950/30 backdrop-blur-sm">
      <aside className="h-full w-full max-w-2xl overflow-y-auto border-l border-slate-200 bg-white p-6 shadow-glow">
        <div className="flex items-start justify-between gap-4 border-b border-slate-200 pb-4">
          <div>
            <p className="text-sm font-semibold uppercase tracking-[0.24em] text-cyan-700">AI Investigation Report</p>
            <h2 className="mt-2 text-2xl font-semibold text-slate-900">Shipment root cause analysis</h2>
          </div>
          <button type="button" onClick={onClose} className="rounded-full border border-slate-200 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50">
            Close
          </button>
        </div>

        <div className="mt-6 grid gap-4 lg:grid-cols-2">
          <MetricPanel label="Anomaly" value={report.anomaly} />
          <MetricPanel label="Root Cause" value={report.root_cause} />
          <MetricPanel label="Confidence Score" value={`${report.confidence_score}%`} />
          <MetricPanel label="Shipment Context" value={report.shipment_context || '-'} />
          <MetricPanel
            label="Recommendations"
            value={Array.isArray(report.recommendations) ? report.recommendations.join(' • ') : String(report.recommendations || '-')}
          />
          <MetricPanel label="Escalation Status" value={report.escalation_status || '-'} />
          <MetricPanel
            label="Supporting Evidence"
            value={Array.isArray(report.supporting_evidence) ? report.supporting_evidence.join(' • ') : String(report.supporting_evidence || '-')}
          />
        </div>
      </aside>
    </div>
  );
}

function MetricPanel({ label, value }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-slate-50 p-5">
      <div className="text-xs font-semibold uppercase tracking-[0.2em] text-slate-500">{label}</div>
      <div className="mt-3 text-sm leading-6 text-slate-800">{value}</div>
    </div>
  );
}

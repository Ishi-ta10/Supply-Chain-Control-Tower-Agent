export default function KpiCard({ label, value, accent = 'slate' }) {
  const accentStyles = {
    slate: 'from-slate-900 to-slate-700 text-white',
    cyan: 'from-cyan-600 to-sky-500 text-white',
    emerald: 'from-emerald-600 to-teal-500 text-white',
    amber: 'from-amber-500 to-orange-500 text-white',
  };

  return (
    <div className={`rounded-3xl bg-gradient-to-br ${accentStyles[accent]} p-6 shadow-glow`}>
      <div className="text-sm uppercase tracking-[0.22em] text-white/75">{label}</div>
      <div className="mt-4 text-4xl font-semibold">{value}</div>
    </div>
  );
}

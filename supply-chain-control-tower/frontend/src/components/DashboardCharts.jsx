import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Legend,
} from 'recharts';

const COLORS = ['#0f172a', '#0284c7', '#14b8a6', '#f59e0b', '#ef4444', '#8b5cf6'];

function ChartCard({ title, subtitle, children }) {
  return (
    <section className="rounded-[2rem] border border-slate-200/80 bg-white/90 p-6 shadow-glow backdrop-blur">
      <div className="mb-4 border-b border-slate-200 pb-4">
        <p className="text-sm font-semibold uppercase tracking-[0.24em] text-cyan-700">{subtitle}</p>
        <h2 className="mt-2 text-2xl font-semibold text-slate-900">{title}</h2>
      </div>
      <div className="h-[340px]">{children}</div>
    </section>
  );
}

export function TrendChart({ data }) {
  return (
    <ChartCard subtitle="Shipment Trend" title="Daily shipment volume">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="date" tick={{ fill: '#64748b', fontSize: 12 }} axisLine={false} tickLine={false} minTickGap={24} />
          <YAxis tick={{ fill: '#64748b', fontSize: 12 }} axisLine={false} tickLine={false} allowDecimals={false} />
          <Tooltip
            contentStyle={{ borderRadius: 16, border: '1px solid #e2e8f0', boxShadow: '0 20px 60px rgba(15, 23, 42, 0.12)' }}
            labelStyle={{ color: '#0f172a', fontWeight: 600 }}
          />
          <Line type="monotone" dataKey="shipments" stroke="#0ea5e9" strokeWidth={3} dot={{ r: 3 }} activeDot={{ r: 6 }} />
        </LineChart>
      </ResponsiveContainer>
    </ChartCard>
  );
}

export function StatusChart({ data }) {
  return (
    <ChartCard subtitle="Shipment Status" title="Status distribution">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="name" tick={{ fill: '#64748b', fontSize: 12 }} axisLine={false} tickLine={false} />
          <YAxis tick={{ fill: '#64748b', fontSize: 12 }} axisLine={false} tickLine={false} allowDecimals={false} />
          <Tooltip
            contentStyle={{ borderRadius: 16, border: '1px solid #e2e8f0', boxShadow: '0 20px 60px rgba(15, 23, 42, 0.12)' }}
            labelStyle={{ color: '#0f172a', fontWeight: 600 }}
          />
          <Bar dataKey="value" radius={[12, 12, 0, 0]}>
            {data.map((entry, index) => (
              <Cell key={`cell-${entry.name}-${index}`} fill={COLORS[index % COLORS.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </ChartCard>
  );
}

export function PieStatusChart({ data }) {
  return (
    <ChartCard subtitle="Shipment Status" title="Status distribution">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Tooltip
            contentStyle={{ borderRadius: 16, border: '1px solid #e2e8f0', boxShadow: '0 20px 60px rgba(15, 23, 42, 0.12)' }}
            labelStyle={{ color: '#0f172a', fontWeight: 600 }}
          />
          <Legend />
          <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={110} innerRadius={60} paddingAngle={4}>
            {data.map((entry, index) => (
              <Cell key={`slice-${entry.name}-${index}`} fill={COLORS[index % COLORS.length]} />
            ))}
          </Pie>
        </PieChart>
      </ResponsiveContainer>
    </ChartCard>
  );
}
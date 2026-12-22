import { useEffect, useState } from 'react';
import KpiCard from '../components/KpiCard';
import IssuesTable from '../components/IssuesTable';
import InvestigationReport from '../components/InvestigationReport';
import TopNav from '../components/TopNav';
import { fetchIssues, fetchKpisWithFilters, fetchStatusChart, fetchTrendChart, investigateIssue } from '../services/api';
import { StatusChart, TrendChart } from '../components/DashboardCharts';

export default function Dashboard() {
  const [kpis, setKpis] = useState(null);
  const [report, setReport] = useState(null);
  const [issues, setIssues] = useState([]);
  const [trendData, setTrendData] = useState([]);
  const [statusData, setStatusData] = useState([]);
  const [selectedIssue, setSelectedIssue] = useState(null);
  const [loadingKpis, setLoadingKpis] = useState(true);
  const [loadingIssues, setLoadingIssues] = useState(true);
  const [investigating, setInvestigating] = useState(false);
  const [error, setError] = useState('');
  const [month, setMonth] = useState('');
  const [day, setDay] = useState('');
  const [year, setYear] = useState('');
  const [reportOpen, setReportOpen] = useState(false);

  useEffect(() => {
    const loadData = async () => {
      try {
        setError('');
        setLoadingKpis(true);
        setLoadingIssues(true);

        const [kpiData, issueData] = await Promise.all([
          fetchKpisWithFilters({ month, day, year }),
          fetchIssues({ month, day, year }),
        ]);

        const [trendResponse, statusResponse] = await Promise.all([
          fetchTrendChart({ month, day, year }),
          fetchStatusChart({ month, day, year }),
        ]);

        setKpis(kpiData);
        setIssues(issueData);
        setTrendData(trendResponse);
        setStatusData(statusResponse);
        setSelectedIssue((currentSelectedIssue) => {
          if (!issueData.length) {
            return null;
          }

          if (currentSelectedIssue) {
            const matchingIssue = issueData.find((issue) => issue.shipment_id === currentSelectedIssue.shipment_id);
            if (matchingIssue) {
              return matchingIssue;
            }
          }

          return issueData[0];
        });
      } catch (loadError) {
        setError('Failed to load KPI data from the backend.');
      } finally {
        setLoadingKpis(false);
        setLoadingIssues(false);
      }
    };

    loadData();
  }, [month, day, year]);

  const handleInvestigate = async (issue = selectedIssue) => {
    if (!issue) {
      setError('Select an issue row before investigating.');
      return;
    }

    try {
      setInvestigating(true);
      setError('');
      const data = await investigateIssue(issue);
      setReport(data);
      setReportOpen(true);
    } catch (investigationError) {
      setError('Investigation request failed. Please retry.');
    } finally {
      setInvestigating(false);
    }
  };

  const kpiCards = [
    { label: 'Total Shipments', value: kpis?.total_shipments ?? '-', accent: 'slate' },
    { label: 'Delayed Shipments', value: kpis?.delayed_shipments ?? '-', accent: 'cyan' },
    { label: 'On-Time Shipments', value: kpis?.on_time_shipments ?? '-', accent: 'emerald' },
    { label: 'Inventory Alerts', value: kpis?.inventory_alerts ?? '-', accent: 'amber' },
  ];

  return (
    <main className="min-h-screen px-4 py-8 sm:px-6 lg:px-10">
      <div className="mx-auto max-w-7xl">
        <TopNav month={month} day={day} year={year} onMonthChange={setMonth} onDayChange={setDay} onYearChange={setYear} />

        <section className="mt-6 rounded-[2rem] border border-white/70 bg-white/70 p-8 shadow-glow backdrop-blur">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
            <div>
              <p className="text-sm font-semibold uppercase tracking-[0.26em] text-cyan-700">AI Powered Supply Chain Control Tower</p>
              <p className="mt-3 max-w-2xl text-base text-slate-600">
                Monitor shipment health, identify delayed orders, and launch an AI investigation workflow from the selected issue row.
              </p>
            </div>
            <button
              type="button"
              onClick={() => handleInvestigate()}
              disabled={investigating || !selectedIssue}
              className="inline-flex items-center justify-center rounded-full bg-slate-950 px-6 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-70"
            >
              {investigating ? 'Investigating...' : 'Investigate Issue'}
            </button>
          </div>
        </section>

        {error ? (
          <div className="mt-6 rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
            {error}
          </div>
        ) : null}

        <section className="mt-8 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {loadingKpis
            ? Array.from({ length: 4 }).map((_, index) => (
                <div key={index} className="h-36 animate-pulse rounded-3xl bg-white/80" />
              ))
            : kpiCards.map((card) => <KpiCard key={card.label} {...card} />)}
        </section>

        <section className="mt-8 grid gap-6 xl:grid-cols-2">
          <TrendChart data={trendData} />
          <StatusChart data={statusData} />
        </section>

        <section className="mt-8">
          <IssuesTable
            issues={issues}
            selectedIssue={selectedIssue}
            onSelectIssue={setSelectedIssue}
            onInvestigate={async (issue) => {
              setSelectedIssue(issue);
              await handleInvestigate(issue);
            }}
            investigating={investigating}
            loading={loadingIssues}
          />
        </section>

        <section className="mt-8">
          <div className="rounded-[2rem] border border-slate-200/80 bg-white/90 p-6 shadow-glow backdrop-blur">
            <p className="text-sm font-semibold uppercase tracking-[0.24em] text-cyan-700">AI Investigation Status</p>
            <p className="mt-3 text-base text-slate-600">
              Click an issue row's Investigate button to open the shipment-specific root cause panel.
            </p>
          </div>
        </section>

        <InvestigationReport report={report} open={reportOpen} onClose={() => setReportOpen(false)} />
      </div>
    </main>
  );
}

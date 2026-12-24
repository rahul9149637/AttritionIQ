import React, { useEffect, useState } from 'react';
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  ShieldAlert,
  TrendingDown,
  Users,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import api, { getErrorMessage } from '../services/api';
import { Card, ErrorState, RiskBadge, SkeletonCard, StatCard } from '../components/UI';

const RISK_COLORS = {
  Low: '#10B981',
  Medium: '#F59E0B',
  High: '#F43F5E',
};

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchOverview = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.get('/analytics/overview');
      setData(res.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOverview();
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <SkeletonCard rows={2} />
          <SkeletonCard rows={2} />
          <SkeletonCard rows={2} />
          <SkeletonCard rows={2} />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <SkeletonCard rows={6} />
          <SkeletonCard rows={6} />
        </div>
      </div>
    );
  }

  if (error) return <ErrorState message={error} onRetry={fetchOverview} />;
  if (!data) return null;

  const riskPieData = [
    { name: 'Low Risk', value: data.risk_groups.Low, color: RISK_COLORS.Low },
    { name: 'Medium Risk', value: data.risk_groups.Medium, color: RISK_COLORS.Medium },
    { name: 'High Risk', value: data.risk_groups.High, color: RISK_COLORS.High },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
        <div>
          <h1 className="text-xl font-semibold text-slate-900 dark:text-white">
            Executive Attrition Dashboard
          </h1>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Live SQLite workforce records &amp; ANN v{data.model_summary?.model_version || '1.0.0'} risk estimates
          </p>
        </div>
        <div className="inline-flex items-center gap-2 rounded-xl border border-indigo-500/30 bg-indigo-500/10 px-3 py-1.5 text-xs text-indigo-600 dark:text-indigo-300">
          <Activity className="h-3.5 w-3.5" />
          <span>
            ANN Test ROC-AUC: {data.model_summary?.roc_auc ?? 'N/A'} | F1: {data.model_summary?.f1_score ?? 'N/A'}
          </span>
        </div>
      </div>

      {/* KPI Cards: Clearly separating Historical Fact vs Model Estimate */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        <StatCard
          title="Employees Analyzed"
          value={data.total_employees}
          subtitle={`${data.historical_records_count} with historical labels`}
          icon={Users}
          accent="indigo"
        />
        <StatCard
          title="Actual Historical Attrition"
          value={`${data.actual_attrition_rate}%`}
          subtitle="Observed historical outcome"
          icon={TrendingDown}
          accent="violet"
        />
        <StatCard
          title="Estimated High Risk"
          value={data.risk_groups.High}
          subtitle="Model-estimated tier"
          icon={ShieldAlert}
          accent="rose"
        />
        <StatCard
          title="Estimated Medium Risk"
          value={data.risk_groups.Medium}
          subtitle="Model-estimated tier"
          icon={AlertTriangle}
          accent="amber"
        />
        <StatCard
          title="Estimated Low Risk"
          value={data.risk_groups.Low}
          subtitle="Model-estimated tier"
          icon={CheckCircle2}
          accent="emerald"
        />
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="p-5 lg:col-span-2">
          <h2 className="text-sm font-semibold text-slate-900 dark:text-white">
            Department-wise Historical Attrition Rate (%)
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">
            Actual historical attrition % alongside total headcount
          </p>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.department_attrition}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
                <XAxis dataKey="department" tick={{ fontSize: 11, fill: '#94A3B8' }} />
                <YAxis tick={{ fontSize: 11, fill: '#94A3B8' }} unit="%" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0F172A',
                    borderColor: '#334155',
                    borderRadius: '0.75rem',
                    fontSize: '12px',
                  }}
                />
                <Bar dataKey="attrition_rate" name="Historical Attrition %" fill="#6366F1" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className="p-5">
          <h2 className="text-sm font-semibold text-slate-900 dark:text-white">
            Model-Estimated Risk Distribution
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">
            ANN probability tiers across current database
          </p>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={riskPieData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={52}
                  outerRadius={82}
                  paddingAngle={4}
                >
                  {riskPieData.map((entry) => (
                    <Cell key={entry.name} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0F172A',
                    borderColor: '#334155',
                    borderRadius: '0.75rem',
                    fontSize: '12px',
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="p-5">
          <h2 className="text-sm font-semibold text-slate-900 dark:text-white mb-3">
            Job Satisfaction vs Attrition (%)
          </h2>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.job_satisfaction_analysis}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
                <XAxis dataKey="label" tick={{ fontSize: 10, fill: '#94A3B8' }} />
                <YAxis tick={{ fontSize: 11, fill: '#94A3B8' }} unit="%" />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '0.75rem', fontSize: '12px' }}
                />
                <Bar dataKey="attrition_rate" name="Attrition %" fill="#8B5CF6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className="p-5">
          <h2 className="text-sm font-semibold text-slate-900 dark:text-white mb-3">
            Overtime vs Attrition (%)
          </h2>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.overtime_analysis}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
                <XAxis dataKey="overtime" tick={{ fontSize: 11, fill: '#94A3B8' }} />
                <YAxis tick={{ fontSize: 11, fill: '#94A3B8' }} unit="%" />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '0.75rem', fontSize: '12px' }}
                />
                <Bar dataKey="attrition_rate" name="Attrition %" fill="#F43F5E" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className="p-5">
          <h2 className="text-sm font-semibold text-slate-900 dark:text-white mb-3">
            Work-Life Balance vs Attrition (%)
          </h2>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.work_life_balance_analysis}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
                <XAxis dataKey="label" tick={{ fontSize: 10, fill: '#94A3B8' }} />
                <YAxis tick={{ fontSize: 11, fill: '#94A3B8' }} unit="%" />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '0.75rem', fontSize: '12px' }}
                />
                <Bar dataKey="attrition_rate" name="Attrition %" fill="#10B981" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>

      {/* Job Role Distribution & Recent Prediction Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="p-5">
          <h2 className="text-sm font-semibold text-slate-900 dark:text-white mb-3">
            Job Role Distribution
          </h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.job_role_distribution} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
                <XAxis type="number" tick={{ fontSize: 11, fill: '#94A3B8' }} />
                <YAxis type="category" dataKey="job_role" width={145} tick={{ fontSize: 10, fill: '#94A3B8' }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '0.75rem', fontSize: '12px' }}
                />
                <Bar dataKey="count" name="Employees" fill="#6366F1" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className="p-5">
          <h2 className="text-sm font-semibold text-slate-900 dark:text-white mb-3">
            Recent Prediction Activity
          </h2>
          {data.recent_predictions.length === 0 ? (
            <p className="text-xs text-slate-500 dark:text-slate-400 py-8 text-center">
              No individual predictions logged yet. Run a prediction on the Employee Prediction page to see activity here.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 dark:border-slate-800 text-slate-500">
                    <th className="py-2 pr-3">Department</th>
                    <th className="py-2 pr-3">Job Role</th>
                    <th className="py-2 pr-3">Prob.</th>
                    <th className="py-2">Risk Tier</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 dark:divide-slate-800/70">
                  {data.recent_predictions.map((item) => (
                    <tr key={item.id}>
                      <td className="py-2 pr-3 font-medium">{item.department || 'N/A'}</td>
                      <td className="py-2 pr-3 text-slate-500 dark:text-slate-400">{item.job_role || 'N/A'}</td>
                      <td className="py-2 pr-3">{(item.probability * 100).toFixed(1)}%</td>
                      <td className="py-2">
                        <RiskBadge risk={item.risk_category} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}

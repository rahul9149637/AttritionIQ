import React, { useEffect, useState } from 'react';
import { Brain, Info } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import api, { getErrorMessage } from '../services/api';
import { Card, ErrorState, RiskBadge, SkeletonCard } from '../components/UI';
import { DEFAULT_EMPLOYEE_VALUES } from '../utils/employeeSchema';

export default function Explainability() {
  const [importance, setImportance] = useState(null);
  const [samplePred, setSamplePred] = useState(null);
  const [overtimeToggle, setOvertimeToggle] = useState('Yes');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [impRes, predRes] = await Promise.all([
        api.get('/model/importance'),
        api.post('/predict', { ...DEFAULT_EMPLOYEE_VALUES, OverTime: overtimeToggle }),
      ]);
      setImportance(impRes.data);
      setSamplePred(predRes.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [overtimeToggle]);

  if (loading && !importance) return <SkeletonCard rows={8} />;
  if (error) return <ErrorState message={error} onRetry={loadData} />;
  if (!importance) return null;

  const top15 = (importance.global_importance || []).slice(0, 15);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-900 dark:text-white">
          Explainable AI (XAI)
        </h1>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Global feature importance ({importance.method}) &amp; local prediction sensitivity
        </p>
      </div>

      {/* Educational Distinction Banner */}
      <Card className="p-5 border-indigo-500/30 bg-indigo-500/5">
        <div className="flex items-start gap-3">
          <Info className="h-5 w-5 text-indigo-400 shrink-0 mt-0.5" />
          <div className="text-xs space-y-1.5 text-slate-600 dark:text-slate-300">
            <p className="font-semibold text-slate-900 dark:text-white">
              Correlation vs. Model Association vs. Causation
            </p>
            <p>
              <strong>Correlation</strong> measures how two variables move together in historical data.{' '}
              <strong>Model Association</strong> shows how much the ANN relies on a feature to separate historical leavers from stayers.{' '}
              <strong>Neither proves Causation</strong> — for example, frequent overtime may correlate with attrition, but changing one attribute alone does not guarantee an employee&apos;s decision.
            </p>
          </div>
        </div>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="p-5 lg:col-span-2">
          <h2 className="text-sm font-semibold mb-3">Top 15 Global Features (Validation ROC-AUC Drop)</h2>
          <div className="h-96">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={top15} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
                <XAxis type="number" tick={{ fontSize: 11, fill: '#94A3B8' }} />
                <YAxis type="category" dataKey="feature" width={165} tick={{ fontSize: 11, fill: '#94A3B8' }} />
                <Tooltip contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '0.75rem', fontSize: '12px' }} />
                <Bar dataKey="importance_mean" name="Mean Importance" fill="#6366F1" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className="p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold flex items-center gap-1.5">
              <Brain className="h-4 w-4 text-violet-400" />
              Local Explanation Demo
            </h2>
            <select
              value={overtimeToggle}
              onChange={(e) => setOvertimeToggle(e.target.value)}
              className="rounded-lg border border-slate-700 bg-navy-900 px-2.5 py-1 text-xs"
            >
              <option value="Yes">OverTime: Yes</option>
              <option value="No">OverTime: No</option>
            </select>
          </div>

          {samplePred && (
            <>
              <div className="flex items-center justify-between rounded-xl bg-slate-100 dark:bg-navy-900 p-3 text-xs">
                <span>Probability: <strong>{(samplePred.probability * 100).toFixed(1)}%</strong></span>
                <RiskBadge risk={samplePred.risk_category} />
              </div>
              <div className="space-y-2">
                {samplePred.top_factors.map((f) => (
                  <div key={f.feature} className="flex items-center justify-between text-xs border border-slate-200 dark:border-slate-800 rounded-lg px-3 py-2">
                    <div>
                      <p className="font-medium">{f.feature}</p>
                      <p className="text-[11px] text-slate-500">Value: {String(f.value)}</p>
                    </div>
                    <span className={f.direction === 'increases_risk' ? 'text-rose-500 font-mono' : 'text-emerald-500 font-mono'}>
                      {f.contribution >= 0 ? '+' : ''}{(f.contribution * 100).toFixed(1)}%
                    </span>
                  </div>
                ))}
              </div>
            </>
          )}
        </Card>
      </div>
    </div>
  );
}

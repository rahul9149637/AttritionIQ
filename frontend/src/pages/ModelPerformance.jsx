import React, { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import api, { getErrorMessage } from '../services/api';
import { Card, ErrorState, SkeletonCard } from '../components/UI';

function ConfusionMatrixBox({ title, matrix }) {
  const [[tn, fp], [fn, tp]] = matrix || [[0, 0], [0, 0]];
  return (
    <Card className="p-5">
      <h3 className="text-sm font-semibold mb-3">{title}</h3>
      <div className="grid grid-cols-2 gap-2 text-center text-xs">
        <div className="rounded-xl bg-emerald-500/15 border border-emerald-500/30 p-3">
          <p className="text-slate-400">True Negative (No)</p>
          <p className="text-lg font-bold text-emerald-400 mt-1">{tn}</p>
        </div>
        <div className="rounded-xl bg-amber-500/15 border border-amber-500/30 p-3">
          <p className="text-slate-400">False Positive</p>
          <p className="text-lg font-bold text-amber-400 mt-1">{fp}</p>
        </div>
        <div className="rounded-xl bg-rose-500/15 border border-rose-500/30 p-3">
          <p className="text-slate-400">False Negative</p>
          <p className="text-lg font-bold text-rose-400 mt-1">{fn}</p>
        </div>
        <div className="rounded-xl bg-indigo-500/15 border border-indigo-500/30 p-3">
          <p className="text-slate-400">True Positive (Yes)</p>
          <p className="text-lg font-bold text-indigo-400 mt-1">{tp}</p>
        </div>
      </div>
    </Card>
  );
}

export default function ModelPerformance() {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadMetrics = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.get('/model/metrics');
      setMetrics(res.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadMetrics();
  }, []);

  if (loading) return <SkeletonCard rows={8} />;
  if (error) return <ErrorState message={error} onRetry={loadMetrics} />;
  if (!metrics) return null;

  const { ann, logistic_regression: lr, training_history: hist, thresholds } = metrics;

  const comparisonData = [
    { metric: 'Accuracy', ANN: ann.accuracy, LogisticRegression: lr.accuracy },
    { metric: 'Precision', ANN: ann.precision, LogisticRegression: lr.precision },
    { metric: 'Recall', ANN: ann.recall, LogisticRegression: lr.recall },
    { metric: 'F1-Score', ANN: ann.f1_score, LogisticRegression: lr.f1_score },
    { metric: 'ROC-AUC', ANN: ann.roc_auc, LogisticRegression: lr.roc_auc },
  ];

  const trainingCurveData = (hist?.loss || []).map((loss, idx) => ({
    epoch: idx + 1,
    loss,
    val_loss: hist.val_loss?.[idx],
    accuracy: hist.accuracy?.[idx],
    val_accuracy: hist.val_accuracy?.[idx],
  }));

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-900 dark:text-white">
          Model Performance &amp; Baseline Comparison
        </h1>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Held-out test evaluation (15% stratified split) | Model v{metrics.model_version} | Decision Threshold: {thresholds?.decision_threshold} ({thresholds?.selection_method})
        </p>
      </div>

      {/* Comparison Bar Chart & Table */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="p-5">
          <h2 className="text-sm font-semibold mb-3">ANN vs. Logistic Regression (Test Set)</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={comparisonData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
                <XAxis dataKey="metric" tick={{ fontSize: 11, fill: '#94A3B8' }} />
                <YAxis domain={[0, 1]} tick={{ fontSize: 11, fill: '#94A3B8' }} />
                <Tooltip contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '0.75rem', fontSize: '12px' }} />
                <Legend />
                <Bar dataKey="ANN" name="ANN (Keras)" fill="#6366F1" radius={[6, 6, 0, 0]} />
                <Bar dataKey="LogisticRegression" name="Logistic Regression" fill="#8B5CF6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className="p-5">
          <h2 className="text-sm font-semibold mb-3">Evaluation Metrics Summary</h2>
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 dark:border-slate-800 text-slate-400">
                <th className="py-2">Metric</th>
                <th className="py-2">ANN (Keras)</th>
                <th className="py-2">Logistic Regression</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
              {comparisonData.map((row) => (
                <tr key={row.metric}>
                  <td className="py-2.5 font-medium">{row.metric}</td>
                  <td className="py-2.5 font-mono text-indigo-400">{(row.ANN * 100).toFixed(2)}%</td>
                  <td className="py-2.5 font-mono text-violet-400">{(row.LogisticRegression * 100).toFixed(2)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="mt-4 rounded-xl bg-slate-100 dark:bg-navy-900 p-3 text-xs text-slate-500 dark:text-slate-400">
            Risk Tier Cutoffs (Validation-selected): Low &lt; {thresholds?.low_risk_max}, Medium {thresholds?.low_risk_max}–{thresholds?.medium_risk_max}, High &ge; {thresholds?.medium_risk_max}.
          </div>
        </Card>
      </div>

      {/* Confusion Matrices */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <ConfusionMatrixBox title="ANN Confusion Matrix (Test Set)" matrix={ann.confusion_matrix} />
        <ConfusionMatrixBox title="Logistic Regression Confusion Matrix (Test Set)" matrix={lr.confusion_matrix} />
      </div>

      {/* ROC Curve & Training History */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="p-5">
          <h2 className="text-sm font-semibold mb-3">ANN ROC Curve (AUC = {ann.roc_auc})</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={ann.roc_curve}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
                <XAxis dataKey="fpr" type="number" domain={[0, 1]} tick={{ fontSize: 11, fill: '#94A3B8' }} label={{ value: 'False Positive Rate', position: 'insideBottom', offset: -2, fontSize: 10 }} />
                <YAxis domain={[0, 1]} tick={{ fontSize: 11, fill: '#94A3B8' }} />
                <Tooltip contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '0.75rem', fontSize: '12px' }} />
                <Line type="monotone" dataKey="tpr" name="True Positive Rate" stroke="#6366F1" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className="p-5">
          <h2 className="text-sm font-semibold mb-3">ANN Training &amp; Validation Loss</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trainingCurveData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
                <XAxis dataKey="epoch" tick={{ fontSize: 11, fill: '#94A3B8' }} />
                <YAxis tick={{ fontSize: 11, fill: '#94A3B8' }} />
                <Tooltip contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '0.75rem', fontSize: '12px' }} />
                <Legend />
                <Line type="monotone" dataKey="loss" name="Train Loss" stroke="#6366F1" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="val_loss" name="Val Loss" stroke="#F43F5E" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>

      <Card className="p-5">
        <h2 className="text-sm font-semibold mb-3">ANN Training &amp; Validation Accuracy</h2>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={trainingCurveData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.25} />
              <XAxis dataKey="epoch" tick={{ fontSize: 11, fill: '#94A3B8' }} />
              <YAxis domain={[0, 1]} tick={{ fontSize: 11, fill: '#94A3B8' }} />
              <Tooltip contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '0.75rem', fontSize: '12px' }} />
              <Legend />
              <Line type="monotone" dataKey="accuracy" name="Train Accuracy" stroke="#10B981" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="val_accuracy" name="Val Accuracy" stroke="#8B5CF6" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </Card>
    </div>
  );
}

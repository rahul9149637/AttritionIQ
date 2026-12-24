import React, { useState } from 'react';
import { Download, FileText, ShieldCheck } from 'lucide-react';
import api, { getErrorMessage } from '../services/api';
import { useToast } from '../context/ToastContext';
import { Card } from '../components/UI';

const REPORT_OPTIONS = [
  {
    title: 'Employee Predictions Report (CSV)',
    description: 'All SQLite employee records with ANN probability, risk tier, model version, and timestamp.',
    format: 'csv',
    reportType: 'predictions',
  },
  {
    title: 'Executive Analytics Report (PDF)',
    description: 'Formatted PDF with dataset overview, ANN vs Logistic Regression metrics, department summary, and Responsible AI limitations.',
    format: 'pdf',
    reportType: 'analytics',
  },
  {
    title: 'Model Performance Report (CSV)',
    description: 'Test-set Accuracy, Precision, Recall, F1-Score, and ROC-AUC for ANN and Logistic Regression.',
    format: 'csv',
    reportType: 'model',
  },
  {
    title: 'Model Performance Report (PDF)',
    description: 'Printable PDF evaluation summary with model version and ethical usage boundaries.',
    format: 'pdf',
    reportType: 'model',
  },
];

export default function Reports() {
  const [downloading, setDownloading] = useState(null);
  const { addToast } = useToast();

  const handleDownload = async (format, reportType) => {
    const key = `${format}-${reportType}`;
    setDownloading(key);
    try {
      const res = await api.get('/reports/export', {
        params: { format, report_type: reportType },
        responseType: 'blob',
      });
      const blob = new Blob([res.data], {
        type: format === 'pdf' ? 'application/pdf' : 'text/csv',
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `attritioniq_${reportType}_report.${format}`;
      a.click();
      URL.revokeObjectURL(url);
      addToast(`Downloaded ${reportType} (${format.toUpperCase()}) report.`, 'success');
    } catch (err) {
      addToast(getErrorMessage(err), 'error');
    } finally {
      setDownloading(null);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-900 dark:text-white">
          Reports &amp; Exports
        </h1>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Generate live CSV and PDF reports directly from the SQLite database and saved ML evaluation metrics.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {REPORT_OPTIONS.map((item) => {
          const key = `${item.format}-${item.reportType}`;
          return (
            <Card key={key} className="p-5 flex flex-col justify-between gap-4">
              <div className="space-y-1.5">
                <div className="flex items-center gap-2 text-sm font-semibold">
                  <FileText className="h-4 w-4 text-indigo-400" />
                  <span>{item.title}</span>
                </div>
                <p className="text-xs text-slate-500 dark:text-slate-400">{item.description}</p>
              </div>
              <div>
                <button
                  disabled={downloading === key}
                  onClick={() => handleDownload(item.format, item.reportType)}
                  className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 px-4 py-2 text-xs font-medium text-white transition"
                >
                  <Download className="h-4 w-4" />
                  {downloading === key ? 'Generating...' : `Download ${item.format.toUpperCase()}`}
                </button>
              </div>
            </Card>
          );
        })}
      </div>

      <Card className="p-5 border-indigo-500/30 bg-indigo-500/5 text-xs flex items-start gap-3">
        <ShieldCheck className="h-5 w-5 text-indigo-400 shrink-0 mt-0.5" />
        <p className="text-slate-600 dark:text-slate-300">
          All exported reports include generation timestamp, model version, and ethical limitations. Reports are intended strictly for aggregate organizational review and must not be used for automated employment decisions.
        </p>
      </Card>
    </div>
  );
}

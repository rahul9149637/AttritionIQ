import React, { useState } from 'react';
import { CheckCircle2, Download, FileSpreadsheet, Play, Upload, XCircle } from 'lucide-react';
import api, { getErrorMessage } from '../services/api';
import { useToast } from '../context/ToastContext';
import { Card, RiskBadge } from '../components/UI';

export default function Datasets() {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const { addToast } = useToast();

  const handleUpload = async (runPredict = false) => {
    if (!file) {
      addToast('Please select a CSV file first.', 'error');
      return;
    }
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await api.post(`/dataset/upload?predict=${runPredict}`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setResult(res.data);
      addToast(
        runPredict ? 'Batch predictions completed.' : 'CSV uploaded and schema validated.',
        'success'
      );
    } catch (err) {
      addToast(getErrorMessage(err), 'error');
    } finally {
      setUploading(false);
    }
  };

  const downloadBatchCsv = () => {
    if (!result?.batch_predictions?.predictions) return;
    const rows = [['Index', 'Probability', 'PredictedLabel', 'RiskCategory']];
    result.batch_predictions.predictions.forEach((p) => {
      rows.push([p.index, p.probability, p.predicted_label, p.risk_category]);
    });
    const csvContent = rows.map((r) => r.join(',')).join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `batch_predictions_${result.filename}`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const val = result?.validation;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-900 dark:text-white">
          Dataset Management &amp; Batch Prediction
        </h1>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Upload an HR CSV to validate schema, inspect missing values, and run batch ANN predictions.
        </p>
      </div>

      <Card className="p-6 space-y-4">
        <div className="flex flex-col sm:flex-row items-start sm:items-center gap-4">
          <label className="flex-1 w-full flex items-center gap-3 rounded-xl border border-dashed border-slate-400 dark:border-slate-700 p-4 cursor-pointer hover:border-indigo-500 transition">
            <FileSpreadsheet className="h-6 w-6 text-indigo-400 shrink-0" />
            <div className="text-xs">
              <p className="font-medium text-slate-900 dark:text-white">
                {file ? file.name : 'Choose a .csv file (max 10 MB, max 5,000 rows)'}
              </p>
              <p className="text-slate-500">Validated strictly against the 27 supported IBM HR features</p>
            </div>
            <input
              type="file"
              accept=".csv"
              className="hidden"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
            />
          </label>

          <div className="flex gap-2">
            <button
              disabled={uploading || !file}
              onClick={() => handleUpload(false)}
              className="inline-flex items-center gap-2 rounded-xl bg-slate-800 hover:bg-slate-700 disabled:opacity-50 px-4 py-2.5 text-xs font-medium text-white"
            >
              <Upload className="h-4 w-4" />
              Validate CSV
            </button>
            <button
              disabled={uploading || !file}
              onClick={() => handleUpload(true)}
              className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 px-4 py-2.5 text-xs font-medium text-white"
            >
              <Play className="h-4 w-4" />
              Run Batch Predict
            </button>
          </div>
        </div>
      </Card>

      {val && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card className="p-5 space-y-3 text-xs">
            <div className="flex items-center gap-2 text-sm font-semibold">
              {val.is_valid ? (
                <CheckCircle2 className="h-5 w-5 text-emerald-400" />
              ) : (
                <XCircle className="h-5 w-5 text-rose-400" />
              )}
              <span>Schema Validation: {val.is_valid ? 'Valid' : 'Invalid'}</span>
            </div>
            <div className="grid grid-cols-2 gap-2 bg-slate-100 dark:bg-navy-900 p-3 rounded-xl">
              <div>Rows: <strong>{val.row_count}</strong></div>
              <div>Columns: <strong>{val.column_count}</strong></div>
              <div>Duplicates: <strong>{val.duplicate_rows}</strong></div>
              <div>Missing Cols: <strong>{val.missing_required_columns.length}</strong></div>
            </div>
            {val.missing_required_columns.length > 0 && (
              <p className="text-rose-400">
                Missing required columns: {val.missing_required_columns.join(', ')}
              </p>
            )}
            {val.unexpected_columns.length > 0 && (
              <p className="text-amber-400">
                Ignored/unexpected columns: {val.unexpected_columns.join(', ')}
              </p>
            )}
          </Card>

          <Card className="p-5 space-y-3 text-xs">
            <h2 className="text-sm font-semibold">Batch Prediction Summary</h2>
            {!result.batch_predictions ? (
              <p className="text-slate-500">Click &quot;Run Batch Predict&quot; to score all rows.</p>
            ) : (
              <>
                <div className="grid grid-cols-3 gap-2 text-center">
                  <div className="rounded-xl bg-emerald-500/10 p-3">
                    <p className="text-slate-400">Low Risk</p>
                    <p className="text-lg font-bold text-emerald-400">{result.batch_predictions.summary.Low}</p>
                  </div>
                  <div className="rounded-xl bg-amber-500/10 p-3">
                    <p className="text-slate-400">Medium Risk</p>
                    <p className="text-lg font-bold text-amber-400">{result.batch_predictions.summary.Medium}</p>
                  </div>
                  <div className="rounded-xl bg-rose-500/10 p-3">
                    <p className="text-slate-400">High Risk</p>
                    <p className="text-lg font-bold text-rose-400">{result.batch_predictions.summary.High}</p>
                  </div>
                </div>
                <button
                  onClick={downloadBatchCsv}
                  className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 px-4 py-2 text-xs font-medium text-white"
                >
                  <Download className="h-4 w-4" />
                  Download Batch Predictions CSV
                </button>
              </>
            )}
          </Card>
        </div>
      )}

      {result?.preview?.length > 0 && (
        <Card className="p-5">
          <h2 className="text-sm font-semibold mb-3">CSV Preview (First 10 Rows)</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400">
                  {Object.keys(result.preview[0]).slice(0, 8).map((col) => (
                    <th key={col} className="py-2 pr-4">{col}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {result.preview.map((row, idx) => (
                  <tr key={idx}>
                    {Object.keys(result.preview[0]).slice(0, 8).map((col) => (
                      <td key={col} className="py-2 pr-4">{String(row[col])}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {result?.batch_predictions?.predictions?.length > 0 && (
        <Card className="p-5">
          <h2 className="text-sm font-semibold mb-3">Batch Results (First 20 Rows)</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400">
                  <th className="py-2 pr-4">Row #</th>
                  <th className="py-2 pr-4">Probability</th>
                  <th className="py-2 pr-4">Label</th>
                  <th className="py-2">Risk Tier</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {result.batch_predictions.predictions.slice(0, 20).map((p) => (
                  <tr key={p.index}>
                    <td className="py-2 pr-4 font-mono">{p.index + 1}</td>
                    <td className="py-2 pr-4">{(p.probability * 100).toFixed(1)}%</td>
                    <td className="py-2 pr-4">{p.predicted_label}</td>
                    <td className="py-2"><RiskBadge risk={p.risk_category} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}
    </div>
  );
}

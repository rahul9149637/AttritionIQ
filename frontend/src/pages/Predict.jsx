import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { Info, Loader2, ShieldCheck, Sparkles } from 'lucide-react';
import api, { getErrorMessage } from '../services/api';
import { useToast } from '../context/ToastContext';
import { Card, RiskBadge } from '../components/UI';
import {
  CATEGORICAL_OPTIONS,
  DEFAULT_EMPLOYEE_VALUES,
  EMPLOYEE_FORM_SCHEMA,
  NUMERIC_FIELD_META,
} from '../utils/employeeSchema';

export default function Predict() {
  const [result, setResult] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const { addToast } = useToast();

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(EMPLOYEE_FORM_SCHEMA),
    defaultValues: DEFAULT_EMPLOYEE_VALUES,
  });

  const onSubmit = async (values) => {
    setSubmitting(true);
    try {
      const res = await api.post('/predict', values);
      setResult(res.data);
      addToast('Prediction generated successfully.', 'success');
    } catch (err) {
      addToast(getErrorMessage(err), 'error');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-900 dark:text-white">
          Employee Attrition Prediction
        </h1>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Enter job and workplace attributes (27 validated model features; no personal identifiers or protected demographics).
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
        <Card className="p-6 lg:col-span-2">
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
            <div>
              <h2 className="text-sm font-semibold text-slate-900 dark:text-white mb-3">
                Role &amp; Work Context
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {Object.entries(CATEGORICAL_OPTIONS).map(([field, options]) => (
                  <div key={field}>
                    <label className="block text-xs font-medium text-slate-700 dark:text-slate-300 mb-1">
                      {field}
                    </label>
                    <select
                      {...register(field)}
                      className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-900 px-3 py-2 text-xs text-slate-900 dark:text-slate-100 focus:border-indigo-500 focus:outline-none"
                    >
                      {options.map((opt) => (
                        <option key={opt} value={opt}>
                          {opt}
                        </option>
                      ))}
                    </select>
                    {errors[field] && (
                      <p className="mt-1 text-[11px] text-rose-500">{errors[field].message}</p>
                    )}
                  </div>
                ))}
              </div>
            </div>

            <div>
              <h2 className="text-sm font-semibold text-slate-900 dark:text-white mb-3">
                Compensation, Tenure &amp; Satisfaction Metrics
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
                {NUMERIC_FIELD_META.map(({ name, label, tooltip }) => (
                  <div key={name}>
                    <label
                      className="flex items-center gap-1 text-xs font-medium text-slate-700 dark:text-slate-300 mb-1"
                      title={tooltip}
                    >
                      <span className="truncate">{label}</span>
                      <Info className="h-3 w-3 text-slate-400 shrink-0" />
                    </label>
                    <input
                      type="number"
                      {...register(name)}
                      className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-900 px-3 py-2 text-xs text-slate-900 dark:text-slate-100 focus:border-indigo-500 focus:outline-none"
                    />
                    {errors[name] && (
                      <p className="mt-1 text-[11px] text-rose-500">{errors[name].message}</p>
                    )}
                  </div>
                ))}
              </div>
            </div>

            <div className="flex justify-end">
              <button
                type="submit"
                disabled={submitting}
                className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-60 px-5 py-2.5 text-sm font-medium text-white shadow transition"
              >
                {submitting ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Analyzing...
                  </>
                ) : (
                  <>
                    <Sparkles className="h-4 w-4" />
                    Estimate Attrition Risk
                  </>
                )}
              </button>
            </div>
          </form>
        </Card>

        {/* Prediction Result Panel */}
        <div className="space-y-4">
          {!result ? (
            <Card className="p-6 text-center">
              <Sparkles className="h-8 w-8 text-indigo-400 mx-auto mb-2" />
              <h3 className="text-sm font-medium text-slate-900 dark:text-white">
                Ready to Estimate
              </h3>
              <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                Submit the form to run the trained TensorFlow/Keras ANN and view probability, risk tier, and feature explanations.
              </p>
            </Card>
          ) : (
            <Card className="p-6 space-y-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-slate-500 dark:text-slate-400">Estimated Probability</p>
                  <p className="text-3xl font-bold text-slate-900 dark:text-white mt-0.5">
                    {(result.probability * 100).toFixed(1)}%
                  </p>
                </div>
                <RiskBadge risk={result.risk_category} />
              </div>

              <div className="rounded-xl bg-slate-100 dark:bg-navy-900 p-3 text-xs space-y-1">
                <div className="flex justify-between">
                  <span className="text-slate-500">Model Output (Threshold {result.decision_threshold}):</span>
                  <span className="font-semibold">{result.predicted_label}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Model Version:</span>
                  <span className="font-mono">{result.model_version}</span>
                </div>
              </div>

              <div>
                <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-2.5">
                  Top Contributing Features
                </h3>
                <div className="space-y-2">
                  {result.top_factors.map((f) => {
                    const isRiskUp = f.direction === 'increases_risk';
                    return (
                      <div
                        key={f.feature}
                        className="flex items-center justify-between rounded-lg border border-slate-200 dark:border-slate-800 px-3 py-2 text-xs"
                      >
                        <div>
                          <p className="font-medium text-slate-900 dark:text-slate-100">{f.feature}</p>
                          <p className="text-[11px] text-slate-500">Value: {String(f.value)}</p>
                        </div>
                        <span
                          className={`font-mono font-medium ${
                            isRiskUp ? 'text-rose-500' : 'text-emerald-500'
                          }`}
                        >
                          {f.contribution >= 0 ? '+' : ''}
                          {(f.contribution * 100).toFixed(1)}%
                        </span>
                      </div>
                    );
                  })}
                </div>
              </div>

              <div className="rounded-xl border border-indigo-500/30 bg-indigo-500/10 p-3.5 text-xs space-y-2">
                <div className="flex items-center gap-1.5 font-semibold text-indigo-600 dark:text-indigo-300">
                  <ShieldCheck className="h-4 w-4" />
                  Responsible HR Guidance
                </div>
                <p className="text-slate-600 dark:text-slate-300">{result.responsible_guidance}</p>
                <p className="text-[11px] text-slate-500 dark:text-slate-400">{result.limitations}</p>
              </div>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}

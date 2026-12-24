import React, { useEffect, useState } from 'react';
import { Eye, Lock, Scale, ShieldCheck, UserCheck } from 'lucide-react';
import api from '../services/api';
import { Card } from '../components/UI';

export default function ResponsibleAI() {
  const [fairnessAudit, setFairnessAudit] = useState(null);

  useEffect(() => {
    api
      .get('/model/metrics')
      .then((res) => setFairnessAudit(res.data?.fairness_audit || null))
      .catch(() => setFairnessAudit(null));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-900 dark:text-white">
          Responsible AI &amp; Fairness Governance
        </h1>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Ethical boundaries, privacy safeguards, model limitations, and fairness auditing
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card className="p-5 space-y-2">
          <div className="flex items-center gap-2 text-indigo-400 font-semibold text-sm">
            <UserCheck className="h-4 w-4" />
            Human Oversight &amp; Intended Use
          </div>
          <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
            AttritionIQ predictions are strictly for voluntary, human-reviewed organizational support (e.g., workload balancing, career development, or retention surveys). They must never be used to fire, reject, penalize, or automatically rank employees.
          </p>
        </Card>

        <Card className="p-5 space-y-2">
          <div className="flex items-center gap-2 text-violet-400 font-semibold text-sm">
            <Lock className="h-4 w-4" />
            Data Privacy &amp; Feature Exclusion
          </div>
          <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
            Personal identifiers (<code className="text-indigo-400">EmployeeNumber</code>), constant columns (<code className="text-indigo-400">EmployeeCount</code>, <code className="text-indigo-400">Over18</code>, <code className="text-indigo-400">StandardHours</code>), and sensitive demographic attributes (<code className="text-indigo-400">Age</code>, <code className="text-indigo-400">Gender</code>, <code className="text-indigo-400">MaritalStatus</code>) are excluded from model inputs and database storage.
          </p>
        </Card>

        <Card className="p-5 space-y-2">
          <div className="flex items-center gap-2 text-amber-400 font-semibold text-sm">
            <Eye className="h-4 w-4" />
            Model &amp; Confidence Limitations
          </div>
          <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
            The ANN learns statistical patterns from a historical 1,470-row IBM HR dataset. It cannot know an employee&apos;s personal life events or intentions, and probability estimates carry uncertainty—especially for underrepresented roles or external market shifts.
          </p>
        </Card>

        <Card className="p-5 space-y-2">
          <div className="flex items-center gap-2 text-emerald-400 font-semibold text-sm">
            <ShieldCheck className="h-4 w-4" />
            Responsible HR Recommendations
          </div>
          <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
            Focus on aggregate organizational drivers (e.g., excessive overtime, low job satisfaction, long promotion gaps) rather than singling out individuals. Pair any analytics insight with confidential, supportive manager check-ins.
          </p>
        </Card>
      </div>

      {/* Fairness Audit Table */}
      <Card className="p-5 space-y-4">
        <div className="flex items-center gap-2 text-sm font-semibold">
          <Scale className="h-4 w-4 text-indigo-400" />
          Held-Out Test Set Fairness Audit (Sensitive Attributes Excluded from Training)
        </div>
        {!fairnessAudit ? (
          <p className="text-xs text-slate-500">Fairness audit metrics unavailable.</p>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            {Object.entries(fairnessAudit).map(([attr, groups]) => (
              <div key={attr} className="rounded-xl border border-slate-200 dark:border-slate-800 p-4">
                <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
                  {attr}
                </h3>
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-slate-800 text-slate-500">
                      <th className="py-1.5">Group</th>
                      <th className="py-1.5">N</th>
                      <th className="py-1.5">Pred Rate</th>
                      <th className="py-1.5">Actual Rate</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/60">
                    {groups.map((g) => (
                      <tr key={g.group}>
                        <td className="py-1.5 font-medium">{g.group}</td>
                        <td className="py-1.5">{g.count}</td>
                        <td className="py-1.5">{(g.positive_prediction_rate * 100).toFixed(1)}%</td>
                        <td className="py-1.5">{(g.actual_attrition_rate * 100).toFixed(1)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}

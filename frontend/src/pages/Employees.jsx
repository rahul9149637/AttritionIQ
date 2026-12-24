import React, { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { Eye, Pencil, Plus, Search, Trash2, X } from 'lucide-react';
import api, { getErrorMessage } from '../services/api';
import { useToast } from '../context/ToastContext';
import {
  Card,
  ConfirmDialog,
  EmptyState,
  ErrorState,
  RiskBadge,
  SkeletonCard,
} from '../components/UI';
import {
  CATEGORICAL_OPTIONS,
  DEFAULT_EMPLOYEE_VALUES,
  EMPLOYEE_FORM_SCHEMA,
  NUMERIC_FIELD_META,
} from '../utils/employeeSchema';

export default function Employees() {
  const [data, setData] = useState({ items: [], total: 0, page: 1, total_pages: 1 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [search, setSearch] = useState('');
  const [department, setDepartment] = useState('');
  const [page, setPage] = useState(1);

  const [modalMode, setModalMode] = useState(null); // 'add' | 'edit' | null
  const [editingId, setEditingId] = useState(null);
  const [detailData, setDetailData] = useState(null);
  const [deleteTarget, setDeleteTarget] = useState(null);

  const { addToast } = useToast();

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(EMPLOYEE_FORM_SCHEMA),
    defaultValues: DEFAULT_EMPLOYEE_VALUES,
  });

  const fetchEmployees = async () => {
    setLoading(true);
    setError(null);
    try {
      const params = { page, page_size: 12 };
      if (search.trim()) params.search = search.trim();
      if (department) params.department = department;
      const res = await api.get('/employees', { params });
      setData(res.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEmployees();
  }, [page, department]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    setPage(1);
    fetchEmployees();
  };

  const openAddModal = () => {
    setEditingId(null);
    reset(DEFAULT_EMPLOYEE_VALUES);
    setModalMode('add');
  };

  const openEditModal = (emp) => {
    setEditingId(emp.id);
    reset(emp);
    setModalMode('edit');
  };

  const openDetailModal = async (id) => {
    try {
      const res = await api.get(`/employees/${id}`);
      setDetailData(res.data);
    } catch (err) {
      addToast(getErrorMessage(err), 'error');
    }
  };

  const onSaveEmployee = async (values) => {
    try {
      if (modalMode === 'add') {
        await api.post('/employees', values);
        addToast('Employee added and risk estimated.', 'success');
      } else if (modalMode === 'edit' && editingId) {
        await api.put(`/employees/${editingId}`, values);
        addToast('Employee updated and risk refreshed.', 'success');
      }
      setModalMode(null);
      fetchEmployees();
    } catch (err) {
      addToast(getErrorMessage(err), 'error');
    }
  };

  const confirmDelete = async () => {
    if (!deleteTarget) return;
    try {
      await api.delete(`/employees/${deleteTarget.id}`);
      addToast(`Employee #${deleteTarget.id} deleted.`, 'success');
      setDeleteTarget(null);
      fetchEmployees();
    } catch (err) {
      addToast(getErrorMessage(err), 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-slate-900 dark:text-white">
            Employee Management
          </h1>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            SQLite-backed workforce records ({data.total} total)
          </p>
        </div>
        <button
          onClick={openAddModal}
          className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 px-4 py-2 text-xs font-medium text-white shadow transition"
        >
          <Plus className="h-4 w-4" />
          Add Employee
        </button>
      </div>

      {/* Filters */}
      <Card className="p-4">
        <form onSubmit={handleSearchSubmit} className="flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="h-4 w-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by job role, department, education field, or ID..."
              className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-900 pl-9 pr-3 py-2 text-xs focus:border-indigo-500 focus:outline-none"
            />
          </div>
          <select
            value={department}
            onChange={(e) => {
              setDepartment(e.target.value);
              setPage(1);
            }}
            className="rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-900 px-3 py-2 text-xs focus:border-indigo-500 focus:outline-none"
          >
            <option value="">All Departments</option>
            {CATEGORICAL_OPTIONS.Department.map((d) => (
              <option key={d} value={d}>
                {d}
              </option>
            ))}
          </select>
          <button
            type="submit"
            className="rounded-xl bg-slate-800 dark:bg-slate-700 hover:bg-slate-700 px-4 py-2 text-xs font-medium text-white"
          >
            Search
          </button>
        </form>
      </Card>

      {/* Table */}
      {loading ? (
        <SkeletonCard rows={6} />
      ) : error ? (
        <ErrorState message={error} onRetry={fetchEmployees} />
      ) : data.items.length === 0 ? (
        <EmptyState />
      ) : (
        <Card className="overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-100 dark:bg-navy-900/70 text-slate-500 dark:text-slate-400">
                <tr>
                  <th className="px-4 py-3">ID</th>
                  <th className="px-4 py-3">Department</th>
                  <th className="px-4 py-3">Job Role</th>
                  <th className="px-4 py-3">Monthly Income</th>
                  <th className="px-4 py-3">OverTime</th>
                  <th className="px-4 py-3">Est. Risk</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-800/80">
                {data.items.map((emp) => (
                  <tr key={emp.id} className="hover:bg-slate-50 dark:hover:bg-navy-800/40">
                    <td className="px-4 py-3 font-mono">#{emp.id}</td>
                    <td className="px-4 py-3 font-medium">{emp.Department}</td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">{emp.JobRole}</td>
                    <td className="px-4 py-3">${emp.MonthlyIncome.toLocaleString()}</td>
                    <td className="px-4 py-3">{emp.OverTime}</td>
                    <td className="px-4 py-3">
                      <RiskBadge risk={emp.latest_risk_category} />
                    </td>
                    <td className="px-4 py-3 text-right space-x-1">
                      <button
                        onClick={() => openDetailModal(emp.id)}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-indigo-400 hover:bg-slate-800/50"
                        title="View details"
                      >
                        <Eye className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => openEditModal(emp)}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-amber-400 hover:bg-slate-800/50"
                        title="Edit"
                      >
                        <Pencil className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => setDeleteTarget(emp)}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-rose-400 hover:bg-slate-800/50"
                        title="Delete"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="flex items-center justify-between border-t border-slate-200 dark:border-slate-800 px-4 py-3 text-xs">
            <span className="text-slate-500">
              Page {data.page} of {data.total_pages}
            </span>
            <div className="flex gap-2">
              <button
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                className="rounded-lg border border-slate-300 dark:border-slate-700 px-3 py-1 disabled:opacity-40"
              >
                Previous
              </button>
              <button
                disabled={page >= data.total_pages}
                onClick={() => setPage((p) => p + 1)}
                className="rounded-lg border border-slate-300 dark:border-slate-700 px-3 py-1 disabled:opacity-40"
              >
                Next
              </button>
            </div>
          </div>
        </Card>
      )}

      {/* Add / Edit Modal */}
      {modalMode && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
          <Card className="max-w-3xl w-full max-h-[90vh] overflow-y-auto p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-base font-semibold">
                {modalMode === 'add' ? 'Add Employee' : `Edit Employee #${editingId}`}
              </h2>
              <button onClick={() => setModalMode(null)} className="text-slate-400 hover:text-white">
                <X className="h-5 w-5" />
              </button>
            </div>
            <form onSubmit={handleSubmit(onSaveEmployee)} className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {Object.entries(CATEGORICAL_OPTIONS).map(([field, options]) => (
                  <div key={field}>
                    <label className="block text-xs font-medium mb-1">{field}</label>
                    <select
                      {...register(field)}
                      className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-900 px-3 py-2 text-xs"
                    >
                      {options.map((o) => (
                        <option key={o} value={o}>
                          {o}
                        </option>
                      ))}
                    </select>
                  </div>
                ))}
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                {NUMERIC_FIELD_META.map(({ name, label }) => (
                  <div key={name}>
                    <label className="block text-xs font-medium mb-1 truncate">{label}</label>
                    <input
                      type="number"
                      {...register(name)}
                      className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-900 px-3 py-1.5 text-xs"
                    />
                    {errors[name] && (
                      <p className="text-[11px] text-rose-500 mt-0.5">{errors[name].message}</p>
                    )}
                  </div>
                ))}
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setModalMode(null)}
                  className="rounded-xl border border-slate-700 px-4 py-2 text-xs"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="rounded-xl bg-indigo-600 hover:bg-indigo-500 px-4 py-2 text-xs font-medium text-white"
                >
                  Save Employee
                </button>
              </div>
            </form>
          </Card>
        </div>
      )}

      {/* Detail Modal */}
      {detailData && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
          <Card className="max-w-xl w-full max-h-[85vh] overflow-y-auto p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-semibold">
                Employee #{detailData.employee.id} — {detailData.employee.JobRole}
              </h2>
              <button onClick={() => setDetailData(null)} className="text-slate-400 hover:text-white">
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="grid grid-cols-2 gap-3 text-xs bg-slate-100 dark:bg-navy-900 p-4 rounded-xl">
              <div>Department: <strong>{detailData.employee.Department}</strong></div>
              <div>Monthly Income: <strong>${detailData.employee.MonthlyIncome}</strong></div>
              <div>OverTime: <strong>{detailData.employee.OverTime}</strong></div>
              <div>Years at Company: <strong>{detailData.employee.YearsAtCompany}</strong></div>
              <div>Job Satisfaction: <strong>{detailData.employee.JobSatisfaction}/4</strong></div>
              <div>
                Est. Risk: <RiskBadge risk={detailData.employee.latest_risk_category} />
              </div>
            </div>
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
                Prediction History
              </h3>
              {detailData.prediction_history.length === 0 ? (
                <p className="text-xs text-slate-500">No prediction history logged yet.</p>
              ) : (
                <div className="space-y-2">
                  {detailData.prediction_history.map((h) => (
                    <div key={h.id} className="flex justify-between items-center text-xs border border-slate-800 rounded-lg p-2.5">
                      <span>{(h.probability * 100).toFixed(1)}% ({h.predicted_label})</span>
                      <RiskBadge risk={h.risk_category} />
                    </div>
                  ))}
                </div>
              )}
            </div>
          </Card>
        </div>
      )}

      <ConfirmDialog
        open={Boolean(deleteTarget)}
        title="Delete Employee Record"
        message={`Are you sure you want to delete Employee #${deleteTarget?.id} (${deleteTarget?.JobRole})? This action cannot be undone.`}
        onConfirm={confirmDelete}
        onCancel={() => setDeleteTarget(null)}
      />
    </div>
  );
}

import React from 'react';
import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import '@testing-library/jest-dom';
import App from '../App';
import ResponsibleAI from '../pages/ResponsibleAI';
import { ThemeProvider } from '../context/ThemeContext';
import { ToastProvider } from '../context/ToastContext';

vi.mock('../services/api', () => ({
  default: {
    get: vi.fn(() =>
      Promise.resolve({
        data: {
          total_employees: 1470,
          historical_records_count: 1470,
          actual_attrition_rate: 16.12,
          risk_groups: { Low: 900, Medium: 350, High: 220 },
          department_attrition: [],
          job_role_distribution: [],
          job_satisfaction_analysis: [],
          overtime_analysis: [],
          work_life_balance_analysis: [],
          recent_predictions: [],
          model_summary: { model_version: '1.0.0', roc_auc: 0.809, f1_score: 0.5192 },
        },
      })
    ),
    post: vi.fn(),
  },
  getErrorMessage: (e) => e?.message || 'Error',
}));

describe('AttritionIQ App Shell', () => {
  it('renders sidebar navigation and dashboard heading', async () => {
    render(<App />);
    expect(screen.getAllByText('AttritionIQ').length).toBeGreaterThan(0);
    expect(screen.getByText('Employee Prediction')).toBeInTheDocument();
    expect(screen.getByText('Employee Management')).toBeInTheDocument();
    expect(await screen.findByText('Executive Attrition Dashboard')).toBeInTheDocument();
  });

  it('renders Responsible AI governance page', () => {
    render(
      <ThemeProvider>
        <ToastProvider>
          <ResponsibleAI />
        </ToastProvider>
      </ThemeProvider>
    );
    expect(screen.getByText(/Responsible AI & Fairness Governance/i)).toBeInTheDocument();
    expect(screen.getByText(/Human Oversight & Intended Use/i)).toBeInTheDocument();
  });
});

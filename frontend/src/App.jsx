import React from 'react';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { ThemeProvider } from './context/ThemeContext';
import { ToastProvider } from './context/ToastContext';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Predict from './pages/Predict';
import Employees from './pages/Employees';
import Analytics from './pages/Analytics';
import ModelPerformance from './pages/ModelPerformance';
import Explainability from './pages/Explainability';
import Datasets from './pages/Datasets';
import Reports from './pages/Reports';
import ResponsibleAI from './pages/ResponsibleAI';
import { Card } from './components/UI';

function ComingSoon({ title, phase }) {
  return (
    <Card className="p-8 text-center">
      <h1 className="text-lg font-semibold">{title}</h1>
      <p className="mt-2 text-xs text-slate-400">Scheduled for {phase}.</p>
    </Card>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <ToastProvider>
        <BrowserRouter>
          <Layout>
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/predict" element={<Predict />} />
              <Route path="/employees" element={<Employees />} />
              <Route path="/analytics" element={<Analytics />} />
              <Route path="/model-performance" element={<ModelPerformance />} />
              <Route path="/explainability" element={<Explainability />} />
              <Route path="/datasets" element={<Datasets />} />
              <Route path="/reports" element={<Reports />} />
              <Route path="/responsible-ai" element={<ResponsibleAI />} />
            </Routes>
          </Layout>
        </BrowserRouter>
      </ToastProvider>
    </ThemeProvider>
  );
}

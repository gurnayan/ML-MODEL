import React, { useState, useEffect } from 'react';
import { X, RefreshCw, Cpu, CheckCircle2, BarChart2, AlertCircle, Sparkles } from 'lucide-react';
import { getModelInfo, trainModel } from '../services/api';

export default function ModelMetricsModal({ isOpen, onClose }) {
  const [modelInfo, setModelInfo] = useState(null);
  const [loading, setLoading] = useState(true);
  const [training, setTraining] = useState(false);
  const [trainStatus, setTrainStatus] = useState(null);

  useEffect(() => {
    if (isOpen) {
      fetchInfo();
    }
  }, [isOpen]);

  const fetchInfo = async () => {
    setLoading(true);
    try {
      const data = await getModelInfo();
      setModelInfo(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleRetrain = async () => {
    setTraining(true);
    setTrainStatus(null);
    try {
      const res = await trainModel();
      setTrainStatus({ success: true, message: 'Model successfully retrained with updated dataset!' });
      await fetchInfo();
    } catch (e) {
      setTrainStatus({ success: false, message: e.message || 'Training failed' });
    } finally {
      setTraining(false);
    }
  };

  if (!isOpen) return null;

  const metrics = modelInfo?.metrics || {};
  const perClass = metrics.per_class_metrics || {};

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md animate-fadeIn">
      <div className="relative w-full max-w-3xl rounded-2xl bg-slate-900 border border-slate-800 shadow-2xl p-6 sm:p-7 max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-800">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-xl bg-brand-500/10 border border-brand-500/30 text-brand-400">
              <Cpu className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white">Machine Learning Transparency & Metrics</h2>
              <p className="text-xs text-slate-400">Architecture, multi-label evaluation, and validation metrics</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content */}
        {loading ? (
          <div className="py-16 text-center space-y-3">
            <div className="w-8 h-8 rounded-full border-2 border-brand-400 border-t-transparent animate-spin mx-auto" />
            <p className="text-xs text-slate-400">Loading model evaluation metrics...</p>
          </div>
        ) : (
          <div className="py-5 space-y-6">
            {/* Architecture & Dataset Overview */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800/80">
                <span className="text-[11px] font-medium text-slate-400 block mb-1 uppercase tracking-wider">Current Pipeline</span>
                <span className="text-xs font-semibold text-white font-mono block">
                  TF-IDF (1-2 ngrams) + OneVsRest(LogisticRegression)
                </span>
                <span className="text-[10px] text-slate-500 mt-1 block">Trained at: {metrics.trained_at || 'N/A'}</span>
              </div>

              <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800/80">
                <span className="text-[11px] font-medium text-brand-400 block mb-1 uppercase tracking-wider">Training Dataset (MMFA-2025)</span>
                <span className="text-xs font-semibold text-slate-200 block">
                  Misleading Medical & Food Ads Dataset (1,787 samples)
                </span>
                <span className="text-[10px] text-slate-400 mt-1 block italic truncate">
                  Taipei Medical University (Shao, 2025)
                </span>
              </div>
            </div>

            {/* Core Evaluation Metrics KPI */}
            <div>
              <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2.5">
                Multi-Label Test Evaluation
              </h4>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="p-3 rounded-xl bg-slate-850 border border-slate-800 text-center">
                  <span className="text-[10px] text-slate-400 font-medium uppercase">Macro F1</span>
                  <div className="text-lg font-extrabold text-white mt-0.5">
                    {metrics.macro_f1 !== undefined ? (metrics.macro_f1 * 100).toFixed(1) + '%' : 'N/A'}
                  </div>
                </div>

                <div className="p-3 rounded-xl bg-slate-850 border border-slate-800 text-center">
                  <span className="text-[10px] text-slate-400 font-medium uppercase">Micro F1</span>
                  <div className="text-lg font-extrabold text-brand-400 mt-0.5">
                    {metrics.micro_f1 !== undefined ? (metrics.micro_f1 * 100).toFixed(1) + '%' : 'N/A'}
                  </div>
                </div>

                <div className="p-3 rounded-xl bg-slate-850 border border-slate-800 text-center">
                  <span className="text-[10px] text-slate-400 font-medium uppercase">Hamming Loss</span>
                  <div className="text-lg font-extrabold text-slate-200 mt-0.5 font-mono">
                    {metrics.hamming_loss !== undefined ? metrics.hamming_loss : 'N/A'}
                  </div>
                </div>

                <div className="p-3 rounded-xl bg-slate-850 border border-slate-800 text-center">
                  <span className="text-[10px] text-slate-400 font-medium uppercase">Dataset Size</span>
                  <div className="text-lg font-extrabold text-white mt-0.5 font-mono">
                    {metrics.num_samples_total || 145} ads
                  </div>
                </div>
              </div>
            </div>

            {/* Per-Class Metrics Table */}
            <div>
              <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2.5">
                Per-Category Classification Breakdown
              </h4>
              <div className="overflow-hidden rounded-xl border border-slate-800 bg-slate-950">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-900/90 text-slate-400 font-semibold border-b border-slate-800">
                    <tr>
                      <th className="py-2.5 px-4">Category</th>
                      <th className="py-2.5 px-3 text-center">Precision</th>
                      <th className="py-2.5 px-3 text-center">Recall</th>
                      <th className="py-2.5 px-3 text-center">F1-Score</th>
                      <th className="py-2.5 px-3 text-center">Test Support</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-850 text-slate-300 font-mono">
                    {Object.entries(perClass).map(([cat, vals]) => (
                      <tr key={cat} className="hover:bg-slate-900/40">
                        <td className="py-2 px-4 font-sans font-medium text-white capitalize">{cat.replace('_', ' ')}</td>
                        <td className="py-2 px-3 text-center">{(vals.precision * 100).toFixed(0)}%</td>
                        <td className="py-2 px-3 text-center">{(vals.recall * 100).toFixed(0)}%</td>
                        <td className="py-2 px-3 text-center text-brand-300 font-semibold">{(vals.f1_score * 100).toFixed(0)}%</td>
                        <td className="py-2 px-3 text-center text-slate-500">{vals.support}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Retrain Action */}
            <div className="p-4 rounded-xl bg-brand-950/20 border border-brand-900/40 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
              <div>
                <h5 className="text-xs font-bold text-white">Retrain Baseline Model</h5>
                <p className="text-[11px] text-slate-400">Re-fits TF-IDF vectorizer and Logistic Regression classifiers.</p>
                {trainStatus && (
                  <p className={`text-[11px] mt-1 font-medium ${trainStatus.success ? 'text-emerald-400' : 'text-rose-400'}`}>
                    {trainStatus.message}
                  </p>
                )}
              </div>
              <button
                onClick={handleRetrain}
                disabled={training}
                className="px-4 py-2 text-xs font-semibold text-brand-300 bg-brand-900/50 hover:bg-brand-850 border border-brand-700/60 rounded-xl transition-all flex items-center gap-2 shrink-0"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${training ? 'animate-spin' : ''}`} />
                <span>{training ? 'Training Pipeline...' : 'Retrain Model Now'}</span>
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

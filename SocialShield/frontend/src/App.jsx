import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import HeroUpload from './components/HeroUpload';
import AnalysisReport from './components/AnalysisReport';
import ModelMetricsModal from './components/ModelMetricsModal';
import HistoryDrawer from './components/HistoryDrawer';
import { analyzeImage, analyzeSample, getSamples, getHealth } from './services/api';
import { Shield, Sparkles, HelpCircle, Check, AlertCircle } from 'lucide-react';

export default function App() {
  const [analysis, setAnalysis] = useState(null);
  const [samples, setSamples] = useState([]);
  const [healthStatus, setHealthStatus] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [errorMessage, setErrorMessage] = useState(null);

  const [isMetricsOpen, setIsMetricsOpen] = useState(false);
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);

  useEffect(() => {
    // Initial fetch of samples and health status
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    try {
      const health = await getHealth();
      setHealthStatus(health);
    } catch (e) {
      console.warn('Backend health check error:', e);
    }

    try {
      const sampleList = await getSamples();
      setSamples(sampleList);
    } catch (e) {
      console.warn('Could not load samples list:', e);
    }
  };

  const handleAnalyzeFile = async (file) => {
    setIsAnalyzing(true);
    setErrorMessage(null);
    try {
      const result = await analyzeImage(file);
      setAnalysis(result);
    } catch (err) {
      setErrorMessage(err.message || 'Failed to complete analysis pipeline.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleAnalyzeSample = async (sampleId) => {
    setIsAnalyzing(true);
    setErrorMessage(null);
    try {
      const result = await analyzeSample(sampleId);
      setAnalysis(result);
    } catch (err) {
      setErrorMessage(err.message || 'Failed to analyze sample advertisement.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleResetScan = () => {
    setAnalysis(null);
    setErrorMessage(null);
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-100 selection:bg-brand-500 selection:text-white">
      {/* Top Navigation */}
      <Navbar
        onOpenMetrics={() => setIsMetricsOpen(true)}
        onOpenHistory={() => setIsHistoryOpen(true)}
        healthStatus={healthStatus}
      />

      {/* Error Banner */}
      {errorMessage && (
        <div className="max-w-4xl mx-auto mt-4 px-4 w-full">
          <div className="p-4 rounded-xl bg-rose-950/60 border border-rose-800/80 text-rose-200 text-xs flex items-center justify-between gap-3 shadow-lg">
            <div className="flex items-center gap-2">
              <AlertCircle className="w-4 h-4 text-rose-400 shrink-0" />
              <span>{errorMessage}</span>
            </div>
            <button
              onClick={() => setErrorMessage(null)}
              className="text-rose-400 hover:text-rose-200 text-xs font-bold"
            >
              Dismiss
            </button>
          </div>
        </div>
      )}

      {/* Main View Container */}
      <main className="flex-1">
        {!analysis ? (
          <HeroUpload
            onAnalyzeFile={handleAnalyzeFile}
            onAnalyzeSample={handleAnalyzeSample}
            samples={samples}
            isAnalyzing={isAnalyzing}
          />
        ) : (
          <AnalysisReport
            analysis={analysis}
            onNewScan={handleResetScan}
          />
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-900 bg-slate-950/80 py-8 mt-12 text-xs text-slate-500">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-center sm:text-left">
          <div className="space-y-1">
            <div className="flex items-center justify-center sm:justify-start gap-2 text-slate-300 font-semibold">
              <Shield className="w-4 h-4 text-brand-400" />
              <span>SocialShield AI</span>
            </div>
            <p className="text-[11px] text-slate-400 max-w-xl">
              SocialShield AI is an AI-powered advertisement transparency tool that combines natural language processing, optical character recognition, and computer vision to identify prominent promotional claims, detect qualifying information, analyze persuasive language, and highlight cases where important qualifications appear substantially less visually prominent than the claims they qualify.
            </p>
          </div>

          <div className="text-[11px] text-slate-500 space-y-1 sm:text-right">
            <div>TF-IDF + Multi-label Logistic Regression Baseline</div>
            <div>Tesseract OCR + OpenCV Spatial Prominence Engine</div>
            <div className="text-slate-400 font-mono">FastAPI • React • PostgreSQL</div>
          </div>
        </div>
      </footer>

      {/* Modals & Drawers */}
      <ModelMetricsModal
        isOpen={isMetricsOpen}
        onClose={() => setIsMetricsOpen(false)}
      />

      <HistoryDrawer
        isOpen={isHistoryOpen}
        onClose={() => setIsHistoryOpen(false)}
        onSelectAnalysis={(selected) => setAnalysis(selected)}
      />
    </div>
  );
}

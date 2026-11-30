import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import LoginPage from './pages/LoginPage';
import SignupPage from './pages/SignupPage';
import Navbar from './components/Navbar';
import HeroUpload from './components/HeroUpload';
import AnalysisReport from './components/AnalysisReport';
import ModelMetricsModal from './components/ModelMetricsModal';
import HistoryDrawer from './components/HistoryDrawer';
import { analyzeImage, analyzeSample, getSamples, getHealth } from './services/api';
import { Shield, AlertCircle } from 'lucide-react';

// ── Protected route: redirect to /login if not authenticated ──
function ProtectedRoute({ children }) {
  const { user } = useAuth();
  return user ? children : <Navigate to="/login" replace />;
}

// ── Main Dashboard ────────────────────────────────────────────
function Dashboard() {
  const [analysis, setAnalysis]       = useState(null);
  const [samples, setSamples]         = useState([]);
  const [healthStatus, setHealthStatus] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [errorMessage, setErrorMessage] = useState(null);
  const [isMetricsOpen, setIsMetricsOpen] = useState(false);
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);

  useEffect(() => { loadInitialData(); }, []);

  const loadInitialData = async () => {
    try { setHealthStatus(await getHealth()); } catch {}
    try { setSamples(await getSamples()); } catch {}
  };

  const handleAnalyzeFile = async (file) => {
    setIsAnalyzing(true);
    setErrorMessage(null);
    try { setAnalysis(await analyzeImage(file)); }
    catch (err) { setErrorMessage(err.message || 'Analysis failed.'); }
    finally { setIsAnalyzing(false); }
  };

  const handleAnalyzeSample = async (sampleId) => {
    setIsAnalyzing(true);
    setErrorMessage(null);
    try { setAnalysis(await analyzeSample(sampleId)); }
    catch (err) { setErrorMessage(err.message || 'Sample analysis failed.'); }
    finally { setIsAnalyzing(false); }
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-100">
      <Navbar
        onOpenMetrics={() => setIsMetricsOpen(true)}
        onOpenHistory={() => setIsHistoryOpen(true)}
        healthStatus={healthStatus}
      />

      {errorMessage && (
        <div className="max-w-4xl mx-auto mt-4 px-4 w-full">
          <div className="p-4 rounded-xl bg-rose-950/60 border border-rose-800/80 text-rose-200 text-xs flex items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <AlertCircle className="w-4 h-4 text-rose-400 shrink-0" />
              <span>{errorMessage}</span>
            </div>
            <button onClick={() => setErrorMessage(null)} className="text-rose-400 hover:text-rose-200 font-bold">
              Dismiss
            </button>
          </div>
        </div>
      )}

      <main className="flex-1">
        {!analysis ? (
          <HeroUpload
            onAnalyzeFile={handleAnalyzeFile}
            onAnalyzeSample={handleAnalyzeSample}
            samples={samples}
            isAnalyzing={isAnalyzing}
          />
        ) : (
          <AnalysisReport analysis={analysis} onNewScan={() => { setAnalysis(null); setErrorMessage(null); }} />
        )}
      </main>

      <footer className="border-t border-slate-900 bg-slate-950/80 py-8 mt-12 text-xs text-slate-500">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2 text-slate-300 font-semibold">
              <Shield className="w-4 h-4 text-brand-400" />
              <span>SocialShield AI</span>
            </div>
            <p className="text-[11px] text-slate-400 max-w-xl">
              AI-powered advertisement transparency tool combining NLP, OCR, and computer vision.
            </p>
          </div>
          <div className="text-[11px] text-slate-500 text-right space-y-1">
            <div>TF-IDF + Multi-label Logistic Regression</div>
            <div>Tesseract OCR + OpenCV</div>
            <div className="text-slate-400 font-mono">FastAPI • React • SQLite</div>
          </div>
        </div>
      </footer>

      <ModelMetricsModal isOpen={isMetricsOpen} onClose={() => setIsMetricsOpen(false)} />
      <HistoryDrawer
        isOpen={isHistoryOpen}
        onClose={() => setIsHistoryOpen(false)}
        onSelectAnalysis={setAnalysis}
      />
    </div>
  );
}

// ── Root App with Router ──────────────────────────────────────
export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/signup" element={<SignupPage />} />
          <Route path="/*" element={<Dashboard />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

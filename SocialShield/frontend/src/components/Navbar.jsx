import React from 'react';
import { ShieldCheck, Cpu, History, Sparkles, Activity } from 'lucide-react';

export default function Navbar({ onOpenMetrics, onOpenHistory, healthStatus }) {
  return (
    <header className="sticky top-0 z-40 w-full border-b border-slate-800/80 bg-slate-950/80 backdrop-blur-xl">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Brand */}
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-brand-600 via-brand-500 to-cyan-400 p-0.5 shadow-lg shadow-brand-500/20 flex items-center justify-center">
            <div className="w-full h-full bg-slate-950 rounded-[10px] flex items-center justify-center">
              <ShieldCheck className="w-5 h-5 text-brand-400" />
            </div>
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xl font-bold tracking-tight bg-gradient-to-r from-white via-slate-100 to-slate-400 bg-clip-text text-transparent">
                SocialShield <span className="text-brand-400">AI</span>
              </span>
              <span className="px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wider bg-brand-500/10 text-brand-300 border border-brand-500/20 rounded-full">
                Transparency Engine
              </span>
            </div>
          </div>
        </div>

        {/* Actions & Status */}
        <div className="flex items-center gap-3">
          {/* Health Status Indicator */}
          <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-900 border border-slate-800 text-xs text-slate-300">
            <span className={`w-2 h-2 rounded-full ${healthStatus?.status === 'healthy' ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'}`} />
            <span>{healthStatus?.status === 'healthy' ? 'Engine Online' : 'Connecting...'}</span>
            {healthStatus?.tesseract_available && (
              <span className="text-[11px] text-slate-500 border-l border-slate-700 pl-2">
                OCR Ready
              </span>
            )}
          </div>

          {/* History Button */}
          <button
            onClick={onOpenHistory}
            className="flex items-center gap-2 px-3.5 py-2 text-xs font-medium text-slate-300 hover:text-white bg-slate-900/90 hover:bg-slate-800/90 border border-slate-800 hover:border-slate-700 rounded-xl transition-all shadow-sm"
            title="View Past Scanned Advertisements"
          >
            <History className="w-4 h-4 text-slate-400" />
            <span className="hidden md:inline">Scan History</span>
          </button>

          {/* Model Metrics Button */}
          <button
            onClick={onOpenMetrics}
            className="flex items-center gap-2 px-3.5 py-2 text-xs font-medium text-brand-300 hover:text-brand-200 bg-brand-950/40 hover:bg-brand-900/40 border border-brand-800/50 hover:border-brand-700 rounded-xl transition-all shadow-sm shadow-brand-950/30"
            title="Inspect Model Performance & Architecture"
          >
            <Cpu className="w-4 h-4 text-brand-400" />
            <span>Model Transparency</span>
          </button>
        </div>
      </div>
    </header>
  );
}

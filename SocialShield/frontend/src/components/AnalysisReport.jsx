import React, { useState } from 'react';
import { 
  AlertTriangle, 
  ShieldCheck, 
  Scale, 
  Eye, 
  Layers, 
  CheckCircle2, 
  HelpCircle, 
  FileText, 
  Zap, 
  TrendingUp, 
  Flame, 
  Info,
  ChevronDown,
  ChevronUp,
  Sliders,
  ExternalLink,
  Sparkles
} from 'lucide-react';

export default function AnalysisReport({ analysis, onNewScan }) {
  const [viewMode, setViewMode] = useState('annotated'); // 'annotated' | 'original'
  const [showRawOcr, setShowRawOcr] = useState(false);

  if (!analysis) return null;

  const gap = analysis.gap_analysis || {};
  const hasGap = gap.has_gap;
  const claims = analysis.main_claims || [];
  const qualifications = analysis.qualifications || [];
  const signals = analysis.detected_signals || [];
  const scores = analysis.manipulation_scores || {};
  const visual = analysis.visual_analysis || {};

  const categoryLabels = {
    urgency: { label: 'Urgency & Deadlines', icon: Zap, color: 'from-amber-500 to-orange-500' },
    fomo: { label: 'Fear of Missing Out (FOMO)', icon: Flame, color: 'from-rose-500 to-pink-500' },
    social_pressure: { label: 'Social Proof & Pressure', icon: TrendingUp, color: 'from-blue-500 to-indigo-500' },
    fear: { label: 'Fear & Risk Amplification', icon: AlertTriangle, color: 'from-red-600 to-rose-500' },
    sensationalism: { label: 'Sensationalism & Hyperbole', icon: Sparkles, color: 'from-purple-500 to-violet-500' },
    clickbait: { label: 'Clickbait & Curiosity Gaps', icon: Eye, color: 'from-cyan-500 to-teal-500' },
  };

  return (
    <div className="w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8 animate-fadeIn">
      {/* Top Action Bar */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 pb-4 border-b border-slate-800">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono text-slate-400">Analysis ID: #{analysis.analysis_id || 'LIVE-SCAN'}</span>
            <span className="text-slate-600">•</span>
            <span className="text-xs text-slate-400 font-mono">{analysis.original_filename}</span>
            <span className="text-slate-600">•</span>
            <span className="text-xs text-brand-400 font-mono">Model v{analysis.model_version}</span>
          </div>
          <h2 className="text-xl sm:text-2xl font-bold text-white mt-1">
            Advertisement Transparency Analysis
          </h2>
        </div>

        <button
          onClick={onNewScan}
          className="px-4 py-2 text-xs font-semibold text-slate-200 bg-slate-850 hover:bg-slate-800 border border-slate-700 rounded-xl transition-all shadow flex items-center gap-2"
        >
          <Sliders className="w-3.5 h-3.5" />
          <span>Analyze Another Advertisement</span>
        </button>
      </div>

      {/* Signature Gap Banner */}
      {hasGap ? (
        <div className="glass-panel-glow-amber rounded-2xl p-6 sm:p-7 border border-amber-500/40 relative overflow-hidden">
          <div className="absolute top-0 right-0 w-64 h-64 bg-amber-500/10 rounded-full blur-3xl -z-10 pointer-events-none" />
          <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
            <div className="space-y-2 max-w-3xl">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-amber-500/20 text-amber-300 border border-amber-500/30 text-xs font-bold uppercase tracking-wider">
                <AlertTriangle className="w-4 h-4 text-amber-400" />
                <span>Potential Claim–Qualification Prominence Gap Detected</span>
              </div>
              <p className="text-sm sm:text-base text-slate-100 font-medium leading-relaxed">
                {gap.explanations?.[0] || 'The advertisement presents a prominent promotional claim while the detected qualifying information appears substantially less visually prominent.'}
              </p>
              <p className="text-xs text-slate-400 italic">
                Note: This identifies information-quality signals and relative visual prominence, not fraudulent intent.
              </p>
            </div>

            {/* Gap Metrics Box */}
            <div className="flex items-center gap-4 p-4 rounded-xl bg-slate-950/70 border border-amber-500/30 shrink-0">
              <div className="text-center px-2">
                <div className="text-[10px] text-slate-400 font-medium uppercase tracking-wider">Main Claim</div>
                <div className="text-base font-extrabold text-cyan-400">
                  {gap.claim_prominence || 'HIGH'}
                </div>
                <div className="text-[10px] text-slate-500 font-mono">Score: {gap.claim_score}</div>
              </div>

              <div className="h-8 w-px bg-slate-800" />

              <div className="text-center px-2">
                <div className="text-[10px] text-slate-400 font-medium uppercase tracking-wider">Qualification</div>
                <div className="text-base font-extrabold text-amber-400">
                  {gap.qualification_prominence || 'LOW'}
                </div>
                <div className="text-[10px] text-slate-500 font-mono">Score: {gap.qualification_score}</div>
              </div>

              <div className="h-8 w-px bg-slate-800" />

              <div className="text-center px-2">
                <div className="text-[10px] text-slate-400 font-medium uppercase tracking-wider">Prominence Ratio</div>
                <div className="text-lg font-black text-white">
                  {gap.prominence_ratio || '1.0'}x
                </div>
                <div className="text-[10px] text-amber-400 font-semibold">Disparity</div>
              </div>
            </div>
          </div>
        </div>
      ) : (
        <div className="glass-panel-glow-cyan rounded-2xl p-6 border border-cyan-500/30">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center shrink-0">
              <ShieldCheck className="w-5 h-5 text-cyan-400" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                {qualifications.length > 0 ? 'Balanced Presentation Signal' : 'Promotional Headline Analysis'}
              </h3>
              <p className="text-xs text-slate-300 mt-0.5">
                {qualifications.length > 0
                  ? 'Promotional claims and qualifying disclaimers appear in balanced visual prominence.'
                  : 'Promotional claim detected without separate qualifying disclaimers in visible text.'}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Main Analysis Layout Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Left Column: Visual Overlay & Image Inspector */}
        <div className="lg:col-span-6 space-y-6">
          <div className="glass-panel rounded-2xl p-5 border border-slate-800 space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Eye className="w-4 h-4 text-brand-400" />
                <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                  Visual Layout & Prominence Inspector
                </h3>
              </div>

              {/* Toggle Buttons */}
              <div className="flex items-center rounded-lg bg-slate-900 border border-slate-800 p-0.5 text-xs font-medium">
                <button
                  onClick={() => setViewMode('annotated')}
                  className={`px-3 py-1 rounded-md transition-all ${
                    viewMode === 'annotated'
                      ? 'bg-brand-500 text-slate-950 font-bold shadow'
                      : 'text-slate-400 hover:text-white'
                  }`}
                >
                  CV Overlay
                </button>
                <button
                  onClick={() => setViewMode('original')}
                  className={`px-3 py-1 rounded-md transition-all ${
                    viewMode === 'original'
                      ? 'bg-slate-750 text-white shadow'
                      : 'text-slate-400 hover:text-white'
                  }`}
                >
                  Original
                </button>
              </div>
            </div>

            {/* Image Box */}
            <div className="relative rounded-xl overflow-hidden border border-slate-800 bg-slate-950/80 shadow-2xl flex items-center justify-center min-h-[320px]">
              {viewMode === 'annotated' && analysis.annotated_image ? (
                <img
                  src={analysis.annotated_image}
                  alt="Annotated Advertisement with CV Bounding Boxes"
                  className="w-full h-auto object-contain max-h-[500px]"
                />
              ) : (
                <img
                  src={`/api/samples/${analysis.original_filename}`}
                  onError={(e) => {
                    // Fallback to annotated if direct sample url not found
                    e.target.src = analysis.annotated_image;
                  }}
                  alt="Original Advertisement"
                  className="w-full h-auto object-contain max-h-[500px]"
                />
              )}
            </div>

            {/* Legend */}
            <div className="flex flex-wrap items-center gap-4 text-xs pt-1 px-1">
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 rounded bg-cyan-400 border border-cyan-300" />
                <span className="text-slate-300 font-medium">Main Claim (High Prominence)</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 rounded bg-amber-500 border border-amber-400" />
                <span className="text-slate-300 font-medium">Qualification / Disclaimer (Low Prominence)</span>
              </div>
            </div>
          </div>

          {/* Visual Prominence Comparison Card */}
          <div className="glass-panel rounded-2xl p-5 border border-slate-800 space-y-4">
            <div className="flex items-center gap-2">
              <Scale className="w-4 h-4 text-cyan-400" />
              <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                Visual Prominence Metrics
              </h3>
            </div>

            <div className="space-y-4">
              {/* Claim Prominence Bar */}
              <div>
                <div className="flex justify-between text-xs mb-1.5 font-medium">
                  <span className="text-cyan-300">Main Promotional Claim Visual Prominence</span>
                  <span className="text-cyan-400 font-mono font-bold">{gap.claim_score || 80}/100 ({gap.claim_prominence || 'HIGH'})</span>
                </div>
                <div className="w-full h-3 rounded-full bg-slate-900 overflow-hidden border border-slate-800">
                  <div
                    className="h-full bg-gradient-to-r from-cyan-500 to-teal-400 rounded-full transition-all duration-700"
                    style={{ width: `${gap.claim_score || 80}%` }}
                  />
                </div>
              </div>

              {/* Qualification Prominence Bar */}
              <div>
                <div className="flex justify-between text-xs mb-1.5 font-medium">
                  <span className="text-amber-300">Qualifying Disclaimer Visual Prominence</span>
                  <span className="text-amber-400 font-mono font-bold">{gap.qualification_score || 25}/100 ({gap.qualification_prominence || 'LOW'})</span>
                </div>
                <div className="w-full h-3 rounded-full bg-slate-900 overflow-hidden border border-slate-800">
                  <div
                    className="h-full bg-gradient-to-r from-amber-500 to-orange-500 rounded-full transition-all duration-700"
                    style={{ width: `${gap.qualification_score || 25}%` }}
                  />
                </div>
              </div>

              {/* Area & Size Comparison Table */}
              <div className="grid grid-cols-2 gap-3 pt-2">
                <div className="p-3 rounded-xl bg-slate-900/70 border border-slate-800 text-xs">
                  <span className="text-slate-400 block mb-1">Prominence Ratio</span>
                  <span className="text-lg font-bold text-white font-mono">{gap.prominence_ratio || '1.0'}x</span>
                  <span className="text-[10px] text-slate-500 block mt-0.5">Claim score vs Disclaimer</span>
                </div>
                <div className="p-3 rounded-xl bg-slate-900/70 border border-slate-800 text-xs">
                  <span className="text-slate-400 block mb-1">Area Disparity Ratio</span>
                  <span className="text-lg font-bold text-white font-mono">{gap.area_ratio || '1.0'}x</span>
                  <span className="text-[10px] text-slate-500 block mt-0.5">Pixel bounding area ratio</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Claims, Qualifications, NLP Signals & Explanations */}
        <div className="lg:col-span-6 space-y-6">
          {/* Detected Claims & Disclaimers Accordion / Cards */}
          <div className="glass-panel rounded-2xl p-5 border border-slate-800 space-y-4">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
              <FileText className="w-4 h-4 text-brand-400" />
              <span>Extracted Claims & Qualifications</span>
            </h3>

            {/* Claims List */}
            <div className="space-y-2">
              <span className="text-xs font-semibold text-cyan-400 uppercase tracking-wider block">
                Main Promotional Claims ({claims.length})
              </span>
              {claims.length > 0 ? (
                claims.map((c, idx) => (
                  <div
                    key={idx}
                    className="p-3.5 rounded-xl bg-cyan-950/20 border border-cyan-800/40 flex items-start justify-between gap-3"
                  >
                    <div className="space-y-1">
                      <div className="text-xs font-bold text-white font-mono">
                        "{c.text}"
                      </div>
                      <div className="flex items-center gap-2 text-[10px] text-slate-400">
                        <span>Position: {c.vertical_position || 'top'}</span>
                        <span>•</span>
                        <span>Confidence: {(c.confidence * 100).toFixed(0)}%</span>
                      </div>
                    </div>
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold uppercase bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 shrink-0">
                      {c.prominence_level || 'HIGH'} ({c.prominence_score})
                    </span>
                  </div>
                ))
              ) : (
                <p className="text-xs text-slate-500 italic">No prominent promotional claim identified.</p>
              )}
            </div>

            {/* Qualifications List */}
            <div className="space-y-2 pt-2">
              <span className="text-xs font-semibold text-amber-400 uppercase tracking-wider block">
                Detected Qualifications & Disclaimers ({qualifications.length})
              </span>
              {qualifications.length > 0 ? (
                qualifications.map((q, idx) => (
                  <div
                    key={idx}
                    className="p-3.5 rounded-xl bg-amber-950/20 border border-amber-800/40 flex items-start justify-between gap-3"
                  >
                    <div className="space-y-1">
                      <div className="text-xs font-medium text-slate-200 italic font-mono">
                        "{q.text}"
                      </div>
                      <div className="flex items-center gap-2 text-[10px] text-slate-400">
                        <span>Position: {q.vertical_position || 'bottom footer'}</span>
                        <span>•</span>
                        <span>Confidence: {(q.confidence * 100).toFixed(0)}%</span>
                      </div>
                    </div>
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold uppercase bg-amber-500/20 text-amber-300 border border-amber-500/30 shrink-0">
                      {q.prominence_level || 'LOW'} ({q.prominence_score})
                    </span>
                  </div>
                ))
              ) : (
                <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-xs text-slate-400">
                  No explicit qualifying disclaimer statement detected in visible text.
                </div>
              )}
            </div>
          </div>

          {/* Persuasive Language Multi-Label Analysis */}
          <div className="glass-panel rounded-2xl p-5 border border-slate-800 space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-purple-400" />
                <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                  Persuasive Language Multi-Label Classification
                </h3>
              </div>
              <span className="text-[10px] px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 font-mono">
                TF-IDF + Logistic Reg
              </span>
            </div>

            {/* Signals Progress Bars */}
            <div className="space-y-3">
              {['urgency', 'fomo', 'social_pressure', 'sensationalism', 'fear', 'clickbait'].map((cat) => {
                const score = scores[cat] || 0;
                const percentage = Math.round(score * 100);
                const conf = categoryLabels[cat] || { label: cat, color: 'from-slate-500 to-slate-400' };
                const isHigh = score >= 0.50;

                return (
                  <div key={cat} className="space-y-1">
                    <div className="flex justify-between items-center text-xs">
                      <span className={`font-medium ${isHigh ? 'text-white' : 'text-slate-400'}`}>
                        {conf.label}
                      </span>
                      <div className="flex items-center gap-2">
                        {isHigh && (
                          <span className="text-[10px] px-1.5 py-0.2 rounded bg-purple-500/10 text-purple-300 border border-purple-500/20">
                            Active Signal
                          </span>
                        )}
                        <span className={`font-mono font-bold ${isHigh ? 'text-purple-300' : 'text-slate-500'}`}>
                          {percentage}%
                        </span>
                      </div>
                    </div>
                    <div className="w-full h-2 rounded-full bg-slate-900 overflow-hidden border border-slate-800/80">
                      <div
                        className={`h-full bg-gradient-to-r ${conf.color} rounded-full transition-all duration-700`}
                        style={{ width: `${percentage}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Transparent Explanations Box */}
            {signals.length > 0 && (
              <div className="pt-3 border-t border-slate-800 space-y-2">
                <span className="text-xs font-semibold text-slate-300 uppercase tracking-wider block">
                  Explanatory Findings ({signals.length})
                </span>
                <div className="space-y-2">
                  {signals.map((sig, idx) => (
                    <div key={idx} className="p-2.5 rounded-lg bg-slate-900/80 border border-slate-800 text-xs text-slate-300 leading-relaxed">
                      <div className="font-semibold text-purple-300 mb-0.5 flex items-center gap-1.5">
                        <span className="w-1.5 h-1.5 rounded-full bg-purple-400" />
                        {sig.display_name} ({sig.percentage}%)
                      </div>
                      <p>{sig.explanation}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* What to Check / Actionable Consumer Checklist */}
          <div className="glass-panel rounded-2xl p-5 border border-slate-800 space-y-3">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                What to Check (Consumer Guidance)
              </h3>
            </div>
            
            <ul className="space-y-2 text-xs text-slate-300">
              {(analysis.what_to_check || []).map((item, idx) => (
                <li key={idx} className="flex items-start gap-2 p-2 rounded-lg bg-slate-900/50 border border-slate-800/60">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0 mt-0.5" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Raw OCR Text Hierarchy Explorer (Collapsible) */}
          <div className="glass-panel rounded-2xl p-4 border border-slate-800">
            <button
              onClick={() => setShowRawOcr(!showRawOcr)}
              className="w-full flex items-center justify-between text-xs font-semibold text-slate-300 hover:text-white"
            >
              <div className="flex items-center gap-2">
                <Layers className="w-4 h-4 text-slate-400" />
                <span>Extracted OCR Text & Spatial Regions ({visual.regions?.length || 0} blocks)</span>
              </div>
              {showRawOcr ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
            </button>

            {showRawOcr && (
              <div className="mt-3 pt-3 border-t border-slate-800 space-y-2">
                <div className="max-h-48 overflow-y-auto space-y-1.5 pr-1 font-mono text-[11px]">
                  {(visual.regions || []).map((reg, idx) => (
                    <div key={idx} className="p-2 rounded bg-slate-950 border border-slate-850 flex items-center justify-between text-slate-300">
                      <span className="truncate max-w-[280px]">"{reg.text}"</span>
                      <span className="text-[10px] text-slate-500 font-sans">
                        {reg.prominence_level} ({reg.prominence_score})
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

import React, { useState, useRef } from 'react';
import { UploadCloud, Image as ImageIcon, Sparkles, AlertCircle, ArrowRight, CheckCircle2, Shield, Eye } from 'lucide-react';

export default function HeroUpload({ onAnalyzeFile, onAnalyzeSample, samples = [], isAnalyzing }) {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [selectedSampleId, setSelectedSampleId] = useState(null);
  const fileInputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      processSelectedFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      processSelectedFile(e.target.files[0]);
    }
  };

  const processSelectedFile = (file) => {
    const validTypes = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp'];
    if (!validTypes.includes(file.type)) {
      alert('Please upload a valid image file (PNG, JPG, or JPEG).');
      return;
    }
    setSelectedFile(file);
    setSelectedSampleId(null);
    const objectUrl = URL.createObjectURL(file);
    setPreviewUrl(objectUrl);
  };

  const handleSelectSample = (sample) => {
    setSelectedSampleId(sample.id);
    setSelectedFile(null);
    setPreviewUrl(`/api/samples/${sample.id}.jpg`);
  };

  const handleTriggerAnalysis = () => {
    if (selectedFile) {
      onAnalyzeFile(selectedFile);
    } else if (selectedSampleId) {
      onAnalyzeSample(selectedSampleId);
    }
  };

  return (
    <div className="w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 md:py-12">
      {/* Hero Header */}
      <div className="text-center max-w-3xl mx-auto mb-10">
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-300 text-xs font-medium mb-4 backdrop-blur-md">
          <Sparkles className="w-3.5 h-3.5 text-brand-400" />
          <span>AI-Powered Advertisement Transparency & Prominence Analysis</span>
        </div>
        
        <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-white mb-4 leading-tight">
          Understand what advertisements <span className="bg-gradient-to-r from-cyan-400 via-brand-300 to-teal-200 bg-clip-text text-transparent">emphasize</span> — and what they <span className="text-amber-400">qualify</span>.
        </h1>
        
        <p className="text-sm sm:text-base text-slate-300 leading-relaxed max-w-2xl mx-auto">
          SocialShield AI combines computer vision, OCR, and multi-label NLP to detect prominent claims, uncover fine-print disclaimers, and calculate visual prominence gaps without making accusatory assumptions.
        </p>
      </div>

      {/* Main Upload / Sandbox Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Left: Upload Dropzone & Action Box */}
        <div className="lg:col-span-7 space-y-4">
          <div
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`relative group cursor-pointer rounded-2xl border-2 border-dashed p-8 sm:p-10 text-center transition-all duration-300 ${
              dragActive
                ? 'border-brand-400 bg-brand-950/30 ring-4 ring-brand-500/10'
                : previewUrl
                ? 'border-brand-500/40 bg-slate-900/80 shadow-lg'
                : 'border-slate-800 hover:border-slate-700 bg-slate-900/50 hover:bg-slate-900/80'
            }`}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".png,.jpg,.jpeg,.webp"
              onChange={handleFileChange}
              className="hidden"
            />

            {previewUrl ? (
              <div className="relative flex flex-col items-center">
                <div className="relative rounded-xl overflow-hidden border border-slate-700 max-h-72 w-full max-w-md shadow-2xl bg-black/50">
                  <img
                    src={previewUrl}
                    alt="Advertisement Preview"
                    className="w-full h-full object-contain mx-auto"
                  />
                  {isAnalyzing && (
                    <div className="absolute inset-0 bg-slate-950/60 backdrop-blur-[2px] flex flex-col items-center justify-center gap-3">
                      <div className="relative w-12 h-12">
                        <div className="absolute inset-0 rounded-full border-2 border-brand-500/20" />
                        <div className="absolute inset-0 rounded-full border-2 border-brand-400 border-t-transparent animate-spin" />
                      </div>
                      <div className="text-xs font-semibold text-brand-300 tracking-wider uppercase animate-pulse">
                        Scanning Text & Prominence...
                      </div>
                      {/* Animated scanning line */}
                      <div className="absolute left-0 right-0 h-0.5 bg-gradient-to-r from-transparent via-brand-400 to-transparent shadow-[0_0_15px_#2dd4bf] animate-scan" />
                    </div>
                  )}
                </div>

                <div className="mt-4 flex items-center justify-between w-full max-w-md px-2 text-xs text-slate-400">
                  <span className="truncate max-w-[240px] font-mono text-slate-300">
                    {selectedFile ? selectedFile.name : `Sample: ${selectedSampleId}`}
                  </span>
                  <span className="text-brand-400 hover:text-brand-300">Click to change image</span>
                </div>
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center space-y-4 py-6">
                <div className="w-16 h-16 rounded-2xl bg-slate-800/80 border border-slate-700/80 flex items-center justify-center group-hover:scale-105 transition-transform duration-200">
                  <UploadCloud className="w-8 h-8 text-brand-400" />
                </div>
                <div>
                  <h3 className="text-base font-semibold text-white">
                    Upload Advertisement Image
                  </h3>
                  <p className="text-xs text-slate-400 mt-1">
                    Drag and drop screenshot or click to browse
                  </p>
                </div>
                <div className="flex items-center gap-2 text-[11px] text-slate-500 font-medium">
                  <span className="px-2 py-0.5 rounded bg-slate-800 border border-slate-700">PNG</span>
                  <span className="px-2 py-0.5 rounded bg-slate-800 border border-slate-700">JPG</span>
                  <span className="px-2 py-0.5 rounded bg-slate-800 border border-slate-700">JPEG</span>
                </div>
              </div>
            )}
          </div>

          {/* Action Button */}
          <button
            onClick={handleTriggerAnalysis}
            disabled={(!selectedFile && !selectedSampleId) || isAnalyzing}
            className={`w-full py-3.5 px-6 rounded-xl font-semibold text-sm flex items-center justify-center gap-2.5 transition-all shadow-lg ${
              (!selectedFile && !selectedSampleId) || isAnalyzing
                ? 'bg-slate-800 text-slate-500 cursor-not-allowed border border-slate-700/50'
                : 'bg-gradient-to-r from-brand-600 via-brand-500 to-teal-500 hover:from-brand-500 hover:to-teal-400 text-slate-950 font-bold shadow-brand-500/20 hover:shadow-brand-500/30 hover:scale-[1.01]'
            }`}
          >
            {isAnalyzing ? (
              <>
                <div className="w-4 h-4 rounded-full border-2 border-slate-950 border-t-transparent animate-spin" />
                <span>Running SocialShield AI Pipeline...</span>
              </>
            ) : (
              <>
                <Eye className="w-4 h-4" />
                <span>Analyze Advertisement</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </div>

        {/* Right: Instant 1-Click Demo Samples */}
        <div className="lg:col-span-5 space-y-4">
          <div className="glass-panel rounded-2xl p-5 border border-slate-800">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-cyan-400" />
                <h3 className="text-sm font-bold text-white uppercase tracking-wider">
                  Try Demo Advertisements
                </h3>
              </div>
              <span className="text-[11px] text-slate-400">1-Click Test Drive</span>
            </div>

            <p className="text-xs text-slate-300 mb-4 leading-relaxed">
              Select one of the pre-rendered realistic advertisement scenarios to inspect OCR bounding boxes and claim–qualification gaps:
            </p>

            <div className="space-y-2.5">
              {(Array.isArray(samples) ? samples : []).map((s) => {
                const isSelected = selectedSampleId === s.id;
                return (
                  <div
                    key={s.id}
                    onClick={() => handleSelectSample(s)}
                    className={`p-3.5 rounded-xl border transition-all cursor-pointer flex items-center justify-between gap-3 ${
                      isSelected
                        ? 'border-brand-400 bg-brand-950/40 shadow-md ring-1 ring-brand-400/30'
                        : 'border-slate-800/80 bg-slate-900/60 hover:bg-slate-850 hover:border-slate-700'
                    }`}
                  >
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-semibold text-white">{s.title}</span>
                        <span className="text-[10px] px-2 py-0.2 rounded-full bg-slate-800 text-slate-400 border border-slate-700">
                          {s.category}
                        </span>
                      </div>
                      <div className="text-[11px] font-mono text-cyan-300 truncate max-w-[260px]">
                        "{s.headline}"
                      </div>
                      <div className="text-[10px] text-slate-400 italic truncate max-w-[260px]">
                        {s.disclaimer_hint}
                      </div>
                    </div>

                    <div className="flex items-center">
                      {isSelected ? (
                        <div className="w-6 h-6 rounded-full bg-brand-400 text-slate-950 flex items-center justify-center shadow">
                          <CheckCircle2 className="w-4 h-4" />
                        </div>
                      ) : (
                        <button className="px-2.5 py-1 text-[11px] font-medium text-slate-300 bg-slate-800 hover:bg-slate-700 rounded-lg border border-slate-700 transition-colors">
                          Select
                        </button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

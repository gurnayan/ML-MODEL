import React from 'react';
import { ShieldCheck, Cpu, History, LogOut, UserCircle } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Navbar({ onOpenMetrics, onOpenHistory, healthStatus }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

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
              <span className="hidden sm:inline px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wider bg-brand-500/10 text-brand-300 border border-brand-500/20 rounded-full">
                Transparency Engine
              </span>
            </div>
          </div>
        </div>

        {/* Actions & Status */}
        <div className="flex items-center gap-2 sm:gap-3">
          {/* Health Status */}
          <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-900 border border-slate-800 text-xs text-slate-300">
            <span className={`w-2 h-2 rounded-full ${healthStatus?.status === 'healthy' ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'}`} />
            <span>{healthStatus?.status === 'healthy' ? 'Engine Online' : 'Connecting...'}</span>
            {healthStatus?.tesseract_available && (
              <span className="text-[11px] text-slate-500 border-l border-slate-700 pl-2">OCR Ready</span>
            )}
          </div>

          {/* History Button */}
          <button
            onClick={onOpenHistory}
            className="flex items-center gap-2 px-3 py-2 text-xs font-medium text-slate-300 hover:text-white bg-slate-900/90 hover:bg-slate-800/90 border border-slate-800 hover:border-slate-700 rounded-xl transition-all"
            title="View Past Scanned Advertisements"
          >
            <History className="w-4 h-4 text-slate-400" />
            <span className="hidden md:inline">History</span>
          </button>

          {/* Model Metrics */}
          <button
            onClick={onOpenMetrics}
            className="flex items-center gap-2 px-3 py-2 text-xs font-medium text-brand-300 hover:text-brand-200 bg-brand-950/40 hover:bg-brand-900/40 border border-brand-800/50 hover:border-brand-700 rounded-xl transition-all"
            title="Inspect Model Performance & Architecture"
          >
            <Cpu className="w-4 h-4 text-brand-400" />
            <span className="hidden md:inline">Model Info</span>
          </button>

          {/* User / Auth */}
          {user ? (
            <div className="flex items-center gap-2 pl-2 border-l border-slate-800 ml-1">
              <div className="hidden sm:flex items-center gap-1.5 text-xs text-slate-400">
                <UserCircle className="w-4 h-4 text-brand-400" />
                <span className="max-w-[100px] truncate">{user.name}</span>
              </div>
              <button
                onClick={handleLogout}
                title="Sign out"
                className="flex items-center gap-1.5 px-3 py-2 text-xs font-medium text-slate-400 hover:text-rose-400 bg-slate-900/80 hover:bg-rose-950/30 border border-slate-800 hover:border-rose-800/50 rounded-xl transition-all"
              >
                <LogOut className="w-4 h-4" />
                <span className="hidden sm:inline">Sign out</span>
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-2 pl-2 border-l border-slate-800 ml-1">
              <Link
                to="/login"
                className="px-3 py-2 text-xs font-medium text-slate-300 hover:text-white bg-slate-900/80 hover:bg-slate-800 border border-slate-700 rounded-xl transition-all"
              >
                Sign in
              </Link>
              <Link
                to="/signup"
                className="px-3 py-2 text-xs font-medium text-white bg-brand-600 hover:bg-brand-500 rounded-xl transition-all"
              >
                Sign up
              </Link>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}

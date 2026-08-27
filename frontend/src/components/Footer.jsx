import React from 'react';
import Logo from './Logo';

export default function Footer({ onSelectCategory }) {
  return (
    <footer className="mt-16 border-t border-slate-200 dark:border-slate-800 bg-white dark:bg-navy-950 py-10 transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col md:flex-row items-center justify-between gap-6">
          
          {/* Brand & Mission */}
          <div className="text-center md:text-left">
            <Logo size="small" onClick={() => onSelectCategory('all')} />
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-2 max-w-sm">
              AI-powered news discovery and intelligence. Delivering verified headlines, concise summaries, and grounded answers.
            </p>
          </div>

          {/* Quick Category Links */}
          <div className="flex flex-wrap justify-center gap-x-5 gap-y-2 text-xs font-medium text-slate-600 dark:text-slate-400">
            <button onClick={() => onSelectCategory('pakistan')} className="hover:text-emerald-600 dark:hover:text-emerald-400 transition-colors">
              Pakistan
            </button>
            <button onClick={() => onSelectCategory('technology')} className="hover:text-emerald-600 dark:hover:text-emerald-400 transition-colors">
              Technology
            </button>
            <button onClick={() => onSelectCategory('ai')} className="hover:text-emerald-600 dark:hover:text-emerald-400 transition-colors">
              AI
            </button>
            <button onClick={() => onSelectCategory('business')} className="hover:text-emerald-600 dark:hover:text-emerald-400 transition-colors">
              Business
            </button>
            <button onClick={() => onSelectCategory('sports')} className="hover:text-emerald-600 dark:hover:text-emerald-400 transition-colors">
              Sports
            </button>
            <button onClick={() => onSelectCategory('world')} className="hover:text-emerald-600 dark:hover:text-emerald-400 transition-colors">
              World
            </button>
          </div>

          {/* Copyright & Disclaimer */}
          <div className="text-center md:text-right text-xs text-slate-400 dark:text-slate-500">
            <p>© {new Date().getFullYear()} aB Gul News. All rights reserved.</p>
            <p className="mt-0.5 text-[11px]">Powered by NewsAPI & Hugging Face Qwen</p>
          </div>

        </div>
      </div>
    </footer>
  );
}

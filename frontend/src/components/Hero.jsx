import React from 'react';
import { Sparkles } from 'lucide-react';
import SearchBar from './SearchBar';

export default function Hero({ onSearch, currentQuery, loading }) {
  return (
    <section className="relative py-7 sm:py-9 border-b border-slate-100 dark:border-slate-800/80 bg-slate-50/50 dark:bg-slate-900/30 transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
        
        {/* Subtle AI Badge */}
        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200/80 dark:border-emerald-800/60 text-emerald-700 dark:text-emerald-300 text-xs font-semibold mb-3 select-none">
          <Sparkles className="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400" />
          <span>Real-time Verified News & AI Assistant</span>
        </div>

        {/* Title */}
        <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white max-w-2xl mx-auto leading-tight">
          Stay informed. <span className="text-emerald-600 dark:text-emerald-400">Think smarter.</span>
        </h1>

        {/* Subtitle */}
        <p className="text-sm sm:text-base text-slate-600 dark:text-slate-400 mt-2 max-w-xl mx-auto font-normal">
          Latest breaking news with AI-powered summaries and grounded answers.
        </p>

        {/* Search Bar Component */}
        <div className="mt-5 sm:mt-6">
          <SearchBar
            onSearch={onSearch}
            currentQuery={currentQuery}
            loading={loading}
            showQuickTags={true}
          />
        </div>

      </div>
    </section>
  );
}


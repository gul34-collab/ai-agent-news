import React from 'react';
import NewsCard from './NewsCard';
import SkeletonCard from './SkeletonCard';
import AdPlaceholder from './AdPlaceholder';
import ErrorState from './ErrorState';
import { Newspaper } from 'lucide-react';

export default function NewsGrid({
  articles,
  loading,
  error,
  onRetry,
  onSummarize,
  title = "Latest Stories",
  categoryName,
  searchQuery,
}) {
  if (error && (!articles || articles.length === 0)) {
    return <ErrorState message={error} onRetry={onRetry} />;
  }

  return (
    <section className="space-y-4">
      {/* Section Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
        <div className="flex items-center gap-2">
          <div className="p-1 rounded bg-emerald-100 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-400">
            <Newspaper className="w-4 h-4" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">
              {searchQuery
                ? `Search results for: "${searchQuery}"`
                : categoryName && categoryName !== 'all'
                ? `${categoryName.charAt(0).toUpperCase() + categoryName.slice(1)} News`
                : title}
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              {loading
                ? 'Fetching updates...'
                : `${articles.length} stories available`}
            </p>
          </div>
        </div>
      </div>

      {/* Loading Skeletons */}
      {loading && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-5">
          {Array.from({ length: 6 }).map((_, idx) => (
            <SkeletonCard key={idx} />
          ))}
        </div>
      )}

      {/* Empty State */}
      {!loading && articles.length === 0 && (
        <div className="py-12 px-4 text-center rounded-xl border border-dashed border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-900/30">
          <p className="text-sm font-semibold text-slate-700 dark:text-slate-300">
            {searchQuery
              ? `No news found for '${searchQuery}'. Try another search.`
              : 'No articles found.'}
          </p>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            {searchQuery
              ? 'Try checking for spelling errors or searching with broader keywords like "Pakistan", "AI", or "Technology".'
              : 'Try exploring other categories or refresh the page.'}
          </p>
        </div>
      )}

      {/* News Cards Grid */}
      {!loading && articles.length > 0 && (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-5">
            {articles.slice(0, 6).map((art, idx) => (
              <NewsCard key={`${art.url}-${idx}`} article={art} onSummarize={onSummarize} />
            ))}
          </div>

          {/* Subtle Mid-Feed Advertisement container */}
          {articles.length > 6 && (
            <AdPlaceholder className="my-6" />
          )}

          {articles.length > 6 && (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-5">
              {articles.slice(6).map((art, idx) => (
                <NewsCard key={`${art.url}-${idx + 6}`} article={art} onSummarize={onSummarize} />
              ))}
            </div>
          )}
        </>
      )}
    </section>
  );
}

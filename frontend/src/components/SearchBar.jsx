import React, { useState, useEffect } from 'react';
import { Search, Loader2, X, TrendingUp } from 'lucide-react';

const POPULAR_SEARCHES = [
  'Pakistan flood',
  'Pakistan',
  'Technology',
  'AI',
  'Cricket',
  'World',
  'Business',
];

export default function SearchBar({
  onSearch,
  currentQuery = '',
  loading = false,
  placeholder = "Search news by topic, country, or event (e.g. Pakistan flood, AI, Tech)...",
  showQuickTags = true,
  className = "",
}) {
  const [query, setQuery] = useState(currentQuery || '');
  const [inputError, setInputError] = useState('');

  // Keep internal state synced if parent modifies query (e.g. category switch or clear)
  useEffect(() => {
    setQuery(currentQuery || '');
  }, [currentQuery]);

  const handleExecuteSearch = (searchVal) => {
    const clean = (searchVal !== undefined ? searchVal : query).trim();
    if (!clean) {
      setInputError('Please enter a keyword to search.');
      return;
    }
    setInputError('');
    if (onSearch) {
      onSearch(clean);
    }
  };

  const handleSubmit = (e) => {
    e?.preventDefault();
    handleExecuteSearch();
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleExecuteSearch();
    }
  };

  const handleClear = () => {
    setQuery('');
    setInputError('');
    if (currentQuery && onSearch) {
      onSearch('');
    }
  };

  const handleTagClick = (tag) => {
    setQuery(tag);
    setInputError('');
    handleExecuteSearch(tag);
  };

  return (
    <div className={`w-full max-w-xl mx-auto ${className}`}>
      {/* Search Input Box Form */}
      <form
        onSubmit={handleSubmit}
        className={`flex items-center bg-white dark:bg-slate-900 rounded-xl border ${
          inputError
            ? 'border-rose-400 dark:border-rose-500 ring-2 ring-rose-400/20'
            : 'border-slate-200 dark:border-slate-700 hover:border-slate-300 dark:hover:border-slate-600 focus-within:ring-2 focus-within:ring-emerald-500/20 focus-within:border-emerald-500'
        } shadow-sm transition-all p-1.5`}
        role="search"
      >
        {/* Search Icon / Loading Spinner */}
        <div className="pl-3 pr-2 text-slate-400 flex items-center justify-center">
          {loading ? (
            <Loader2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400 animate-spin" />
          ) : (
            <Search className="w-4 h-4" />
          )}
        </div>

        {/* Text Input */}
        <input
          type="text"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            if (inputError) setInputError('');
          }}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          className="w-full bg-transparent border-none text-slate-900 dark:text-slate-100 placeholder-slate-400 text-sm focus:outline-none py-1.5"
          aria-label="Search news"
          autoComplete="off"
        />

        {/* Clear Button */}
        {query && (
          <button
            type="button"
            onClick={handleClear}
            className="p-1.5 text-slate-400 hover:text-slate-600 dark:hover:text-slate-300 transition-colors mr-1 cursor-pointer"
            title="Clear search"
            aria-label="Clear search"
          >
            <X className="w-4 h-4" />
          </button>
        )}

        {/* Submit Search Button */}
        <button
          type="submit"
          disabled={loading}
          className="flex-shrink-0 inline-flex items-center gap-1.5 px-4 py-2 bg-emerald-600 hover:bg-emerald-700 active:bg-emerald-800 disabled:opacity-75 disabled:cursor-not-allowed text-white text-xs sm:text-sm font-medium rounded-lg transition-colors cursor-pointer shadow-sm"
        >
          {loading && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
          <span>{loading ? 'Searching...' : 'Search'}</span>
        </button>
      </form>

      {/* Validation Message */}
      {inputError && (
        <p className="mt-1.5 text-xs text-rose-500 dark:text-rose-400 text-left pl-3 font-medium">
          {inputError}
        </p>
      )}

      {/* Quick Search Suggestions */}
      {showQuickTags && (
        <div className="mt-3 flex items-center justify-center flex-wrap gap-1.5 text-xs text-slate-500 dark:text-slate-400">
          <span className="inline-flex items-center gap-1 font-medium mr-1 text-slate-400">
            <TrendingUp className="w-3 h-3" /> Quick:
          </span>
          {POPULAR_SEARCHES.map((tag) => (
            <button
              key={tag}
              type="button"
              onClick={() => handleTagClick(tag)}
              className="px-2 py-0.5 rounded-md bg-white dark:bg-slate-800 border border-slate-200/80 dark:border-slate-700/80 hover:border-emerald-500 text-slate-600 dark:text-slate-300 hover:text-emerald-600 dark:hover:text-emerald-400 transition-colors cursor-pointer"
            >
              {tag}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

import React from 'react';

export default function AdPlaceholder({ variant = "banner", className = "" }) {
  if (variant === "sidebar") {
    return (
      <div 
        className={`w-full py-6 px-4 rounded-xl border border-dashed border-slate-200 dark:border-slate-800/80 bg-slate-50/60 dark:bg-slate-900/40 text-center flex flex-col items-center justify-center min-h-[140px] select-none ${className}`}
        role="complementary"
        aria-label="Advertisement Container"
      >
        <span className="text-[10px] font-bold tracking-widest text-slate-400 dark:text-slate-500 uppercase">
          Advertisement
        </span>
        <p className="text-[11px] text-slate-400/80 dark:text-slate-600 mt-1">
          Reserved Space
        </p>
      </div>
    );
  }

  // Horizontal Banner
  return (
    <div 
      className={`w-full my-4 py-4 px-4 rounded-xl border border-dashed border-slate-200 dark:border-slate-800/80 bg-slate-50/60 dark:bg-slate-900/40 text-center flex flex-col items-center justify-center min-h-[70px] select-none ${className}`}
      role="complementary"
      aria-label="Advertisement Container"
    >
      <span className="text-[10px] font-bold tracking-widest text-slate-400 dark:text-slate-500 uppercase">
        Advertisement
      </span>
      <p className="text-[11px] text-slate-400/80 dark:text-slate-600 mt-0.5">
        Responsive Ad Container
      </p>
    </div>
  );
}

import React from 'react';

export default function SkeletonCard() {
  return (
    <div className="flex flex-col bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-xl overflow-hidden shadow-sm animate-pulse">
      {/* Image Skeleton */}
      <div className="aspect-[16/9] w-full bg-slate-200 dark:bg-slate-800" />

      {/* Body Skeleton */}
      <div className="p-4 flex flex-col justify-between flex-1">
        <div>
          {/* Metadata Skeleton */}
          <div className="flex items-center justify-between mb-3">
            <div className="h-3 w-20 bg-slate-200 dark:bg-slate-800 rounded" />
            <div className="h-3 w-14 bg-slate-200 dark:bg-slate-800 rounded" />
          </div>

          {/* Title Skeleton */}
          <div className="space-y-2 mb-3">
            <div className="h-4 bg-slate-200 dark:bg-slate-800 rounded w-full" />
            <div className="h-4 bg-slate-200 dark:bg-slate-800 rounded w-3/4" />
          </div>

          {/* Description Skeleton */}
          <div className="space-y-1.5">
            <div className="h-3 bg-slate-200 dark:bg-slate-800 rounded w-5/6" />
            <div className="h-3 bg-slate-200 dark:bg-slate-800 rounded w-2/3" />
          </div>
        </div>

        {/* Buttons Skeleton */}
        <div className="mt-4 pt-3 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between">
          <div className="h-7 w-24 bg-slate-200 dark:bg-slate-800 rounded-lg" />
          <div className="h-4 w-16 bg-slate-200 dark:bg-slate-800 rounded" />
        </div>
      </div>
    </div>
  );
}

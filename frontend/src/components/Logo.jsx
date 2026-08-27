import React from 'react';

export default function Logo({ size = "default", onClick }) {
  const isSmall = size === "small";

  return (
    <div 
      onClick={onClick}
      className={`inline-flex items-center gap-2.5 select-none cursor-pointer group transition-opacity hover:opacity-90`}
      aria-label="aB Gul News Home"
    >
      {/* Sleek Minimal News + AI Icon */}
      <div className="relative flex items-center justify-center">
        <svg 
          className={isSmall ? "w-7 h-7" : "w-8 h-8"} 
          viewBox="0 0 36 36" 
          fill="none" 
          xmlns="http://www.w3.org/2000/svg"
        >
          {/* Background Badge */}
          <rect 
            width="36" 
            height="36" 
            rx="9" 
            className="fill-slate-900 dark:fill-slate-800 transition-colors"
          />
          
          {/* News Paper Base Shape */}
          <path 
            d="M9 11C9 9.89543 9.89543 9 11 9H23C24.1046 9 25 9.89543 25 11V23C25 24.1046 24.1046 25 23 25H11C9.89543 25 9 24.1046 9 23V11Z" 
            stroke="#10b981" 
            strokeWidth="2" 
            strokeLinecap="round" 
            strokeLinejoin="round"
          />
          
          {/* Minimalist Editorial Lines */}
          <path 
            d="M13 14H21M13 18H18" 
            stroke="white" 
            strokeWidth="2" 
            strokeLinecap="round"
          />
          
          {/* AI Intelligence Sparkle / Node */}
          <circle 
            cx="22" 
            cy="21.5" 
            r="2" 
            fill="#34d399" 
            className="animate-pulse"
          />
        </svg>
      </div>

      {/* Brand Typography */}
      <div className="flex flex-col">
        <div className="flex items-center leading-none">
          <span className="font-extrabold tracking-tight text-slate-900 dark:text-white text-lg">
            aB Gul
          </span>
          <span className="font-medium text-emerald-600 dark:text-emerald-400 text-lg ml-1">
            News
          </span>
        </div>
        {!isSmall && (
          <span className="text-[9px] font-medium uppercase tracking-wider text-slate-400 dark:text-slate-500 mt-0.5">
            AI Intelligence
          </span>
        )}
      </div>
    </div>
  );
}

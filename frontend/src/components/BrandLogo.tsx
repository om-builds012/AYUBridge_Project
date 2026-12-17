import React from 'react';

interface BrandLogoProps {
  size?: 'sm' | 'md' | 'lg';
  darkText?: boolean;
}

export const BrandLogo: React.FC<BrandLogoProps> = ({ size = 'md', darkText = true }) => {
  const dims = size === 'sm' ? 'w-8 h-8' : size === 'lg' ? 'w-12 h-12' : 'w-10 h-10';
  const titleSize = size === 'sm' ? 'text-lg' : size === 'lg' ? 'text-2xl' : 'text-xl';

  return (
    <div className="inline-flex items-center gap-2.5 select-none">
      <div className={`${dims} rounded-full bg-teal-600 flex items-center justify-center shadow-sm ring-2 ring-teal-400/30`}>
        <svg viewBox="0 0 40 40" className="w-7 h-7" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <path
            d="M20 7C16.5 11.2 15.5 16 20 20.5C24.5 16 23.5 11.2 20 7Z"
            fill="#FFFFFF"
          />
          <path
            d="M8 27C13 21.5 27 21.5 32 27"
            stroke="#FFFFFF"
            strokeWidth="2.5"
            strokeLinecap="round"
          />
          <line x1="8" y1="27" x2="32" y2="27" stroke="#FFFFFF" strokeWidth="2" strokeLinecap="round" />
          <circle cx="14" cy="31.5" r="1.4" fill="#AEE1DB" />
          <circle cx="20" cy="31.5" r="1.4" fill="#AEE1DB" />
          <circle cx="26" cy="31.5" r="1.4" fill="#AEE1DB" />
        </svg>
      </div>
      <div className="leading-tight">
        <span className={`${titleSize} font-serif font-bold tracking-tight ${darkText ? 'text-navy-900' : 'text-white'}`}>
          AYU<span className={darkText ? 'text-teal-600' : 'text-teal-400'}>Bridge</span>
        </span>
      </div>
    </div>
  );
};

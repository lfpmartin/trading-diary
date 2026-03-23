import React, { useState, useRef, useEffect } from 'react';
import { DayPicker, DateRange } from 'react-day-picker';
import { format } from 'date-fns';
import { pt, enUS } from 'date-fns/locale';
import { Calendar as CalendarIcon, X, ChevronLeft, ChevronRight } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

interface DateRangePickerProps {
  startDate?: string;
  endDate?: string;
  onChange: (start: string, end: string) => void;
  className?: string;
}

export const DateRangePicker: React.FC<DateRangePickerProps> = ({
  startDate,
  endDate,
  onChange,
  className
}) => {
  const { t, i18n } = useTranslation();
  const [isOpen, setIsOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  const locale = i18n.language === 'pt' ? pt : enUS;

  // Internal state for selection
  const range: DateRange | undefined = startDate && endDate ? {
    from: new Date(startDate + 'T00:00:00'),
    to: new Date(endDate + 'T00:00:00')
  } : startDate ? {
    from: new Date(startDate + 'T00:00:00'),
    to: undefined
  } : undefined;

  const handleSelect = (newRange: DateRange | undefined) => {
    if (!newRange) {
      onChange('', '');
      return;
    }

    const start = newRange.from ? format(newRange.from, 'yyyy-MM-dd') : '';
    const end = newRange.to ? format(newRange.to, 'yyyy-MM-dd') : start;
    
    onChange(start, end);
    
    // Close if both are selected
    if (newRange.from && newRange.to) {
      setIsOpen(false);
    }
  };

  const clearRange = (e: React.MouseEvent) => {
    e.stopPropagation();
    onChange('', '');
    setIsOpen(false);
  };

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const displayText = range?.from 
    ? (range.to 
        ? `${format(range.from, 'dd/MM/yy')} - ${format(range.to, 'dd/MM/yy')}`
        : format(range.from, 'dd/MM/yy'))
    : t('common.select_range');

  return (
    <div className={cn("relative inline-block", className)} ref={containerRef}>
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 px-4 py-2 text-sm bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-md hover:border-slate-400 dark:hover:border-slate-600 transition-all text-slate-700 dark:text-slate-200 shadow-sm min-w-[200px] justify-between"
      >
        <div className="flex items-center gap-2">
          <CalendarIcon size={14} className="text-slate-400" />
          <span className={cn(!range?.from && "text-slate-400 font-normal")}>
            {displayText}
          </span>
        </div>
        {range?.from && (
          <X 
            size={14} 
            className="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200" 
            onClick={clearRange}
          />
        )}
      </button>

      {isOpen && (
        <div className="absolute top-full mt-2 right-0 z-50 p-4 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg shadow-2xl animate-in fade-in zoom-in duration-200">
          <DayPicker
            mode="range"
            selected={range}
            onSelect={handleSelect}
            locale={locale}
            className="rdp-finance"
            classNames={{
              day_selected: "bg-slate-900 text-white dark:bg-white dark:text-slate-900 rounded-md",
              day_today: "font-bold text-blue-600 dark:text-blue-400 underline decoration-2 underline-offset-4",
              day_range_middle: "bg-slate-100 dark:bg-slate-800 rounded-none",
              day_range_start: "rounded-r-none",
              day_range_end: "rounded-l-none",
            }}
          />
        </div>
      )}
    </div>
  );
};

'use client';

import React, {useRef} from 'react';
import {Search, X} from 'lucide-react';
import {cn} from '@/lib/utils';

type Props = {
    value: string;
    onChange: (v: string) => void;

    placeholder?: string;
    ariaLabel?: string;

    onEnter?: () => void;
    onClear?: () => void;

    disabled?: boolean;
    autoFocus?: boolean;

    className?: string;
    inputClassName?: string;
    iconClassName?: string;
    showClear?: boolean;
    showIcon?: boolean;

    type?: React.HTMLInputTypeAttribute;

    multiline?: boolean;
    rows?: number;
    resizable?: boolean;
};

export default function SearchInput({
    value,
    onChange,
    placeholder,
    ariaLabel = 'Input',
    onEnter,
    onClear,
    disabled,
    autoFocus,
    className,
    inputClassName,
    iconClassName,
    showClear = true,
    showIcon = true,
    type = 'text',
    multiline = false,
    rows = 6,
    resizable = true,
}: Props) {
    const inputRef = useRef<HTMLInputElement | HTMLTextAreaElement>(null);

    const clear = () => {
        onChange('');
        onClear?.();
        requestAnimationFrame(() => inputRef.current?.focus());
    };

    const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement | HTMLTextAreaElement>) => {
        // @ts-ignore
        if ((e.nativeEvent as any).isComposing) return;

        if (e.key === 'Enter') {
            if (onEnter) {
                e.preventDefault();
                onEnter();
            }
        }

        if (e.key === 'Escape' && value) {
            clear();
        }
    };

    return (
        <div
            className={cn(
                'w-full rounded-2xl border border-[#E0E5F2] bg-[#F9FBFF] px-4 py-3',
                'transition focus-within:border-[#6C63FF] focus-within:bg-white focus-within:shadow-[0_0_0_4px_rgba(108,99,255,0.12)]',
                disabled && 'cursor-not-allowed opacity-60',
                multiline ? 'flex items-start gap-2.5' : 'flex items-center gap-2.5',
                className
            )}
        >
            {showIcon && (
                <Search
                    className={cn(
                        'shrink-0 text-[#A3AED0]',
                        multiline ? 'mt-0.5 h-4 w-4' : 'h-4 w-4',
                        iconClassName
                    )}
                />
            )}

            {multiline ? (
                <textarea
                    ref={inputRef as React.RefObject<HTMLTextAreaElement>}
                    value={value}
                    disabled={disabled}
                    autoFocus={autoFocus}
                    aria-label={ariaLabel}
                    onChange={(e) => onChange(e.currentTarget.value)}
                    onKeyDown={handleKeyDown}
                    placeholder={placeholder}
                    rows={rows}
                    className={cn(
                        'flex-1 min-w-0 bg-transparent text-sm text-[#2B3674] outline-none',
                        'placeholder:text-[#A3AED0]',
                        resizable ? 'resize-y' : 'resize-none',
                        inputClassName
                    )}
                />
            ) : (
                <input
                    ref={inputRef as React.RefObject<HTMLInputElement>}
                    type={type}
                    value={value}
                    disabled={disabled}
                    autoFocus={autoFocus}
                    aria-label={ariaLabel}
                    onChange={(e) => onChange(e.currentTarget.value)}
                    onKeyDown={handleKeyDown}
                    placeholder={placeholder}
                    className={cn(
                        'flex-1 min-w-0 bg-transparent text-sm text-[#2B3674] outline-none',
                        'placeholder:text-[#A3AED0]',
                        inputClassName
                    )}
                />
            )}

            {showClear && !disabled && value && (
                <button
                    type="button"
                    onClick={clear}
                    className={cn(
                        'shrink-0 cursor-pointer text-[#A3AED0] hover:text-[#707EAE]',
                        multiline && 'mt-0.5'
                    )}
                    aria-label="Clear field"
                    title="Clear"
                >
                    <X className="h-4 w-4" />
                </button>
            )}
        </div>
    );
}
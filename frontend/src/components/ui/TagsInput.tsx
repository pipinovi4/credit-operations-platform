'use client';

import React, { useEffect, useMemo, useState } from 'react';
import { X } from 'lucide-react';
import { cn } from '@/lib/utils';

type Props = {
    value: string;
    onChange: (value: string) => void;
    placeholder?: string;
    disabled?: boolean;
    className?: string;
};

function normalizeTag(value: string) {
    return value.trim().replace(/\s+/g, ' ');
}

function parseTags(value: string): string[] {
    return value
        .split(',')
        .map(normalizeTag)
        .filter(Boolean);
}

export default function TagsInput({
    value,
    onChange,
    placeholder = 'Enter a region and press Enter',
    disabled = false,
    className,
}: Props) {
    const [inputValue, setInputValue] = useState('');

    const tags = useMemo(() => parseTags(value), [value]);

    useEffect(() => {
        const cleaned = tags.join(', ');
        if (cleaned !== value) {
            onChange(cleaned);
        }
    }, [tags, value, onChange]);

    const commitTag = (raw: string) => {
        const normalized = normalizeTag(raw);

        if (!normalized) return;
        if (tags.some((tag) => tag.toLowerCase() === normalized.toLowerCase())) {
            setInputValue('');
            return;
        }

        onChange([...tags, normalized].join(', '));
        setInputValue('');
    };

    const removeTag = (tagToRemove: string) => {
        onChange(tags.filter((tag) => tag !== tagToRemove).join(', '));
    };

    const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
        if (e.key === 'Enter' || e.key === ',') {
            e.preventDefault();
            commitTag(inputValue);
            return;
        }

        if (e.key === 'Backspace' && !inputValue && tags.length > 0) {
            e.preventDefault();
            removeTag(tags[tags.length - 1]);
        }
    };

    const handleBlur = () => {
        if (inputValue.trim()) {
            commitTag(inputValue);
        }
    };

    return (
        <div
            className={cn(
                'flex min-h-[56px] w-full flex-wrap items-center gap-2 rounded-2xl border border-[#E0E5F2] bg-white px-4 py-3 transition focus-within:border-[#6C63FF] focus-within:shadow-[0_0_0_4px_rgba(108,99,255,0.12)]',
                disabled && 'cursor-not-allowed opacity-60',
                className
            )}
        >
            {tags.map((tag) => (
                <div
                    key={tag}
                    className="inline-flex h-8 items-center gap-2 rounded-full bg-[#F4F7FE] px-3 text-sm font-medium text-[#2B3674]"
                >
                    <span>{tag}</span>

                    <button
                        type="button"
                        onClick={() => removeTag(tag)}
                        disabled={disabled}
                        className="text-[#8F9BBA] transition hover:text-[#2B3674]"
                    >
                        <X size={14} />
                    </button>
                </div>
            ))}

            <input
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyDown={handleKeyDown}
                onBlur={handleBlur}
                disabled={disabled}
                placeholder={tags.length === 0 ? placeholder : ''}
                className="min-w-[140px] flex-1 border-none bg-transparent text-sm text-[#2B3674] outline-none placeholder:text-[#A3AED0]"
            />
        </div>
    );
}
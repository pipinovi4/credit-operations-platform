'use client';

import React, {useEffect, useRef, useState} from 'react';
import {ChevronDown} from 'lucide-react';
import {motion, AnimatePresence} from 'framer-motion';
import {cn} from "@/lib/cn"

export type DropdownOption<T extends string> = {
    value: T;
    label: React.ReactNode;
    left?: React.ReactNode;
};

type Props<T extends string> = {
    value: T;
    onChange: (v: T) => void;
    options: DropdownOption<T>[];

    disabled?: boolean;
    className?: string;
    buttonClassName?: string;
    optionClassName?: string;
    leftIcon?: React.ReactNode;

    /** reserve a fixed slot for option.left so labels align even if some options have no left */
    reserveLeftSlot?: boolean;
    /** size of reserved slot in tailwind units (defaults to w-3 h-3) */
    leftSlotClassName?: string;
    placeholder?: React.ReactNode;
};

export default function DropdownSelect<T extends string>({
                                                             value,
                                                             onChange,
                                                             options,
                                                             disabled,
                                                             className,
                                                             buttonClassName,
                                                             optionClassName,
                                                             leftIcon,
                                                             reserveLeftSlot = false,
                                                             leftSlotClassName = 'w-3 h-3',
                                                             placeholder,
                                                         }: Props<T>) {
    const [open, setOpen] = useState(false);
    const ref = useRef<HTMLDivElement>(null);
    const buttonRef = useRef<HTMLButtonElement>(null);

    const selected = options.find((o) => o.value === value);

    useEffect(() => {
        if (!open) return;
        const handler = (e: MouseEvent) => {
            if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
        };
        document.addEventListener('mousedown', handler);
        return () => document.removeEventListener('mousedown', handler);
    }, [open]);

    useEffect(() => {
        if (!open) return;

        const handler = (e: KeyboardEvent) => {
            if (e.key === 'Escape') {
                setOpen(false);
                buttonRef.current?.blur();
            }
        };

        window.addEventListener('keydown', handler);
        return () => window.removeEventListener('keydown', handler);
    }, [open]);

    const LeftSlot = ({children}: { children?: React.ReactNode }) => {
        if (!reserveLeftSlot) return <>{children ?? null}</>;
        return (
            <span className={cn('shrink-0 inline-flex items-center justify-center', leftSlotClassName)}>
        {children ?? <span className={leftSlotClassName}/>}
      </span>
        );
    };

    return (
        <div ref={ref} className={cn('relative w-full', className)}>
            <button
                type="button"
                disabled={disabled}
                onClick={() => setOpen((v) => !v)}
                ref={buttonRef}
                className={cn(
                    'w-full flex items-center justify-between gap-2 rounded-xl border px-3 py-2 text-sm transition cursor-pointer',
                    open ? 'border-[#7144ff]' : 'border-slate-300',
                    disabled ? 'bg-slate-100 opacity-60' : 'bg-slate-50 hover:bg-slate-100 active:bg-slate-200',
                    buttonClassName
                )}
            >
        <span className="flex items-center gap-2 min-w-0 flex-1">
            {leftIcon && <span className="shrink-0 inline-flex items-center">{leftIcon}</span>}
            <LeftSlot>{selected?.left}</LeftSlot>
            <span className="min-w-0 truncate">
              {selected?.label ?? placeholder ?? '—'}
            </span>
        </span>

                <ChevronDown
                    size={16}
                    className={cn('shrink-0 text-slate-600 transition-transform', open && 'rotate-180')}
                />
            </button>

            <AnimatePresence>
                {open && !disabled && (
                    <motion.ul
                        initial={{opacity: 0, y: 4, scale: 0.98}}
                        animate={{opacity: 1, y: 0, scale: 1}}
                        exit={{opacity: 0, y: 4, scale: 0.98}}
                        transition={{duration: 0.12}}
                        className="absolute z-[2000] mt-1 w-full overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xl"
                    >
                        {options.map((o) => (
                            <li
                                key={o.value}
                                onClick={() => {
                                    onChange(o.value);
                                    setOpen(false);
                                }}
                                className={cn(
                                    'cursor-pointer z-[2000] px-4 py-2 text-sm transition flex items-center gap-2',
                                    o.value === value ? 'bg-indigo-50 font-medium text-indigo-700' : 'hover:bg-slate-100',
                                    optionClassName
                                )}
                            >
                                {/* reserve spot for each option.left */}
                                <LeftSlot>{o.left}</LeftSlot>

                                <span className="min-w-0 truncate">{o.label}</span>
                            </li>
                        ))}
                    </motion.ul>
                )}
            </AnimatePresence>
        </div>
    );
}
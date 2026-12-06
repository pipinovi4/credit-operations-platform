'use client';

import React, {Ref} from 'react';
import {Check, X, Loader2} from 'lucide-react';
import {cn} from '@/lib/utils';
import {PromotionOut} from '@/app/dashboard/components/Promotion/configs/types';
import {TYPE_DOT, TYPE_LABEL} from '@/app/dashboard/components/Promotion/configs/config';

type Props = {
    items: PromotionOut[];
    isLoading: boolean;
    isFetching: boolean;
    error?: Error | null;
    onItemClick?: (p: PromotionOut) => void;
    loadMoreRef?: Ref<HTMLDivElement>;
    scrollRef?: Ref<HTMLDivElement>;
    emptyText?: string;
};

export default function PromotionsList({
    items,
    isLoading,
    isFetching,
    error,
    onItemClick,
    loadMoreRef,
    scrollRef,
    emptyText = 'No promotions yet',
}: Props) {
    return (
        <div className="flex h-full flex-col rounded-2xl border border-slate-200 bg-white">
            <div className="grid grid-cols-11 px-4 py-3 text-xs font-medium text-slate-500">
                <div className="col-span-2">Type</div>
                <div className="col-span-6">Description</div>
                <div className="col-span-1 text-center">Status</div>
                <div className="col-span-2 text-center">Created</div>
            </div>

            <div ref={scrollRef} className="custom-scrollbars min-h-0 flex-1 overflow-y-auto">
                {error && (
                    <div className="py-8 text-center text-sm text-red-600">
                        {error.message}
                    </div>
                )}

                {!error && items.map((p) => {
                    const clickable = Boolean(onItemClick);

                    return (
                        <div
                            key={p.id}
                            className="grid grid-cols-11 items-center px-4 py-3 transition hover:bg-indigo-50/50"
                        >
                            <button
                                type="button"
                                onClick={() => onItemClick?.(p)}
                                disabled={!clickable}
                                className={cn(
                                    'col-span-9 min-w-0 grid grid-cols-9 text-left',
                                    clickable ? 'cursor-pointer' : 'cursor-default'
                                )}
                                title={clickable ? 'Open' : undefined}
                            >
                                <div className="col-span-2 flex min-w-0 items-center gap-2">
                                    <span
                                        className={cn(
                                            'h-2 w-2 rounded-full',
                                            TYPE_DOT[p.promotion_type]
                                        )}
                                    />

                                    <span className="truncate font-medium text-[#2B3674]">
                                        {TYPE_LABEL[p.promotion_type]}
                                    </span>
                                </div>

                                <div className="col-span-6 min-w-0">
                                    <div className="line-clamp-1 break-words text-sm text-slate-700">
                                        {p.description?.trim() || '—'}
                                    </div>
                                </div>

                                <div className="col-span-1 flex justify-center">
                                    <span
                                        className={cn(
                                            'flex h-6 w-6 items-center justify-center rounded-full',
                                            p.is_active ? 'bg-emerald-100' : 'bg-rose-100'
                                        )}
                                    >
                                        {p.is_active ? (
                                            <Check size={14} className="text-emerald-600 stroke-[3]"/>
                                        ) : (
                                            <X size={14} className="text-rose-600 stroke-[3]"/>
                                        )}
                                    </span>
                                </div>
                            </button>

                            <div className="col-span-2 flex justify-center text-xs text-slate-500">
                                {new Date(p.created_at).toLocaleDateString('ru-RU')}
                            </div>
                        </div>
                    );
                })}

                {isLoading && (
                    <div className="flex items-center justify-center gap-2 py-8 text-slate-500">
                        <Loader2 className="animate-spin" size={16}/>
                        Loading…
                    </div>
                )}

                {!isLoading && !error && !items.length && (
                    <div className="py-10 text-center text-sm text-slate-500">
                        {emptyText}
                    </div>
                )}

                <div ref={loadMoreRef} className="h-6 w-full"/>
            </div>

            {isFetching && !!items.length && (
                <div className="flex items-center justify-center gap-2 py-2 text-xs text-slate-500">
                    <Loader2 className="animate-spin" size={14}/>
                    Loading…
                </div>
            )}
        </div>
    );
}
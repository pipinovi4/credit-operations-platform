'use client';

import React, {useEffect, useMemo, useRef, useState} from 'react';
import {useQuery, useQueryClient} from '@tanstack/react-query';
import {AnimatePresence, motion} from 'framer-motion';
import {Filter, Plus, CheckCircle2, RefreshCw} from 'lucide-react';
import DropdownSelect from '@/components/ui/Select';

import PromotionsList from './parts/PromotionsList';
import CreatePromotionModal from './parts/CreatePromotionModal';
import PromotionDetailsModal from './parts/PromotionDetailsModal';

import {
    PTypeFilter,
    StatusFilter,
    PromotionOut,
} from '@/app/dashboard/components/Promotion/configs/types';

import {
    PAGE_STEP,
    PTYPE_OPTIONS,
    STATUS_OPTIONS,
} from '@/app/dashboard/components/Promotion/configs/config';

import {http, HttpError} from '@/lib/http';

type RouteBuilder = string | ((id: string) => string);

type PromotionRoutes = {
    list: string | ((params: {
        limit: number;
        ptype: PTypeFilter;
        status: StatusFilter;
    }) => string);

    create?: string;

    delete?: RouteBuilder;
    activate?: RouteBuilder;
    deactivate?: RouteBuilder;
    topWorkers?: RouteBuilder;
};

type PromotionsProps = {
    title?: string;
    subtitle?: string;

    routes: PromotionRoutes;

    canCreate?: boolean;
    canDelete?: boolean;
    canToggleStatus?: boolean;
    showTopWorkers?: boolean;

    className?: string;
    queryKeyPrefix?: string;
};

function buildListUrl(
    route: PromotionRoutes['list'],
    params: {
        limit: number;
        ptype: PTypeFilter;
        status: StatusFilter;
    }
) {
    if (typeof route === 'function') {
        return route(params);
    }

    const searchParams = new URLSearchParams();

    searchParams.set('limit', String(params.limit));

    if (params.ptype !== 'all') {
        searchParams.set('ptype', params.ptype);
    }

    if (params.status !== 'all') {
        searchParams.set('is_active', String(params.status === 'active'));
    }

    return `${route}?${searchParams.toString()}`;
}

async function fetchPromotions(url: string) {
    return http<PromotionOut[]>(url, {
        method: 'GET',
        tag: 'promotions.list',
    });
}

export default function Promotions({
    title = 'Promotions',
    subtitle = 'Manage promotions and statuses',
    routes,
    canCreate = false,
    canDelete = false,
    canToggleStatus = false,
    showTopWorkers = true,
    className = '',
    queryKeyPrefix = 'promotions',
}: PromotionsProps) {
    const [ptype, setPtype] = useState<PTypeFilter>('all');
    const [status, setStatus] = useState<StatusFilter>('all');

    const [limit, setLimit] = useState<number>(PAGE_STEP);

    const loadMoreRef = useRef<HTMLDivElement>(null);
    const listScrollRef = useRef<HTMLDivElement>(null);

    const lastScrollTopRef = useRef<number>(0);
    const loadingMoreRef = useRef<boolean>(false);

    const [createOpen, setCreateOpen] = useState(false);
    const [details, setDetails] = useState<PromotionOut | null>(null);

    const [createdOk, setCreatedOk] = useState(false);
    const [deletedOk, setDeletedOk] = useState(false);

    const qc = useQueryClient();

    const listUrl = useMemo(() => {
        return buildListUrl(routes.list, {
            limit,
            ptype,
            status,
        });
    }, [routes.list, limit, ptype, status]);

    const queryKey = useMemo(() => {
        return [queryKeyPrefix, {limit, ptype, status}];
    }, [queryKeyPrefix, limit, ptype, status]);

    const {
        data,
        isLoading,
        isFetching,
        error,
        refetch,
    } = useQuery<PromotionOut[], HttpError>({
        queryKey,
        queryFn: () => fetchPromotions(listUrl),
        staleTime: 5000,
        placeholderData: (prev) => prev,
    });

    useEffect(() => {
        setLimit(PAGE_STEP);
    }, [ptype, status]);

    const items = data ?? [];
    const hasMore = items.length >= limit;

    useEffect(() => {
        const sentinel = loadMoreRef.current;
        const rootEl = listScrollRef.current;

        if (!sentinel || !rootEl) return;

        const io = new IntersectionObserver(
            ([entry]) => {
                if (!entry.isIntersecting) return;
                if (isFetching) return;
                if (!hasMore) return;

                lastScrollTopRef.current = rootEl.scrollTop;
                loadingMoreRef.current = true;

                setLimit((n) => n + PAGE_STEP);
            },
            {
                root: rootEl,
                threshold: 1,
                rootMargin: '0px',
            }
        );

        io.observe(sentinel);

        return () => io.disconnect();
    }, [isFetching, hasMore]);

    useEffect(() => {
        if (!loadingMoreRef.current) return;

        const el = listScrollRef.current;

        if (el) {
            el.scrollTop = lastScrollTopRef.current;
        }

        loadingMoreRef.current = false;
    }, [items.length]);

    const resetFilters = () => {
        setPtype('all');
        setStatus('all');
    };

    return (
        <section
            className={`relative overflow-hidden rounded-3xl bg-[conic-gradient(from_180deg_at_50%_50%,#ECE9FF,white,#DDE7FF,#ECE9FF)] p-[1px] ${className}`}
        >
            <div
                className="pointer-events-none absolute -left-20 -top-24 h-72 w-72 rounded-full bg-[radial-gradient(circle_at_center,rgba(113,68,255,0.18),rgba(255,255,255,0))] opacity-40 blur-2xl"
            />

            <div
                className="pointer-events-none absolute -bottom-28 -right-24 h-80 w-80 rounded-full bg-[radial-gradient(circle_at_center,rgba(27,37,89,0.14),rgba(255,255,255,0))] opacity-40 blur-2xl"
            />

            <div
                className="relative flex h-[420px] flex-col overflow-hidden rounded-[calc(theme(borderRadius.3xl)-1px)] border border-transparent bg-white/90 p-6 shadow-xl backdrop-blur hover:border-[#E5E9F6] sm:h-[440px] lg:h-[460px]"
            >
                <div className="mb-4 flex items-center justify-between gap-3">
                    <div>
                        <h2 className="text-lg font-extrabold tracking-tight text-[#2B3674]">
                            {title}
                        </h2>

                        <div className="mt-1 text-xs text-slate-500">
                            {subtitle}
                        </div>
                    </div>

                    <div className="flex items-center gap-2">
                        <button
                            onClick={() => refetch()}
                            title="Refresh"
                            className="cursor-pointer rounded-lg p-2 text-[#7144ff] transition hover:bg-[#F4F7FE]"
                        >
                            <RefreshCw
                                size={18}
                                className={isLoading || isFetching ? 'animate-spin' : ''}
                            />
                        </button>
                    </div>
                </div>

                <AnimatePresence>
                    {createdOk && (
                        <motion.p
                            key="ok-created"
                            initial={{opacity: 0, y: -6}}
                            animate={{opacity: 1, y: 0}}
                            exit={{opacity: 0, y: -6}}
                            transition={{duration: 0.18}}
                            className="mb-3 flex items-center justify-center gap-2 rounded-xl border border-emerald-300 bg-emerald-50 px-4 py-2 text-sm text-emerald-700"
                            role="status"
                        >
                            <CheckCircle2 size={16} aria-hidden="true"/>
                            Promotion created successfully!
                        </motion.p>
                    )}
                </AnimatePresence>

                <AnimatePresence>
                    {deletedOk && (
                        <motion.p
                            key="ok-deleted"
                            initial={{opacity: 0, y: -6}}
                            animate={{opacity: 1, y: 0}}
                            exit={{opacity: 0, y: -6}}
                            transition={{duration: 0.18}}
                            className="mb-3 flex items-center justify-center gap-2 rounded-xl border border-rose-300 bg-rose-50 px-4 py-2 text-sm text-rose-700"
                            role="status"
                        >
                            <CheckCircle2 size={16} aria-hidden="true"/>
                            Promotion deleted.
                        </motion.p>
                    )}
                </AnimatePresence>

                <div className="mb-4 grid grid-cols-1 gap-3 sm:grid-cols-3">
                    <div className="w-full">
                        <div className="mb-1 text-xs font-medium text-[#8F9BBA]">
                            Type
                        </div>

                        <DropdownSelect<PTypeFilter>
                            value={ptype}
                            onChange={setPtype}
                            options={PTYPE_OPTIONS}
                            buttonClassName="py-2 rounded-xl"
                        />
                    </div>

                    <div className="w-full">
                        <div className="mb-1 text-xs font-medium text-[#8F9BBA]">
                            Status
                        </div>

                        <DropdownSelect<StatusFilter>
                            value={status}
                            onChange={setStatus}
                            options={STATUS_OPTIONS}
                            buttonClassName="py-2 rounded-xl"
                        />
                    </div>

                    <div className="flex items-end">
                        <button
                            onClick={resetFilters}
                            className="inline-flex w-full cursor-pointer items-center justify-center gap-2 rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm hover:bg-slate-50"
                            title="Reset filters"
                        >
                            <Filter size={16}/>
                            Reset
                        </button>
                    </div>
                </div>

                <div className="min-h-0 flex-1 pb-4">
                    <PromotionsList
                        items={items}
                        isLoading={isLoading}
                        isFetching={isFetching}
                        error={error}
                        onItemClick={(p) => {
                            setDetails(p);
                        }}
                        loadMoreRef={loadMoreRef}
                        scrollRef={listScrollRef}
                    />
                </div>

                {canCreate && routes.create && (
                    <div className="flex items-center justify-end">
                        <button
                            onClick={() => setCreateOpen(true)}
                            className="inline-flex cursor-pointer items-center gap-2 rounded-xl bg-[#7144ff] px-3 py-2 text-sm font-semibold text-white hover:brightness-110"
                            title="Create promotion"
                        >
                            <Plus size={16}/>
                            Create promotion
                        </button>
                    </div>
                )}
            </div>

            {canCreate && routes.create && (
                <CreatePromotionModal
                    open={createOpen}
                    createUrl={routes.create}
                    queryKeyPrefix={queryKeyPrefix}
                    onClose={() => setCreateOpen(false)}
                    onCreated={() => {
                        setCreatedOk(true);
                        setTimeout(() => setCreatedOk(false), 1800);

                        qc.invalidateQueries({
                            queryKey: [queryKeyPrefix],
                            refetchType: 'active',
                        });
                    }}
                />
            )}

            <PromotionDetailsModal
                promo={details}
                open={!!details}
                routes={{
                    topWorkers: routes.topWorkers,
                    activate: routes.activate,
                    deactivate: routes.deactivate,
                    delete: routes.delete,
                }}
                canDelete={canDelete}
                canToggleStatus={canToggleStatus}
                showTopWorkers={showTopWorkers}
                queryKeyPrefix={queryKeyPrefix}
                onClose={() => setDetails(null)}
                onDeleted={() => {
                    setDeletedOk(true);
                    setTimeout(() => setDeletedOk(false), 1600);
                    setDetails(null);
                }}
            />
        </section>
    );
}
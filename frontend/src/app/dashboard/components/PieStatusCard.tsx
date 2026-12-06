'use client';

import React, {useCallback, useEffect, useMemo, useState} from 'react';
import {PieChart, Pie, Cell, ResponsiveContainer, Tooltip} from 'recharts';
import UserStorage from '@/services/UserStorage';
import {http} from '@/lib/http';

// ✅ selector
import DropdownSelect, {DropdownOption} from '@/components/ui/Select';

type Props = {
    title?: string;
    url: string[];        // one URL (url[0])
    requiresId?: boolean; // broker/worker true, admin false
};

type CreditStatus = 'new' | 'approved' | 'treatment' | 'completed' | 'rejected';
type CountsMap = Partial<Record<CreditStatus, number>>;
type ApiOut = { counts?: CountsMap } | CountsMap;

type SliceMode = 'pipeline' | 'outcome' | 'all';

const STATUS_LABEL: Record<CreditStatus, string> = {
    new: 'New',
    approved: 'Approved',
    treatment: 'Needs revision',
    completed: 'Issued',
    rejected: 'Rejected',
};

const STATUS_COLOR: Record<CreditStatus, { solid: string; from: string; to: string }> = {
    new: {solid: '#45c3ff', from: '#45c3ff', to: '#7dd9ff'},
    approved: {solid: '#22c55e', from: '#22c55e', to: '#6ee7b7'},
    treatment: {solid: '#f59e0b', from: '#f59e0b', to: '#fcd34d'},
    completed: {solid: '#7144ff', from: '#7144ff', to: '#9d6bff'},
    rejected: {solid: '#ef4444', from: '#ef4444', to: '#fb7185'},
};

const MODE_LABEL: Record<SliceMode, string> = {
    pipeline: 'Business logic (in progress)',
    outcome: 'Outcome',
    all: 'All statuses',
};

const MODE_STATUS: Record<SliceMode, CreditStatus[]> = {
    pipeline: ['new', 'approved', 'treatment'],
    outcome: ['completed', 'rejected'],
    all: ['new', 'approved', 'treatment', 'completed', 'rejected'],
};

function safeNum(v: any): number {
    const n = Number(v);
    return Number.isFinite(n) ? n : 0;
}

function extractCounts(res: ApiOut | null | undefined): CountsMap {
    if (!res) return {};
    if (typeof res === 'object' && !('counts' in res)) return res as CountsMap;
    return (res as any).counts ?? {};
}

export default function PieStatusCardAll({
                                             title = 'Application statuses',
                                             url,
                                             requiresId,
                                         }: Props) {
    const [mode, setMode] = useState<SliceMode>('pipeline');

    const [counts, setCounts] = useState<Record<CreditStatus, number>>({
        new: 0,
        approved: 0,
        treatment: 0,
        completed: 0,
        rejected: 0,
    });

    const [loading, setLoading] = useState(false);
    const [hoverKey, setHoverKey] = useState<CreditStatus | null>(null);
    const [lockedKey, setLockedKey] = useState<CreditStatus | null>(null);

    // ✅ base cache key (chart/user/role)
    const storageBaseKey = useMemo(() => {
        const baseUrl = url?.[0] ?? 'unknown';
        const user = requiresId ? UserStorage.get() : null;
        // @ts-ignore
        const id = (user?.id as string | undefined) ?? 'no-id';
        return `pie_status:v1:${baseUrl}:req=${requiresId ? 1 : 0}:id=${id}`;
    }, [url, requiresId]);

    const modeKey = `${storageBaseKey}:mode`;
    const lockKey = `${storageBaseKey}:lock:${mode}`; // ✅ separate lock for each mode

    // ✅ load cached mode
    useEffect(() => {
        try {
            const cached = typeof window !== 'undefined' ? localStorage.getItem(modeKey) : null;
            if (cached === 'pipeline' || cached === 'outcome' || cached === 'all') {
                setMode(cached);
            }
        } catch {
        }
    }, [modeKey]);

    // ✅ load cached lockedKey for current mode
    useEffect(() => {
        try {
            const cached = typeof window !== 'undefined' ? localStorage.getItem(lockKey) : null;
            if (cached === 'new' || cached === 'approved' || cached === 'treatment' || cached === 'completed' || cached === 'rejected') {
                setLockedKey(cached);
            } else {
                setLockedKey(null);
            }
        } catch {
            setLockedKey(null);
        }
        setHoverKey(null);
    }, [lockKey]);

    // ✅ cached mode setter
    const setModeCached = useCallback((next: SliceMode) => {
        setMode(next);
        try {
            if (typeof window !== 'undefined') localStorage.setItem(modeKey, next);
        } catch {
        }
    }, [modeKey]);

    // ✅ cached lock setter
    const setLockedCached = useCallback((next: CreditStatus | null) => {
        setLockedKey(next);
        try {
            if (typeof window !== 'undefined') {
                if (next) localStorage.setItem(lockKey, next);
                else localStorage.removeItem(lockKey);
            }
        } catch {
        }
    }, [lockKey]);

    // -------- selector options
    const sliceOptions: DropdownOption<SliceMode>[] = useMemo(
        () => [
            {value: 'pipeline', label: MODE_LABEL.pipeline},
            {value: 'outcome', label: MODE_LABEL.outcome},
            {value: 'all', label: MODE_LABEL.all},
        ],
        []
    );

    // -------- fetch
    useEffect(() => {
        const baseUrl = url?.[0];
        if (!baseUrl) return;

        const user = requiresId ? UserStorage.get() : null;
        // @ts-ignore
        const id = user?.id as string | undefined;

        const finalUrl =
            requiresId && id
                ? baseUrl.endsWith('/') ? baseUrl + id : `${baseUrl}/${id}`
                : baseUrl;

        setLoading(true);
        (async () => {
            try {
                const res = await http<ApiOut>(finalUrl, {tag: 'pie.counts.by_status'}).catch(() => null);
                const raw = extractCounts(res);

                setCounts({
                    new: safeNum((raw as any).new),
                    approved: safeNum((raw as any).approved),
                    treatment: safeNum((raw as any).treatment),
                    completed: safeNum((raw as any).completed),
                    rejected: safeNum((raw as any).rejected),
                });
            } catch (e) {
                console.error('[PieStatusCardAll] fetch error', e);
                setCounts({new: 0, approved: 0, treatment: 0, completed: 0, rejected: 0});
            } finally {
                setLoading(false);
            }
        })();
    }, [url, requiresId]);

    const visibleStatuses = MODE_STATUS[mode];

    // ✅ reset a cached status that is not part of the current mode
    useEffect(() => {
        if (lockedKey && !visibleStatuses.includes(lockedKey)) {
            setLockedCached(null);
        }
    }, [lockedKey, visibleStatuses, setLockedCached]);

    const total = useMemo(() => {
        return visibleStatuses.reduce((acc, s) => acc + safeNum(counts[s]), 0);
    }, [counts, visibleStatuses]);

    const pieData = useMemo(() => {
        if (total === 0) return [];
        return visibleStatuses.map((s) => ({
            key: s,
            name: STATUS_LABEL[s],
            value: counts[s],
            color: STATUS_COLOR[s].solid,
            gradFrom: STATUS_COLOR[s].from,
            gradTo: STATUS_COLOR[s].to,
        }));
    }, [counts, total, visibleStatuses]);

    const isEmpty = total === 0;
    const percent = (val: number) => (total === 0 ? '0%' : `${Math.round((val / total) * 100)}%`);

    const activeKey = lockedKey ?? hoverKey;
    const activeSlice = useMemo(() => {
        if (!activeKey) return null;
        if (!visibleStatuses.includes(activeKey)) return null;
        const value = counts[activeKey];
        return {
            key: activeKey,
            name: STATUS_LABEL[activeKey],
            value,
            color: STATUS_COLOR[activeKey].solid,
        };
    }, [activeKey, counts, visibleStatuses]);

    const onEnter = (k: CreditStatus) => {
        if (!lockedKey) setHoverKey(k);
    };
    const onLeave = () => {
        if (!lockedKey) setHoverKey(null);
    };

    const toggleLockSafe = (k: CreditStatus) => {
        setHoverKey(null);
        setLockedKey((prev) => {
            const next = prev === k ? null : k;
            try {
                if (typeof window !== 'undefined') {
                    if (next) localStorage.setItem(lockKey, next);
                    else localStorage.removeItem(lockKey);
                }
            } catch {
            }
            return next;
        });
    };

    const Skeleton = () => (
        <div className="flex flex-col items-center justify-center h-full gap-4 animate-pulse">
            <div className="rounded-full bg-gradient-to-br from-[#EEF3FF] to-[#F8FAFF]"/>
            <div className="h-3 rounded bg-[#EEF3FF]"/>
            <div className="h-3 rounded bg-[#F0F3FA]"/>
        </div>
    );

    return (
        <div
            className="flex flex h-[420px] sm:h-[440px] lg:h-[460px] flex-col rounded-[calc(theme(borderRadius.3xl)-1px)] bg-white/90 p-6 shadow-xl backdrop-blur border border-transparent hover:border-[#E5E9F6]">
            <div
                className="pointer-events-none absolute -top-10 -right-10 rounded-full bg-[radial-gradient(circle_at_center,rgba(113,68,255,0.14),rgba(255,255,255,0))]"/>

            {/* Header */}
            <div className="flex items-start justify-between gap-3 mb-4 relative z-[100]">
                <div>
                    <h2 className="text-lg font-extrabold text-[#2B3674] tracking-tight">{title}</h2>
                    <div className="mt-1 text-xs text-[#A3AED0] font-semibold">
                        Data snapshot
                    </div>
                </div>

                <div className="w-5/10 h-full relative z-[1000]">
                    <DropdownSelect<SliceMode>
                        value={mode}
                        onChange={setModeCached}
                        options={sliceOptions}
                        reserveLeftSlot={false}
                        buttonClassName="bg-white"
                    />
                </div>
            </div>

            {/* Chart */}
            <div className="flex-1 relative z-10 select-none">
                {loading ? (
                    <Skeleton/>
                ) : isEmpty ? (
                    <div className="w-full h-full flex flex-col items-center justify-center text-[#8F9BBA]">
                        <div
                            className="rounded-full bg-[#F4F7FE] flex items-center justify-center mb-3 text-[#7144ff] font-semibold">
                            –
                        </div>
                        <p className="text-sm font-medium">No data</p>
                    </div>
                ) : (
                    <div className="relative h-full">
                        {/* Center label */}
                        <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                            <div className="flex flex-col items-center text-center">
                                <div className="text-xs tracking-wide text-[#8F9BBA] uppercase font-semibold">
                                    {activeSlice ? activeSlice.name : 'Total'}
                                </div>

                                <div className="mt-1 text-3xl font-extrabold text-[#2B3674] leading-none">
                                    {activeSlice ? activeSlice.value : total}
                                </div>

                                <div className="mt-2 text-xs font-semibold text-[#A3AED0]">
                                    {activeSlice ? `${percent(activeSlice.value)} • ${activeSlice.value} of ${total}` : `100% • ${total}`}
                                </div>

                                {activeSlice && (
                                    <div
                                        className="mt-2 flex items-center gap-2 text-[11px] font-semibold text-[#2B3674]">
                                        <span className="inline-block rounded-full"
                                              style={{background: activeSlice.color}}/>
                                        <span>click to unpin</span>
                                    </div>
                                )}
                            </div>
                        </div>

                        <ResponsiveContainer width="100%" height="100%">
                            <PieChart>
                                <defs>
                                    {pieData.map((s) => (
                                        <linearGradient key={s.key} id={`grad-${s.key}`} x1="0" y1="0" x2="1" y2="1">
                                            <stop offset="0%" stopColor={s.gradFrom}/>
                                            <stop offset="100%" stopColor={s.gradTo}/>
                                        </linearGradient>
                                    ))}
                                </defs>

                                <Tooltip
                                    cursor={{fill: 'transparent'}}
                                    formatter={(value: any, name: any) => {
                                        const v = safeNum(value);
                                        return [`${v} (${percent(v)})`, name];
                                    }}
                                    contentStyle={{
                                        background: '#ffffff',
                                        border: '1px solid #E2E8F4',
                                        borderRadius: 12,
                                        color: '#2B3674',
                                        padding: '6px 10px',
                                        fontSize: 12,
                                        boxShadow: '0 6px 18px rgba(67,24,255,0.15)',
                                    }}
                                    labelStyle={{color: '#8F9BBA'}}
                                />

                                <Pie
                                    data={pieData}
                                    dataKey="value"
                                    nameKey="name"
                                    innerRadius="58%"
                                    outerRadius="84%"
                                    startAngle={90}
                                    endAngle={-270}
                                    stroke="none"
                                    paddingAngle={2}
                                    onMouseLeave={onLeave}
                                    labelLine={false}
                                >
                                    {pieData.map((s) => {
                                        const isHover = hoverKey === s.key || lockedKey === s.key;
                                        return (
                                            <Cell
                                                key={s.key}
                                                fill={`url(#grad-${s.key})`}
                                                className="cursor-pointer"
                                                onMouseEnter={() => onEnter(s.key)}
                                                onClick={() => toggleLockSafe(s.key)}
                                                style={{
                                                    filter: isHover
                                                        ? 'drop-shadow(0 8px 16px rgba(0,0,0,0.22))'
                                                        : 'drop-shadow(0 2px 6px rgba(0,0,0,0.12))',
                                                    transition: 'filter .25s ease, transform .25s ease',
                                                    transform: isHover ? 'scale(1.02)' : 'scale(1)',
                                                }}
                                            />
                                        );
                                    })}
                                </Pie>
                            </PieChart>
                        </ResponsiveContainer>
                    </div>
                )}
            </div>

            {/* ✅ Compact legend (no cards) */}
            {!loading && !isEmpty && (
                <div className="mt-5">
                    <div className="mt-3 text-[11px] text-[#A3AED0] font-medium">
                        Tip: hover over or click a status to highlight its segment.
                    </div>
                </div>
            )}
        </div>
    );
}
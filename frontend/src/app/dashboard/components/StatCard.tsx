'use client';

import React, {useEffect, useMemo, useState} from 'react';
import {ChevronDown, ChevronUp, X} from 'lucide-react';
import {http} from "@/lib/http";

/* ──────── types ──────── */
export type StatCardProps = {
    icon: React.ReactElement<React.SVGProps<SVGSVGElement>>;
    labels: string[];
    fetchUrls: string[];
    valueType?: "money" | "number" | "text";
};

/* ──────── helpers ──────── */
type Item = { label: string; value: string | number };

const parseValue = (raw: any): string | number => {
    if (Array.isArray(raw)) return raw.join(', ');
    if (raw && typeof raw === 'object') return Object.values(raw)[0] as any;
    return raw ?? '-';
};

const formatValue = (value: any, type?: "money" | "number" | "text") => {
    if (value === "-" || value === null || value === undefined) return "-";

    if (type === "money") {
        const num = Number(value);
        if (isNaN(num)) return value;
        return `${num.toLocaleString()}₽`;
    }

    if (type === "number") {
        const num = Number(value);
        if (isNaN(num)) return value;
        return num.toLocaleString();
    }

    return value;
};

const buildStorageKey = (fetchUrls: string[]) =>
    `statcard:selected:${fetchUrls.join("|")}`;

/* ──────── component ──────── */
const StatCard: React.FC<StatCardProps> = ({icon, labels, fetchUrls, valueType}) => {
    const [items, setItems] = useState<Item[]>([]);
    const [selected, setSelected] = useState(0);
    const [modalOpen, setModalOpen] = useState(false);

    const storageKey = useMemo(() => buildStorageKey(fetchUrls), [fetchUrls]);

    const first = items[selected] ?? {label: labels[0] ?? '', value: '-'};
    const multi = items.length > 1;

    const toggleModal = () => setModalOpen((p) => !p);

    useEffect(() => {
        if (typeof window === "undefined") return;

        const raw = localStorage.getItem(storageKey);
        if (!raw) return;

        const idx = Number(raw);
        if (!Number.isNaN(idx) && idx >= 0) {
            setSelected(idx);
        }
    }, [storageKey]);

    useEffect(() => {
        if (!labels.length || labels.length !== fetchUrls.length) return;

        const load = async () => {
            const promises = fetchUrls.map(async (url, idx) => {
                try {
                    const data = await http(url);
                    return {
                        label: labels[idx],
                        value: formatValue(parseValue(data?.value), valueType),
                    } as Item;
                } catch (e) {
                    console.error(`[StatCard] fetch failed for ${url}`, e);
                    return {label: labels[idx], value: "-"} as Item;
                }
            });

            const loadedItems = await Promise.all(promises);
            setItems(loadedItems);
        };

        load();
    }, [labels, fetchUrls, valueType]);

    useEffect(() => {
        if (typeof window === "undefined") return;
        localStorage.setItem(storageKey, String(selected));
    }, [selected, storageKey]);

    useEffect(() => {
        if (!items.length) return;

        if (selected >= items.length) {
            setSelected(0);
        }
    }, [items, selected]);

    return (
        <>
            <div
                className="
                    w-full
                    min-w-[280px]
                    sm:min-w-[340px]
                    lg:min-w-[380px]
                    max-w-[460px]
                    bg-white rounded-2xl shadow px-5 sm:px-6 py-5
                    flex items-center justify-between gap-4
                    transition border border-transparent hover:border-[#E5E9F9]
                "
            >
                <div className="flex items-center gap-4 min-w-0 flex-1">
                    <div className="w-12 h-12 rounded-full flex items-center justify-center bg-[#F4F7FE] shrink-0">
                        {icon}
                    </div>

                    <div className="flex flex-col min-w-0 flex-1">
                        <span className="text-sm text-[#8F9BBA] font-medium leading-5 break-words">
                            {first.label}
                        </span>
                        <span className="text-xl font-bold text-[#2B3674] leading-7 truncate">
                            {first.value}
                        </span>
                    </div>
                </div>

                {multi && (
                    <button
                        onClick={toggleModal}
                        className="text-gray-500 hover:text-gray-700 cursor-pointer shrink-0"
                        aria-label="Show details"
                    >
                        {modalOpen ? <ChevronUp size={20}/> : <ChevronDown size={20}/>}
                    </button>
                )}
            </div>

            <div
                className={`
                    fixed inset-0 z-50 flex items-center justify-center
                    bg-black/40 backdrop-blur-sm
                    transition-all duration-300 ease-out
                    ${modalOpen ? 'visible opacity-100' : 'invisible opacity-0'}
                `}
                onClick={toggleModal}
            >
                <div
                    className="
                        bg-white w-full max-w-xs sm:max-w-sm rounded-2xl shadow-lg p-6 flex flex-col gap-4
                        transition-all duration-300 ease-in-out
                    "
                    onClick={(e) => e.stopPropagation()}
                >
                    <div className="flex justify-between items-center gap-3">
                        <span className="text-lg font-semibold text-[#2B3674] break-words">
                            {labels[selected]}
                        </span>
                        <button
                            onClick={toggleModal}
                            className="text-gray-500 hover:text-gray-700 shrink-0"
                            aria-label="Close"
                        >
                            <X size={18}/>
                        </button>
                    </div>

                    <div className="grid grid-cols-1 gap-2">
                        {items.map((it, idx) => (
                            <button
                                key={it.label}
                                onClick={() => {
                                    setSelected(idx);
                                    toggleModal();
                                }}
                                className={`
                                    w-full rounded-xl px-4 py-2 flex justify-between items-start gap-3
                                    text-sm text-[#2B3674] transition-colors cursor-pointer text-left
                                    ${idx === selected
                                        ? 'bg-[#EEF3FF]'
                                        : 'bg-[#F8FAFF] hover:bg-[#EEF3FF]'}
                                `}
                            >
                                <span className="break-words">{it.label}</span>
                                <span className="font-bold shrink-0">{it.value}</span>
                            </button>
                        ))}
                    </div>
                </div>
            </div>
        </>
    );
};

export default StatCard;
// src/app/credits/components/CreditsToolbar.tsx
"use client";

import React from "react";
import clsx from "clsx";
import {AnimatePresence, motion} from "framer-motion";
import {CheckCircle, Search, Users} from "lucide-react";

import DropdownSelect, {DropdownOption} from "@/components/ui/Select";
import SearchInput from "@/components/ui/SearchInput";
import type {CreditStatus, Role} from "@/app/credits/configs/types";
import {DeletedFilter, StatusFilter, Tab} from "@/app/credits/configs/config";

type Props = {
    role: Role;

    tab: Tab;
    setTabAction: React.Dispatch<React.SetStateAction<Tab>>;

    input: string;
    setInputAction: React.Dispatch<React.SetStateAction<string>>;
    setSearchAction: React.Dispatch<React.SetStateAction<string>>;
    triggerSearchAction: () => void;
    refreshAction: () => void;

    statusFilter: CreditStatus | "all";
    setStatusFilterAction: React.Dispatch<React.SetStateAction<CreditStatus | "all">>;
    statusOptions: DropdownOption<StatusFilter>[];

    deleted: DeletedFilter;
    setDeletedAction: React.Dispatch<React.SetStateAction<DeletedFilter>>;
    deletedOptions: DropdownOption<DeletedFilter>[];
};

const tabs: Array<{
    value: Tab;
    label: string;
    icon: React.ElementType;
}> = [
    {
        value: "credits",
        label: "Applications",
        icon: CheckCircle,
    },
    {
        value: "applications",
        label: "Clients",
        icon: Users,
    },
];

export default function CreditsToolbar({
    role,

    tab,
    setTabAction,

    input,
    setInputAction,
    setSearchAction,
    triggerSearchAction,
    refreshAction,

    statusFilter,
    setStatusFilterAction,
    statusOptions,

    deleted,
    setDeletedAction,
    deletedOptions,
}: Props) {
    const isAdmin = role === "admin";

    return (
        <section className="mb-5 rounded-[28px] border border-[#DDE5F2] bg-white px-4 py-4 shadow-[0_14px_35px_rgba(15,23,42,0.04)]">
            <div className="flex flex-col gap-4">
                <div className="flex flex-col gap-3 xl:flex-row xl:items-center xl:justify-between">
                    <div className="inline-flex w-fit rounded-[20px] bg-[#F4F7FE] p-1">
                        {tabs.map((item) => {
                            const Icon = item.icon;
                            const active = tab === item.value;

                            return (
                                <button
                                    key={item.value}
                                    onClick={() => setTabAction(item.value)}
                                    className={clsx(
                                        "relative inline-flex h-10 min-w-[112px] cursor-pointer items-center justify-center gap-2 rounded-[16px] px-4 text-sm font-extrabold transition-colors",
                                        active
                                            ? "text-white"
                                            : "text-[#8F9BBA] hover:text-[#2B3674]"
                                    )}
                                    title={item.label}
                                >
                                    {active && (
                                        <motion.span
                                            layoutId="credits-toolbar-active-tab"
                                            className="absolute inset-0 rounded-[16px] bg-[#7144ff] shadow-[0_10px_22px_rgba(113,68,255,0.28)]"
                                            transition={{
                                                type: "spring",
                                                stiffness: 420,
                                                damping: 34,
                                            }}
                                        />
                                    )}

                                    <Icon size={15} className="relative z-10" />
                                    <span className="relative z-10">{item.label}</span>
                                </button>
                            );
                        })}
                    </div>

                    <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
                        <AnimatePresence mode="popLayout">
                            {tab === "credits" && (
                                <motion.div
                                    key="status-filter"
                                    initial={{opacity: 0, x: 8}}
                                    animate={{opacity: 1, x: 0}}
                                    exit={{opacity: 0, x: 8}}
                                    transition={{duration: 0.16}}
                                    className="min-w-[190px]"
                                >
                                    <DropdownSelect<typeof statusFilter>
                                        value={statusFilter}
                                        onChange={setStatusFilterAction}
                                        options={statusOptions}
                                        buttonClassName="h-10 rounded-2xl border-[#DDE5F2] bg-white px-4 text-[#2B3674] shadow-none hover:border-[#7144ff]/45"
                                    />
                                </motion.div>
                            )}
                        </AnimatePresence>

                        {isAdmin && (
                            <div className="min-w-[170px]">
                                <DropdownSelect<DeletedFilter>
                                    value={deleted}
                                    onChange={setDeletedAction}
                                    options={deletedOptions}
                                    buttonClassName="h-10 rounded-2xl border-[#DDE5F2] bg-white px-4 text-[#2B3674] shadow-none hover:border-[#7144ff]/45"
                                />
                            </div>
                        )}
                    </div>
                </div>

                <div className="flex flex-col gap-3 lg:flex-row lg:items-center">
                    <div className="min-w-0 flex-1">
                        <SearchInput
                            value={input}
                            onChange={setInputAction}
                            onEnter={triggerSearchAction}
                            onClear={() => {
                                setInputAction("");
                                setSearchAction("");
                                refreshAction();
                            }}
                            placeholder={
                                tab === "credits"
                                    ? "Search by ID, email, phone, or full name..."
                                    : "Search by email, phone, or full name..."
                            }
                        />
                    </div>

                    <motion.button
                        whileTap={{scale: 0.98}}
                        onClick={triggerSearchAction}
                        className="inline-flex h-11 shrink-0 cursor-pointer items-center justify-center gap-2 rounded-2xl bg-[#7144ff] px-7 text-sm font-extrabold text-white shadow-[0_10px_22px_rgba(113,68,255,0.24)] transition hover:bg-[#6337f0]"
                        title="Search"
                    >
                        <Search size={15} />
                        Search
                    </motion.button>
                </div>
            </div>
        </section>
    );
}
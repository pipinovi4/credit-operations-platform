/* eslint-disable react/no-unescaped-entities */
"use client";

import React, {useEffect, useMemo, useState} from "react";
import {useRouter} from "next/navigation";

import UserStorage from "@/services/UserStorage";
import type StoredUserType from "@/types/StoredUser";
import dashboardConfig, {
    type Config,
    type DashboardWidget,
    type GridSpan,
} from "@/app/dashboard/config/config";
import LoadingScreen from "@/components/ui/LoadingScreen";

const SECTION_ORDER: DashboardWidget["section"][] = [
    "stats",
    "charts",
    "tables",
    "actions",
    "credits",
];

const SECTION_GRID_COLUMNS: Record<DashboardWidget["section"], string> = {
    stats: "grid-cols-1 sm:grid-cols-2 xl:grid-cols-4",
    charts: "grid-cols-1 xl:grid-cols-4",
    tables: "grid-cols-1 xl:grid-cols-4",
    actions: "grid-cols-1 xl:grid-cols-4",
    credits: "grid-cols-1 xl:grid-cols-4",
};

const COL_SPAN_CLASSES = {
    base: {
        1: "col-span-1",
        2: "col-span-2",
        3: "col-span-3",
        4: "col-span-4",
    },
    sm: {
        1: "sm:col-span-1",
        2: "sm:col-span-2",
        3: "sm:col-span-3",
        4: "sm:col-span-4",
    },
    md: {
        1: "md:col-span-1",
        2: "md:col-span-2",
        3: "md:col-span-3",
        4: "md:col-span-4",
    },
    lg: {
        1: "lg:col-span-1",
        2: "lg:col-span-2",
        3: "lg:col-span-3",
        4: "lg:col-span-4",
    },
    xl: {
        1: "xl:col-span-1",
        2: "xl:col-span-2",
        3: "xl:col-span-3",
        4: "xl:col-span-4",
    },
} as const;

function getSpanClass(span?: GridSpan) {
    const safeSpan: GridSpan = {
        base: 1,
        ...span,
    };

    return [
        safeSpan.base ? COL_SPAN_CLASSES.base[safeSpan.base] : null,
        safeSpan.sm ? COL_SPAN_CLASSES.sm[safeSpan.sm] : null,
        safeSpan.md ? COL_SPAN_CLASSES.md[safeSpan.md] : null,
        safeSpan.lg ? COL_SPAN_CLASSES.lg[safeSpan.lg] : null,
        safeSpan.xl ? COL_SPAN_CLASSES.xl[safeSpan.xl] : null,
    ]
        .filter(Boolean)
        .join(" ");
}

function groupWidgetsBySection(widgets: DashboardWidget[]) {
    return SECTION_ORDER.map((section) => {
        const items = widgets
            .filter((widget) => widget.section === section)
            .sort((a, b) => (a.order ?? 0) - (b.order ?? 0));

        return {
            section,
            items,
        };
    }).filter((group) => group.items.length > 0);
}

const DashboardPage: React.FC = () => {
    const router = useRouter();

    const [user, setUser] = useState<StoredUserType | null>(null);
    const [role, setRole] = useState<keyof Config | null>(null);

    useEffect(() => {
        const stored = UserStorage.get();

        if (!stored) {
            router.push("/auth/login");
            return;
        }

        setUser(stored);
        setRole((stored.role?.toLowerCase() as keyof Config) ?? null);
    }, [router]);

    const cfg = useMemo(() => {
        return role ? dashboardConfig[role] : null;
    }, [role]);

    const groupedSections = useMemo(() => {
        if (!cfg) return [];
        return groupWidgetsBySection(cfg.widgets);
    }, [cfg]);

    if (!cfg) return <LoadingScreen />;

    return (
        <div className="min-h-screen font-[var(--font-dm-sans)]">
            <header className="px-6 py-4 text-primary">
                <div className="text-sm opacity-80">Pages / Dashboard</div>
                <h1 className="mt-1 text-2xl font-bold opacity-95">
                    Dashboard
                </h1>
            </header>

            <main className="flex flex-col gap-6 p-2 sm:p-4 lg:p-6">
                {groupedSections.map(({section, items}) => (
                    <section
                        key={section}
                        className={`grid gap-6 ${SECTION_GRID_COLUMNS[section]}`}
                    >
                        {items.map((widget) => (
                            <div
                                key={widget.id}
                                className={getSpanClass(widget.span)}
                            >
                                {widget.render()}
                            </div>
                        ))}
                    </section>
                ))}
            </main>
        </div>
    );
};

export default DashboardPage;
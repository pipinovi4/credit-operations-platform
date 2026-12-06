import {UserRow, EntityKey, Column as ColCfg, RoleKey} from "@/app/analyze/config/types";
import React, {useEffect, useMemo, useState} from "react";
import {AnimatePresence, motion} from "framer-motion";
import {FileText, RefreshCw, RotateCw, Trash2} from "lucide-react";
import StatusBadge from "@/app/analyze/components/StatusBadge";
import {getByPath, getRole} from "@/app/analyze/config/utils";

interface DataTableProps {
    rows: UserRow[];
    loading: boolean;
    pageSize: number;
    columns: ColCfg[];
    onRowClick: (row: UserRow) => void;
    currentEntity: EntityKey;
    onAction: (action: string, row: UserRow) => void;
    hasActions: boolean;

    title?: string;
    subtitle?: string;
    total?: number;
    onRefresh?: () => void | Promise<void>;
}

const TABLE_CARD =
    "overflow-hidden rounded-[28px] border border-[#DDE5F2] bg-white shadow-[0_14px_35px_rgba(15,23,42,0.04)]";

const HEAD_CELL =
    "px-4 py-3 text-left text-[11px] font-extrabold uppercase tracking-[0.08em] text-[#8F9BBA]";

const BODY_CELL =
    "min-w-0 px-4 py-3.5 text-sm font-semibold text-[#2B3674]";

const ROW_BASE =
    "border-b border-[#EEF2FA] transition-colors last:border-b-0 hover:bg-[#F7F9FE] cursor-pointer";

const ACTION_BUTTON_BASE =
    "inline-flex h-8 cursor-pointer items-center justify-center gap-1.5 rounded-xl px-3 text-xs font-bold transition";

const entityTitle: Partial<Record<EntityKey, string>> = {
    applications: "Application list",
    brokers: "Broker list",
    workers: "Worker list",
    credits: "Credit list",
    users: "User list",
};

const entitySubtitle: Partial<Record<EntityKey, string>> = {
    applications: "View, filter, and manage applications",
    brokers: "Manage brokers and their data",
    workers: "Manage workers and their data",
    credits: "View and manage credit records",
    users: "View and manage users",
};

const DataTable: React.FC<DataTableProps> = ({
                                                 rows,
                                                 loading,
                                                 pageSize,
                                                 columns,
                                                 onRowClick,
                                                 currentEntity,
                                                 onAction,
                                                 hasActions,

                                                 title,
                                                 subtitle,
                                                 total,
                                                 onRefresh,
                                             }) => {
    const skeletonRows = Array.from({length: pageSize});
    const [role, setRole] = useState<RoleKey>(() => getRole());

    useEffect(() => {
        const onStorage = () => setRole(getRole());
        window.addEventListener("storage", onStorage);
        return () => window.removeEventListener("storage", onStorage);
    }, []);

    const resolvedTitle = title ?? entityTitle[currentEntity] ?? "Record list";
    const resolvedSubtitle =
        subtitle ?? entitySubtitle[currentEntity] ?? "View, filter, and manage data";

    const tableStateKey = useMemo(() => {
        if (loading) return `loading-${currentEntity}`;
        if (rows.length === 0) return `empty-${currentEntity}`;
        return `rows-${currentEntity}-${columns.map((c) => String(c.key)).join("-")}`;
    }, [loading, rows.length, currentEntity, columns]);

    const renderCell = (row: UserRow, col: ColCfg) => {
        if (col.key === "__status") {
            return (
                <StatusBadge
                    deleted={(row as any).is_deleted}
                    inactive={(row as any).is_active === false}
                />
            );
        }

        const key = String(col.key);
        const val = key.includes(".") ? getByPath(row, key) : (row as any)[key];

        if (key === "created_at" && val) {
            try {
                return new Date(val).toLocaleDateString("ru-RU");
            } catch {
                return val;
            }
        }

        if (Array.isArray(val)) {
            return val.join(", ");
        }

        return val ?? "—";
    };

    const renderActions = (row: UserRow) => {
        if (role !== "admin") return null;

        const isDeleted = !!(row as any).is_deleted;

        return (
            <div className="flex justify-end">
                {isDeleted ? (
                    <button
                        className={`${ACTION_BUTTON_BASE} border border-[#BDEDDC] bg-[#F0FDF7] text-[#059669] hover:bg-[#E7FAF1]`}
                        onClick={(e) => {
                            e.stopPropagation();
                            onAction("admin:restore", row);
                        }}
                        title="Restore"
                    >
                        <RotateCw size={14}/>
                        Restore
                    </button>
                ) : (
                    <button
                        className={`${ACTION_BUTTON_BASE} border border-[#FFD5DD] bg-[#FFF7F8] text-[#E11D48] hover:bg-[#FFF1F3]`}
                        onClick={(e) => {
                            e.stopPropagation();
                            onAction("admin:delete", row);
                        }}
                        title="Delete"
                    >
                        <Trash2 size={14}/>
                        Delete
                    </button>
                )}
            </div>
        );
    };

    return (
        <motion.div
            layout
            className={TABLE_CARD}
            transition={{type: "spring", stiffness: 420, damping: 34}}
        >
            <div className="flex items-center justify-between gap-4 border-b border-[#EEF2FA] px-4 py-4">
                <div className="flex min-w-0 items-center gap-3">
                    <motion.div
                        key={`icon-${currentEntity}`}
                        initial={{opacity: 0, scale: 0.9, rotate: -4}}
                        animate={{opacity: 1, scale: 1, rotate: 0}}
                        transition={{duration: 0.18}}
                        className="flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl bg-[#F1ECFF] text-[#7144ff]"
                    >
                        <FileText size={18}/>
                    </motion.div>

                    <div className="min-w-0">
                        <AnimatePresence mode="wait">
                            <motion.h2
                                key={resolvedTitle}
                                initial={{opacity: 0, y: 5}}
                                animate={{opacity: 1, y: 0}}
                                exit={{opacity: 0, y: -5}}
                                transition={{duration: 0.16}}
                                className="truncate text-base font-extrabold text-[#1B2559]"
                            >
                                {resolvedTitle}
                            </motion.h2>
                        </AnimatePresence>

                        {resolvedSubtitle && (
                            <AnimatePresence mode="wait">
                                <motion.p
                                    key={resolvedSubtitle}
                                    initial={{opacity: 0, y: 4}}
                                    animate={{opacity: 1, y: 0}}
                                    exit={{opacity: 0, y: -4}}
                                    transition={{duration: 0.16, delay: 0.03}}
                                    className="mt-0.5 truncate text-xs font-semibold text-[#8F9BBA]"
                                >
                                    {resolvedSubtitle}
                                </motion.p>
                            </AnimatePresence>
                        )}
                    </div>
                </div>

                <div className="flex shrink-0 items-center gap-2">
                    <AnimatePresence mode="wait">
                        <motion.span
                            key={`${currentEntity}-${total ?? rows.length}-${loading}`}
                            initial={{opacity: 0, y: 4, scale: 0.98}}
                            animate={{opacity: 1, y: 0, scale: 1}}
                            exit={{opacity: 0, y: -4, scale: 0.98}}
                            transition={{duration: 0.16}}
                            className="rounded-full bg-[#F4F7FE] px-3 py-1.5 text-xs font-bold text-[#2B3674]"
                        >
                            {loading ? "Loading..." : `Found: ${total ?? rows.length}`}
                        </motion.span>
                    </AnimatePresence>

                    {onRefresh && (
                        <motion.button
                            type="button"
                            whileTap={{scale: 0.97}}
                            onClick={onRefresh}
                            disabled={loading}
                            className="inline-flex h-9 cursor-pointer items-center justify-center gap-2 rounded-2xl border border-[#DDE5F2] bg-white px-4 text-xs font-extrabold text-[#7144ff] shadow-[0_8px_18px_rgba(15,23,42,0.06)] transition hover:bg-[#F8FAFF] disabled:cursor-not-allowed disabled:opacity-60"
                        >
                            <RefreshCw
                                size={14}
                                className={loading ? "animate-spin" : ""}
                            />
                            Refresh
                        </motion.button>
                    )}
                </div>
            </div>

            <div className="overflow-x-auto">
                <table className="w-full min-w-[920px] table-fixed text-sm">
                    <thead className="border-b border-[#EEF2FA] bg-[#FBFCFF]">
                    <tr>
                        {columns.map((c) => (
                            <th key={String(c.key)} className={HEAD_CELL}>
                                {c.label}
                            </th>
                        ))}

                        {hasActions && (
                            <th className={`${HEAD_CELL} w-[160px] text-right`}>
                                Actions
                            </th>
                        )}
                    </tr>
                    </thead>

                    <AnimatePresence mode="wait" initial={false}>
                        <motion.tbody
                            key={tableStateKey}
                            initial={{opacity: 0, y: 8}}
                            animate={{opacity: 1, y: 0}}
                            exit={{opacity: 0, y: -8}}
                            transition={{duration: 0.18}}
                        >
                            {loading &&
                                skeletonRows.map((_, i) => (
                                    <tr
                                        key={`sk-${i}`}
                                        className="border-b border-[#EEF2FA] last:border-b-0"
                                    >
                                        {columns.map((_, j) => (
                                            <td key={j} className={BODY_CELL}>
                                                <div
                                                    className="relative h-4 w-full max-w-[150px] overflow-hidden rounded-full bg-[#EEF2FA]">
                                                    <span
                                                        className="absolute inset-0 -translate-x-full animate-[shimmer_1.6s_infinite] bg-gradient-to-r from-transparent via-white/70 to-transparent"/>
                                                </div>
                                            </td>
                                        ))}

                                        {hasActions && (
                                            <td className={BODY_CELL}>
                                                <div className="ml-auto h-8 w-[92px] rounded-xl bg-[#EEF2FA]"/>
                                            </td>
                                        )}
                                    </tr>
                                ))}

                            {!loading && rows.length === 0 && (
                                <tr>
                                    <td
                                        colSpan={columns.length + (hasActions ? 1 : 0)}
                                        className="px-4 py-12 text-center"
                                    >
                                        <div className="text-sm font-bold text-[#2B3674]">
                                            No data
                                        </div>
                                        <div className="mt-1 text-xs font-semibold text-[#8F9BBA]">
                                            Try changing the filters or refreshing the list.
                                        </div>
                                    </td>
                                </tr>
                            )}

                            {!loading &&
                                rows.map((r, index) => (
                                    <motion.tr
                                        key={r.id}
                                        layout
                                        initial={{opacity: 0, y: 6}}
                                        animate={{opacity: 1, y: 0}}
                                        exit={{opacity: 0, y: -6}}
                                        transition={{
                                            duration: 0.16,
                                            delay: Math.min(index * 0.015, 0.12),
                                        }}
                                        className={ROW_BASE}
                                        onClick={() => onRowClick(r)}
                                    >
                                        {columns.map((col) => (
                                            <td key={String(col.key)} className={BODY_CELL}>
                                                <div className="min-w-0 truncate">
                                                    {renderCell(r, col)}
                                                </div>
                                            </td>
                                        ))}

                                        {hasActions && (
                                            <td className={`${BODY_CELL} text-right`}>
                                                {renderActions(r)}
                                            </td>
                                        )}
                                    </motion.tr>
                                ))}
                        </motion.tbody>
                    </AnimatePresence>
                </table>
            </div>
        </motion.div>
    );
};

export default DataTable;
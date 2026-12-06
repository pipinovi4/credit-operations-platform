import clsx from "clsx";
import {CreditOut} from "@/app/credits/configs/types";
import {Bell, BellRing} from "lucide-react";

const ROW_BASE =
    "grid gap-3 items-center px-4 py-3.5 transition-colors cursor-pointer border-b border-[#EEF2FA] last:border-b-0 hover:bg-[#F7F9FE]";

const statusLabel: Record<string, string> = {
    new: "New",
    treatment: "Request revision",
    approved: "Approved",
    completed: "Issued",
    rejected: "Rejected",
};

const statusClass: Record<string, string> = {
    new: "border-[#BFD7FF] bg-[#F2F7FF] text-[#2563EB]",
    treatment: "border-[#FADFA7] bg-[#FFF8E8] text-[#D97706]",
    approved: "border-[#BDEDDC] bg-[#F0FDF7] text-[#059669]",
    completed: "border-[#D8DEEA] bg-[#F6F8FC] text-[#64748B]",
    rejected: "border-[#FFC7D0] bg-[#FFF1F3] text-[#E11D48]",
};

const reminderClass: Record<string, string> = {
    new: "border-[#BFD7FF] bg-[#F2F7FF] text-[#2563EB]",
    in_progress: "border-[#FADFA7] bg-[#FFF8E8] text-[#D97706]",
    done: "border-[#BDEDDC] bg-[#F0FDF7] text-[#059669]",
    overdue: "border-[#FFC7D0] bg-[#FFF1F3] text-[#E11D48]",
};

function getReminderText(row: CreditOut) {
    const reminder = row.my_reminder;

    if (!reminder?.remind_at) {
        return "Add";
    }

    if (reminder.status === "done") {
        return "Completed";
    }

    const diff = new Date(reminder.remind_at).getTime() - Date.now();

    // @ts-ignore
    if (diff <= 0 && reminder.status !== "done") {
        return "Overdue";
    }

    const minutes = Math.floor(diff / 1000 / 60);
    const hours = Math.floor(minutes / 60);
    const days = Math.floor(hours / 24);

    if (days > 0) return `${days} d ${hours % 24} h`;
    if (hours > 0) return `${hours} h ${minutes % 60} min`;

    return `${Math.max(minutes, 0)} min`;
}

export default function CreditRow({
                                      row,
                                      gridClass,
                                      showActions,
                                      showWorkerUsername,
                                      showDateAndPhone = false,
                                      onOpen,
                                      onDelete,
                                      onRestore,
                                      onReminderClick,
                                  }: {
    row: CreditOut;
    gridClass: string;
    showActions: boolean;
    showWorkerUsername?: boolean;
    showDateAndPhone?: boolean;
    onOpen: () => void;
    onDelete: () => void;
    onRestore: () => void;
    onReminderClick?: () => void;
}) {
    const isDeleted = !!row.is_deleted;

    return (
        <div className={clsx(ROW_BASE, gridClass)} onClick={onOpen}>
            {showDateAndPhone && (
                <div className="whitespace-nowrap text-sm font-semibold text-[#2B3674]">
                    {row.issued_at
                        ? new Date(row.issued_at).toLocaleDateString("ru-RU")
                        : "—"}
                </div>
            )}
            
            <div className="min-w-0 truncate text-sm font-semibold text-[#1B2559]">
                {row.full_name ?? "—"}
            </div>

            <div>
                <span
                    className={clsx(
                        "inline-flex items-center rounded-full border px-2.5 py-1 text-xs font-bold",
                        statusClass[row.status] ?? "border-[#DDE5F2] bg-[#F8FAFF] text-[#8F9BBA]"
                    )}
                >
                    {statusLabel[row.status] ?? row.status}
                </span>
            </div>

            {showWorkerUsername && (
                <div className="min-w-0 truncate text-sm font-bold text-[#2B3674]">
                    {row.worker_username ?? "—"}
                </div>
            )}

            {showActions && (
                <div
                    className="min-w-0"
                    onClick={(e) => {
                        e.stopPropagation();
                        onReminderClick?.();
                    }}
                >
                    <button
                        className={clsx(
                            "inline-flex max-w-full items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-bold transition hover:opacity-80",
                            row.my_reminder
                                ? reminderClass[row.my_reminder.status] ?? "border-[#DDE5F2] bg-[#F8FAFF] text-[#8F9BBA]"
                                : "border-[#DDE5F2] bg-[#F8FAFF] text-[#8F9BBA]"
                        )}
                        title={row.my_reminder?.comment ?? "Open reminder"}
                    >
                        {row.my_reminder ? <BellRing size={13}/> : <Bell size={13}/>}
                        <span className="truncate">
                {getReminderText(row)}
            </span>
                    </button>
                </div>
            )}

            {showActions && (
                <div
                    className="flex justify-end"
                    onClick={(e) => e.stopPropagation()}
                >
                    {isDeleted ? (
                        <button
                            className="cursor-pointer rounded-xl border border-[#BDEDDC] bg-[#F0FDF7] px-3 py-1.5 text-xs font-bold text-[#059669] transition hover:bg-[#E7FAF1]"
                            onClick={onRestore}
                            title="Restore credit"
                        >
                            Restore
                        </button>
                    ) : (
                        <button
                            className="cursor-pointer rounded-xl border border-[#FFC7D0] bg-[#FFF1F3] px-3 py-1.5 text-xs font-bold text-[#E11D48] transition hover:bg-[#FFE7EB]"
                            onClick={onDelete}
                            title="Delete credit"
                        >
                            Delete
                        </button>
                    )}
                </div>
            )}        </div>
    );
}
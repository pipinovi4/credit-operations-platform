import clsx from "clsx";
import {ApplicationOut} from "@/app/credits/configs/types";

const ROW_BASE =
    "grid gap-3 items-center px-4 py-3.5 transition-colors cursor-pointer border-b border-[#EEF2FA] last:border-b-0 hover:bg-[#F7F9FE]";

export default function ApplicationRow({
                                           row,
                                           gridClass,
                                           showActions,
                                           showWorkerUsername = false,
                                           showDateAndPhone = false,
                                           onOpen,
                                           onCreateCredit,
                                           onDelete,
                                           onRestore,
                                           onHardDelete
                                       }: {
    row: ApplicationOut;
    gridClass: string;
    showActions: boolean;
    showWorkerUsername?: boolean;
    showDateAndPhone?: boolean;
    onOpen?: () => void;
    onCreateCredit: () => void;
    onDelete?: () => void;
    onRestore?: () => void;
    onHardDelete?: () => void;
}) {
    const isDeleted = !!row.is_deleted;

    return (
        <div className={clsx(ROW_BASE, gridClass)} onClick={onOpen}>
            {showDateAndPhone && (
                <div className="whitespace-nowrap text-sm font-semibold text-[#2B3674]">
                    {row.created_at
                        ? new Date(row.created_at).toLocaleDateString("ru-RU")
                        : "—"}
                </div>
            )}

            <div className="min-w-0 truncate text-sm font-semibold text-[#1B2559]">
                {row?.data?.full_name ?? "—"}
            </div>

            {showDateAndPhone && (
                <div className="whitespace-nowrap text-sm font-medium text-[#2B3674]">
                    {row?.data?.phone ?? "—"}
                </div>
            )}

            <div className="min-w-0 truncate text-sm font-medium text-[#2B3674]">
                {row?.data?.email ?? "—"}
            </div>

            <div className="min-w-0 truncate text-sm font-medium text-[#8F9BBA]">
                {row?.data?.reg_address ?? "—"}
            </div>

            {showWorkerUsername && (
                <div className="min-w-0 truncate text-sm font-bold text-[#2B3674]">
                    {row.worker_username ?? "—"}
                </div>
            )}

            {showActions && (
                <div
                    className="flex items-center justify-end gap-2"
                    onClick={(e) => e.stopPropagation()}
                >
                    {!isDeleted && (
                        <button
                            onClick={onCreateCredit}
                            className="cursor-pointer rounded-xl bg-[#7144ff] px-3.5 py-1.5 text-xs font-bold text-white shadow-[0_8px_18px_rgba(113,68,255,0.22)] transition hover:bg-[#6337f0]"
                        >
                            Create credit
                        </button>
                    )}

                    {onDelete && !isDeleted && (
                        <button
                            className="cursor-pointer rounded-xl border border-[#FFC7D0] bg-[#FFF1F3] px-3 py-1.5 text-xs font-bold text-[#E11D48] transition hover:bg-[#FFE7EB]"
                            onClick={onDelete}
                            title="Soft-delete client"
                        >
                            Delete
                        </button>
                    )}

                    {onRestore && isDeleted && (
                        <button
                            className="cursor-pointer rounded-xl border border-[#BDEDDC] bg-[#F0FDF7] px-3 py-1.5 text-xs font-bold text-[#059669] transition hover:bg-[#E7FAF1]"
                            onClick={onRestore}
                            title="Restore client"
                        >
                            Restore
                        </button>
                    )}

                    {onHardDelete && isDeleted && (
                        <button
                            className="cursor-pointer rounded-xl border border-[#FFC7D0] bg-[#FFF1F3] px-3 py-1.5 text-xs font-bold text-[#E11D48] transition hover:bg-[#FFE7EB]"
                            onClick={onHardDelete}
                            title="Permanently delete client"
                        >
                            Delete permanently
                        </button>
                    )}
                </div>
            )}
        </div>
    );
}
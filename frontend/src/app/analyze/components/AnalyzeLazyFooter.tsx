import {CheckCircle2, ChevronDown, RefreshCw} from "lucide-react";
import React, {forwardRef} from "react";
import type {UserRow} from "@/app/analyze/config/types";

type LazyFooterProps = {
    loading: boolean;
    skip: number;
    done: boolean;
    rows: UserRow[];
    serverSkip: number;
    total: number;
};

const AnalyzeLazyFooter = forwardRef<HTMLDivElement, LazyFooterProps>(
    ({loading, skip, done, rows, serverSkip, total}, ref) => {
        const progress =
            total > 0 ? Math.min(100, (serverSkip / total) * 100) : 0;

        const hasRows = rows.length > 0;
        const isLoadingMore = loading && skip > 0;
        const canLoadMore = !done && hasRows;

        const status = isLoadingMore
            ? {
                  icon: RefreshCw,
                  label: "Loading more data",
                  hint: "Almost there",
                  iconClass: "animate-spin text-[#7144ff]",
                  badgeClass: "bg-[#F4F0FF] text-[#7144ff]",
              }
            : done && hasRows
                ? {
                      icon: CheckCircle2,
                      label: "All records loaded",
                      hint: "End of list",
                      iconClass: "text-[#05CD99]",
                      badgeClass: "bg-[#EFFFF8] text-[#05A77B]",
                  }
                : canLoadMore
                    ? {
                          icon: ChevronDown,
                          label: "Scroll down",
                          hint: "Automatic loading",
                          iconClass: "text-[#8F9BBA]",
                          badgeClass: "bg-[#F4F7FE] text-[#8F9BBA]",
                      }
                    : {
                          icon: CheckCircle2,
                          label: "No data",
                          hint: "Try changing the filter",
                          iconClass: "text-[#8F9BBA]",
                          badgeClass: "bg-[#F4F7FE] text-[#8F9BBA]",
                      };

        const Icon = status.icon;

        return (
            <div
                ref={ref}
                className="relative overflow-hidden rounded-[22px] border border-[#DDE5F2] bg-white px-4 py-3 shadow-[0_10px_26px_rgba(15,23,42,0.035)]"
            >
                <div className="flex items-center justify-between gap-4">
                    <div className="flex min-w-0 items-center gap-3">
                        <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-2xl bg-[#F4F7FE]">
                            <Icon className={`h-4 w-4 ${status.iconClass}`} />
                        </span>

                        <div className="min-w-0">
                            <div className="truncate text-sm font-extrabold text-[#2B3674]">
                                {status.label}
                            </div>
                            <div className="truncate text-xs font-semibold text-[#8F9BBA]">
                                {status.hint}
                            </div>
                        </div>
                    </div>

                    <div className="flex shrink-0 items-center gap-2">
                        <span className={`rounded-full px-3 py-1.5 text-xs font-extrabold ${status.badgeClass}`}>
                            {hasRows ? `${serverSkip} / ${total}` : "0"}
                        </span>
                    </div>
                </div>

                {hasRows && total > 0 && (
                    <div className="mt-3 h-1 overflow-hidden rounded-full bg-[#EEF2FA]">
                        <div
                            className="h-full rounded-full bg-[#7144ff] transition-[width] duration-300"
                            style={{width: `${progress}%`}}
                        />
                    </div>
                )}
            </div>
        );
    }
);

AnalyzeLazyFooter.displayName = "AnalyzeLazyFooter";

export default AnalyzeLazyFooter;
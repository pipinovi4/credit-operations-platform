import React from "react";

export default function StatusBadge({deleted, inactive}: { deleted?: boolean; inactive?: boolean }) {
    if (deleted)
        return (
            <span
                className="inline-flex items-center rounded-full bg-rose-100 text-rose-700 px-2 py-0.5 text-[11px] font-semibold">
        Deleted
      </span>
        );
    if (inactive)
        return (
            <span
                className="inline-flex items-center rounded-full bg-amber-100 text-amber-700 px-2 py-0.5 text-[11px] font-semibold">
        Inactive
      </span>
        );
    return (
        <span
            className="inline-flex items-center rounded-full bg-emerald-100 text-emerald-700 px-2 py-0.5 text-[11px] font-semibold">
      Active
    </span>
    );
}

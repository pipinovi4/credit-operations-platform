import React from "react";
import DropdownSelect, {DropdownOption} from "@/components/ui/Select";
import SearchInput from "@/components/ui/SearchInput";
import {STATUS_OPTIONS} from "@/app/analyze/config/config";
import type {
    RoleKey,
    StatusFilter,
} from "@/app/analyze/config/types";

type AnalyzeToolbarProps = {
    role: RoleKey;

    safeEntityIx: number;
    setEntityIx: React.Dispatch<React.SetStateAction<number>>;

    fieldIx: number;
    setFieldIx: React.Dispatch<React.SetStateAction<number>>;

    query: string;
    setQuery: React.Dispatch<React.SetStateAction<string>>;

    status: StatusFilter;
    setStatus: React.Dispatch<React.SetStateAction<StatusFilter>>;

    entityOptions: DropdownOption<string>[];
    fieldOptions: DropdownOption<string>[];

    entityCfg: {
        fields: Array<{
            label: string;
            param: string;
        }>;
    };

    safeFieldIx: number;

    loading: boolean;
    onSubmit: (e: React.FormEvent<HTMLFormElement>) => void | Promise<void>;
    onRefetch: () => void | Promise<void>;
};

const SELECT_BUTTON_CLASS =
    "h-10 rounded-2xl border-[#DDE5F2] bg-white px-4 text-[#2B3674] shadow-none hover:border-[#7144ff]/45";

const AnalyzeToolbar = ({
    role,

    safeEntityIx,
    setEntityIx,

    fieldIx,
    setFieldIx,

    query,
    setQuery,

    status,
    setStatus,

    entityOptions,
    fieldOptions,

    entityCfg,
    safeFieldIx,

    loading,
    onSubmit,
    onRefetch,
}: AnalyzeToolbarProps) => {
    return (
        <form
            onSubmit={onSubmit}
            className="mb-5 rounded-[28px] border border-[#DDE5F2] bg-white px-4 py-4 shadow-[0_14px_35px_rgba(15,23,42,0.04)]"
        >
            <div className="flex flex-col gap-4">
                <div className="flex flex-col gap-3 xl:flex-row xl:items-center xl:justify-between">
                    <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
                        <div className="w-full sm:w-[180px]">
                            <DropdownSelect<string>
                                value={String(safeEntityIx)}
                                onChange={(v) => {
                                    setEntityIx(Number(v));
                                    setFieldIx(0);
                                }}
                                options={entityOptions}
                                buttonClassName={SELECT_BUTTON_CLASS}
                            />
                        </div>

                        <div className="w-full sm:w-[210px]">
                            <DropdownSelect<string>
                                value={String(fieldIx)}
                                onChange={(v) => setFieldIx(Number(v))}
                                options={fieldOptions}
                                buttonClassName={SELECT_BUTTON_CLASS}
                            />
                        </div>

                        {role === "admin" && (
                            <div className="w-full sm:w-[190px]">
                                <DropdownSelect<StatusFilter>
                                    value={status}
                                    onChange={setStatus}
                                    options={STATUS_OPTIONS}
                                    buttonClassName={SELECT_BUTTON_CLASS}
                                />
                            </div>
                        )}
                    </div>
                </div>

                <div className="flex flex-col gap-3 lg:flex-row lg:items-center">
                    <SearchInput
                        value={query}
                        onChange={setQuery}
                        placeholder={`Enter ${entityCfg.fields[safeFieldIx].label.toLowerCase()}…`}
                        onEnter={onRefetch}
                        onClear={() => setQuery("")}
                        className="flex-1"
                    />

                    <button
                        type="submit"
                        disabled={loading}
                        className="inline-flex h-11 shrink-0 cursor-pointer items-center justify-center rounded-2xl bg-[#7144ff] px-8 text-sm font-extrabold text-white shadow-[0_10px_22px_rgba(113,68,255,0.24)] transition hover:bg-[#6337f0] disabled:cursor-not-allowed disabled:opacity-60"
                    >
                        {loading ? "…" : "Search"}
                    </button>
                </div>
            </div>
        </form>
    );
};

export default AnalyzeToolbar;
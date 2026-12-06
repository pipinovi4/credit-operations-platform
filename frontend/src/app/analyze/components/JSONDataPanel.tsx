'use client';

import React, {useMemo, useState, useEffect, useRef} from "react";
import {ChevronDown, ChevronUp, Pencil} from "lucide-react";
import FileCard from "@/app/analyze/components/FileCard";
import {isUrl, isPrimitive, getLabel} from "@/app/analyze/config/utils";
import SearchInput from "@/components/ui/SearchInput";
import {translateFieldValueRu} from "@/app/analyze/config/utils";

function ValText({k, v}: { k: string; v: any }) {
    const translated = translateFieldValueRu(k, v);
    const shown = translated === null || translated === undefined || translated === "" ? "—" : String(translated);
    return <div className="text-sm font-medium text-slate-800 break-words">{shown}</div>;
}

function CollapsibleJson({label, value}: { label: string; value: any }) {
    const [open, setOpen] = useState(false);

    return (
        <div className="sm:col-span-2 rounded-xl border border-slate-200 bg-slate-50 p-3">
            <button
                type="button"
                onClick={() => setOpen((p) => !p)}
                className="w-full flex items-center justify-between gap-3"
            >
                <div className="text-[11px] uppercase tracking-wide text-slate-500 font-semibold">
                    {label}
                </div>
                <div className="text-slate-500">
                    {open ? <ChevronUp size={16}/> : <ChevronDown size={16}/>}
                </div>
            </button>

            {open && (
                <pre className="mt-2 text-xs whitespace-pre-wrap break-words text-slate-800">
                    {JSON.stringify(value, null, 2)}
                </pre>
            )}
        </div>
    );
}

function Chips({fieldKey, arr}: { fieldKey: string; arr: any[] }) {
    const translated = translateFieldValueRu(fieldKey, arr);

    return (
        <div className="flex flex-wrap gap-2">
            {(Array.isArray(translated) ? translated : arr).map((x, i) => (
                <span
                    key={String(x) + i}
                    className="px-2 py-1 rounded-full bg-white border border-slate-200 text-xs text-slate-700"
                >
                    {String(x)}
                </span>
            ))}
        </div>
    );
}

type Props = {
    title: string;
    data: Record<string, any>;
    onEdit?: (patch: Record<string, any>) => void;
    onFileReplace?: (params: {
        key: string;
        oldUrl: string;
        file: File;
        index?: number;
    }) => void;
    editable?: boolean;
};

function JsonDataPanel({title, data, onEdit, onFileReplace, editable = false}: Props) {
    const entries = useMemo(() => Object.entries(data ?? {}), [data]);

    const [editingKey, setEditingKey] = useState<string | null>(null);
    const [editingValue, setEditingValue] = useState<string>("");

    useEffect(() => {
        setEditingKey(null);
        setEditingValue("");
    }, [data]);

    const startEdit = (k: string, v: any) => {
        setEditingKey(k);
        setEditingValue(v == null ? "" : String(v));
    };

    const cancelEdit = () => {
        setEditingKey(null);
        setEditingValue("");
    };

    const commitEdit = () => {
        if (!editingKey) return;

        const next = editingValue.trim() === "" ? null : editingValue;
        onEdit?.({data: {[editingKey]: next}});
        cancelEdit();
    };

    const toggleEdit = (k: string, v: any) => {
        if (editingKey === k) cancelEdit();
        else startEdit(k, v);
    };

    const FileReplaceButton = ({
                                   fieldKey,
                                   oldUrl,
                                   index,
                                   accept = "image/*,application/pdf",
                               }: {
        fieldKey: string;
        oldUrl: string;
        index?: number;
        accept?: string;
    }) => {
        const inputRef = useRef<HTMLInputElement | null>(null);

        if (!editable) return null;

        return (
            <>
                <button
                    type="button"
                    onClick={(e) => {
                        e.stopPropagation();
                        inputRef.current?.click();
                    }}
                    className="inline-flex items-center gap-2 px-3 py-2 rounded-lg border border-slate-200 bg-white text-sm font-medium text-slate-700 hover:bg-slate-50"
                >
                    <Pencil size={14}/>
                    Change file
                </button>

                <input
                    ref={inputRef}
                    type="file"
                    accept={accept}
                    className="hidden"
                    onChange={(e) => {
                        const file = e.target.files?.[0];
                        if (!file) return;
                        onFileReplace?.({
                            key: fieldKey,
                            oldUrl,
                            file,
                            index,
                        });
                        e.target.value = "";
                    }}
                />
            </>
        );
    };

    const EditablePrimitive = ({k, v}: { k: string; v: any }) => {
        const isEditing = editingKey === k;

        return (
            <div
                className="group relative rounded-xl border border-slate-200 bg-slate-50 px-4 py-3"
                onClick={(e) => {
                    e.stopPropagation();
                    if (!editable) return;
                    toggleEdit(k, v);
                }}
            >
                <div className="flex flex-col">
                    <div className="text-[11px] uppercase tracking-wide text-slate-500 font-semibold mb-1">
                        {getLabel(k)}
                    </div>

                    {isEditing ? (
                        <div className="mt-1" onClick={(e) => e.stopPropagation()}>
                            <SearchInput
                                value={editingValue}
                                onChange={setEditingValue}
                                placeholder="Enter a value…"
                                ariaLabel={`Edit ${getLabel(k)}`}
                                autoFocus
                                onEnter={commitEdit}
                                onClear={cancelEdit}
                                className="w-auto"
                                showClear
                            />
                        </div>
                    ) : (
                        <ValText k={k} v={v}/>
                    )}
                </div>
            </div>
        );
    };

    return (
        <div className="rounded-xl border border-slate-200 bg-white/80">
            <div className="px-4 py-3 border-b border-slate-200 flex items-center justify-between">
                <div className="flex items-center gap-2">
                    <div className="w-2 h-2 rounded-full bg-[#7144ff]"/>
                    <span className="text-sm font-semibold text-slate-800">{title}</span>
                </div>
                <div className="text-[11px] text-slate-500">{entries.length} fields</div>
            </div>

            <div className="p-4 grid grid-cols-1 sm:grid-cols-2 gap-3">
                {entries.map(([k, v]) => {
                    if (Array.isArray(v)) {
                        const urls = v.filter(isUrl);

                        if (urls.length) {
                            return (
                                <div
                                    key={k}
                                    className="sm:col-span-2 rounded-xl bg-[#F8FAFF] border border-transparent hover:border-[#E5E9F9] p-3"
                                >
                                    <div className="flex items-center justify-between gap-3 mb-2">
                                        <div
                                            className="text-[11px] uppercase tracking-wide text-slate-500 font-semibold">
                                            {getLabel(k)}
                                        </div>
                                    </div>

                                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                                        {urls.map((url: string, idx: number) => (
                                            <div key={url + idx}
                                                 className="rounded-xl border border-slate-200 bg-white p-2">
                                                <FileCard url={url} idx={idx}/>
                                                <div className="mt-2">
                                                    <FileReplaceButton
                                                        fieldKey={k}
                                                        oldUrl={url}
                                                        index={idx}
                                                    />
                                                </div>
                                            </div>
                                        ))}
                                        {v.length !== urls.length && (
                                            <div className="sm:col-span-2 mt-2 text-xs text-slate-500">
                                                Available {v.length - urls.length} items without links (hidden).
                                            </div>
                                        )}
                                    </div>
                                </div>
                            );
                        }

                        if (v.every(isPrimitive)) {
                            return (
                                <div key={k} className="rounded-xl border border-slate-200 bg-slate-50 px-4 py-3">
                                    <div
                                        className="text-[11px] uppercase tracking-wide text-slate-500 font-semibold mb-2">
                                        {getLabel(k)}
                                    </div>
                                    <Chips fieldKey={k} arr={v}/>
                                </div>
                            );
                        }

                        return <CollapsibleJson key={k} label={getLabel(k)} value={v}/>;
                    }

                    if (typeof v === "string" && isUrl(v)) {
                        return (
                            <div
                                key={k}
                                className="sm:col-span-2 rounded-xl bg-[#F8FAFF] border border-transparent hover:border-[#E5E9F9] p-3"
                            >
                                <div className="text-[11px] uppercase tracking-wide text-slate-500 font-semibold mb-2">
                                    {getLabel(k)}
                                </div>

                                <div className="rounded-xl border border-slate-200 bg-white p-2">
                                    <FileCard url={v} idx={0}/>
                                    <div className="mt-2">
                                        <FileReplaceButton
                                            fieldKey={k}
                                            oldUrl={v}
                                        />
                                    </div>
                                </div>
                            </div>
                        );
                    }
                    if (typeof v === "string" && isUrl(v)) {
                        return (
                            <div
                                key={k}
                                className="sm:col-span-2 rounded-xl bg-[#F8FAFF] border border-transparent hover:border-[#E5E9F9] p-3"
                            >
                                <div className="text-[11px] uppercase tracking-wide text-slate-500 font-semibold mb-2">
                                    {getLabel(k)}
                                </div>

                                <div className="rounded-xl border border-slate-200 bg-white p-2">
                                    <FileCard url={v} idx={0}/>
                                    <div className="mt-2">
                                        <FileReplaceButton
                                            fieldKey={k}
                                            oldUrl={v}
                                        />
                                    </div>
                                </div>
                            </div>
                        );
                    }

                    return <EditablePrimitive key={k} k={k} v={v}/>;
                })}
            </div>
        </div>
    );
}

export default JsonDataPanel;
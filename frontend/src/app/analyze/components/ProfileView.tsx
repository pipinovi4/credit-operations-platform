'use client';

import React, {useEffect, useMemo, useState} from "react";
import {
    FIELD_GROUPS,
    FIELD_GROUPS_BY_ENTITY,
    GROUP_TITLES,
    SYSTEM_KEYS_ORDER,
    EDIT_ALLOWLIST, BLOCKED, BROKER_HIDDEN_KEYS
} from "@/app/analyze/config/config";
import {EntityKey, RoleKey} from "@/app/analyze/config/types";
import {ArrowLeft, Trash2} from "lucide-react";
import EditableField from "@/app/analyze/components/EditableField";
import JSONDataPanel from "@/app/analyze/components/JSONDataPanel";
import {replaceApplicationFile} from "@/app/analyze/config/api";

type Props = {
    loading: boolean;
    error: string | null;
    data: Record<string, any> | null;
    entityKey: EntityKey;
    role: RoleKey;
    onBack: () => void;
    onRefresh: () => void;
    onEdit: (patch: Record<string, any>) => void;
    onDelete: () => void;
    onRestore: () => void;
};

const ProfileView: React.FC<Props> = ({
                                          loading,
                                          error,
                                          data,
                                          entityKey,
                                          role,
                                          onBack,
                                          onRefresh,
                                          onEdit,
                                          onDelete,
                                          onRestore,
                                      }) => {
// ✅ hooks are always called
    const [editingKey, setEditingKey] = useState<string | null>(null);
    const [editingValue, setEditingValue] = useState<string>("");

    const SYSTEM_KEYS = useMemo(() => new Set(SYSTEM_KEYS_ORDER), []);

    const hideBrokerAssign = useMemo(
        () => role === "broker" && entityKey === "applications",
        [role, entityKey]
    );

    useEffect(() => {
        setEditingKey(null);
        setEditingValue("");
    }, [entityKey, data?.id]);

// ✅ filteredJsonData is also a hook and remains safe when data is null
    const filteredJsonData = useMemo(() => {
        const d = data?.data;
        if (!d || typeof d !== "object") return d;
        if (!hideBrokerAssign) return d;

        return Object.fromEntries(
            Object.entries(d as Record<string, any>).filter(([k]) => !BROKER_HIDDEN_KEYS.has(k))
        );
    }, [data?.data, hideBrokerAssign]);

// ✅ an early return is safe after all hooks
    if (!data) return null;
    console.log("PROFILE KEYS", Object.keys(data));

// ---- regular logic follows ----
    const allow = EDIT_ALLOWLIST[entityKey] ?? new Set<string>();
    const canEdit = role === "admin";
    const canEditKey = (k: string) => canEdit && allow.has(k) && !BLOCKED.has(k);

    const entityGroups = FIELD_GROUPS_BY_ENTITY[entityKey] ?? {};

    const grouped = Object.entries(data)
        .filter(([k]) => k !== "data" && !SYSTEM_KEYS.has(k))
        .filter(([k]) => !(hideBrokerAssign && BROKER_HIDDEN_KEYS.has(k)))
        .reduce((acc, [k, v]) => {
            const group = entityGroups[k] ?? FIELD_GROUPS[k] ?? "other";
            (acc[group] ??= []).push([k, v]);
            return acc;
        }, {} as Record<string, [string, any][]>);

    const techFields = SYSTEM_KEYS_ORDER
        .filter((k) => k in data)
        .filter((k) => !(hideBrokerAssign && BROKER_HIDDEN_KEYS.has(k)))
        .map((k) => [k, (data as any)[k]]);

    // ✅ an early return is safe after hooks
    if (!data) return null;

    const startEdit = (key: string, value: any) => {
        setEditingKey(key);
        setEditingValue(value == null ? "" : String(value));
    };

    const cancelEdit = () => {
        setEditingKey(null);
        setEditingValue("");
    };

    const commitEdit = () => {
        if (!editingKey) return;
        const next = editingValue.trim() === "" ? null : editingValue;
        onEdit({[editingKey]: next});
        cancelEdit();
    };

    const toggleEdit = (k: string, v: any) => {
        if (!canEditKey(k)) return;           // ✅ guard
        if (editingKey === k) cancelEdit();
        else startEdit(k, v);
    };


    const handleReplaceFile = async ({
                                         key,
                                         oldUrl,
                                         file,
                                         index
                                     }: {
        key: string;
        oldUrl: string;
        file: File;
        index?: number;
    }) => {
        try {
            if (entityKey !== "applications") {
                console.warn("File replace is supported only for applications");
                return;
            }

            await replaceApplicationFile({
                applicationId: String(data.id),
                fieldName: key,
                oldUrl,
                file,
                index,
            });

            await onRefresh();
        } catch (error) {
            console.error("Failed to replace file:", error);
        }
    };

    return (
        <div className="flex flex-col gap-6">
            <div className="flex items-center gap-2">
                <button onClick={onBack} className="p-2 -ml-2 rounded-lg text-primary hover:bg-primary/10">
                    <ArrowLeft size={18}/>
                </button>
                <h2 className="text-xl font-bold text-slate-800">Profile</h2>
                <button
                    onClick={onRefresh}
                    className="ml-auto px-4 py-2 rounded-lg bg-primary text-white text-sm font-medium hover:opacity-90"
                >
                    Refresh
                </button>
            </div>

            {loading && (
                <div className="space-y-4 animate-pulse p-1">
                    {Array.from({length: 8}).map((_, i) => (
                        <div key={i} className="h-4 w-2/3 rounded bg-slate-200"/>
                    ))}
                </div>
            )}
            {!loading && error && <div className="text-sm text-red-500 font-medium">{error}</div>}

            <div className="flex flex-col gap-3">
                {techFields.length > 0 && (
                    <div className="rounded-xl border border-slate-200 bg-white/80">
                        <div className="px-4 py-3 border-b border-slate-200 flex items-center justify-between">
                            <div className="flex items-center gap-2">
                                <div className="w-2 h-2 rounded-full bg-[#7144ff]"/>
                                <span className="text-sm font-semibold text-slate-800">
                  {GROUP_TITLES.tech ?? "Technical data"}
                </span>
                            </div>
                            <span className="text-[11px] text-slate-400">{techFields.length} fields</span>
                        </div>

                        <div className="p-4 grid grid-cols-1 sm:grid-cols-2 gap-3">
                            {techFields.map(([k, v]) => (
                                <EditableField
                                    key={k}
                                    k={k}
                                    v={v}
                                    editable={canEditKey(k)}
                                    isEditing={editingKey === k}
                                    editingValue={editingValue}
                                    onToggle={() => toggleEdit(k, v)}
                                    onChange={setEditingValue}
                                    onCommit={commitEdit}
                                    onCancel={cancelEdit}
                                />
                            ))}
                        </div>
                    </div>
                )}

                {data?.data && typeof data.data === "object" && (
                    <JSONDataPanel
                        title="Application data"
                        data={filteredJsonData as any}
                        editable={canEdit && allow.has("data")}
                        onEdit={onEdit}
                        onFileReplace={handleReplaceFile}
                    />
                )}

                {(() => {
                    const entries = Object.entries(grouped).filter(([g]) => g !== "tech");
                    const nonEmpty = entries.filter(([, fields]) => fields.length > 0);

                    return (
                        <div className="flex flex-col gap-3">
                            {nonEmpty.map(([groupKey, fields]) => (
                                <div key={groupKey} className="rounded-xl border border-slate-200 bg-white/80">
                                    <div
                                        className="px-4 py-3 border-b border-slate-200 flex items-center justify-between">
                                        <div className="flex items-center gap-2">
                                            <div className="w-2 h-2 rounded-full bg-[#7144ff]"/>
                                            <span className="text-sm font-semibold text-slate-800">
                        {GROUP_TITLES[groupKey] ?? groupKey}
                      </span>
                                        </div>
                                        <span className="text-[11px] text-slate-400">{fields.length} fields</span>
                                    </div>

                                    <div className="p-4 grid grid-cols-1 sm:grid-cols-2 gap-3">
                                        {fields.map(([k, v]) => (
                                            <EditableField
                                                key={k}
                                                k={k}
                                                v={v}
                                                editable={canEditKey(k)}
                                                isEditing={editingKey === k}
                                                editingValue={editingValue}
                                                onToggle={() => toggleEdit(k, v)}
                                                onChange={setEditingValue}
                                                onCommit={commitEdit}
                                                onCancel={cancelEdit}
                                            />))}
                                    </div>
                                </div>
                            ))}
                        </div>
                    );
                })()}
            </div>
            {!loading && !error && role === "admin" && (
                <div className="pt-4 flex flex-wrap gap-3">
                    {data?.is_deleted ? (
                        <button
                            onClick={onRestore}
                            className="px-4 py-2 rounded-lg bg-emerald-600 text-white text-sm font-medium hover:opacity-90 inline-flex items-center gap-2"
                        >
                            Restore
                        </button>
                    ) : (
                        <button
                            onClick={onDelete}
                            className="px-4 py-2 rounded-lg bg-rose-600 text-white text-sm font-medium hover:opacity-90 inline-flex items-center gap-2"
                        >
                            <Trash2 size={16}/> Delete
                        </button>
                    )}
                </div>
            )}
        </div>
    );
};

export default ProfileView;
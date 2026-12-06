/* eslint-disable react-hooks/exhaustive-deps */
"use client";

import React from "react";

import ConfirmDialog from "./components/ConfirmDialog";
import EditDialog from "./components/EditDialog";
import DataTable from "@/app/analyze/components/DataTable";
import ProfileView from "@/app/analyze/components/ProfileView";
import AssignDialog from "@/app/analyze/components/AssignDialog";
import AnalyzeToolbar from "@/app/analyze/components/AnalyzeToolbar";

import useAnalyzeListState from "@/app/analyze/hooks/useAnalyzeListState";
import useAnalyzeDetail from "@/app/analyze/hooks/useAnalyzeDetail";
import useAnalyzeActions from "@/app/analyze/hooks/useAnalyzeActions";

import type {EntityKey, RoleKey} from "@/app/analyze/config/types";
import {RefreshCcw} from "lucide-react";

type Props = {
    role: RoleKey;
};

const AnalyzePageContent: React.FC<Props> = ({role}) => {
    const list = useAnalyzeListState({
        role,
        viewMode: "list",
    });

    const detail = useAnalyzeDetail({
        activeEntityKey: list.activeEntityKey,
    });

    // @ts-ignore
    const actions = useAnalyzeActions({
        role,
        activeEntityKey: list.activeEntityKey,
        bucket: list.bucket,

        selectedId: detail.selectedId,
        setSelectedId: detail.setSelectedId,

        detailData: detail.detailData,

        fetchDetail: detail.fetchDetail,
        refetchDetail: detail.refetchDetail,
    });

    const hasActions = role === "admin";

    return (
        <div className="min-h-screen font-[var(--font-dm-sans)]">
            <header className="px-6 py-4 text-primary">
                <div className="text-sm opacity-80">Pages / Analytic</div>
                <h1 className="mt-1 text-2xl font-bold opacity-95">
                    Analytics
                </h1>
            </header>

            <main className="flex flex-col gap-6 p-4">
                {detail.viewMode === "list" ? (
                    <>
                        <AnalyzeToolbar
                            role={role}
                            safeEntityIx={list.safeEntityIx}
                            setEntityIx={list.setEntityIx}
                            fieldIx={list.fieldIx}
                            setFieldIx={list.setFieldIx}
                            query={list.query}
                            setQuery={list.setQuery}
                            status={list.status}
                            setStatus={list.setStatus}
                            entityOptions={list.entityOptions}
                            fieldOptions={list.fieldOptions}
                            entityCfg={list.entityCfg}
                            safeFieldIx={list.safeFieldIx}
                            loading={list.bucket.loading}
                            onSubmit={list.onSubmit}
                            onRefetch={list.bucket.refetch}
                        />

                        {list.bucket.error && (
                            <p className="text-sm font-medium text-red-600">
                                Error: {list.bucket.error}
                            </p>
                        )}
                        <DataTable
                            rows={list.bucket.rows}
                            loading={list.bucket.loading && list.bucket.skip === 0}
                            pageSize={list.roleCfg.pageSize}
                            onRowClick={(r) => detail.fetchDetail(r.id)}
                            columns={list.entityCfg.columns}
                            currentEntity={list.activeEntityKey as EntityKey}
                            onAction={actions.handleTableAction}
                            hasActions={hasActions}
                            total={list.bucket.total}
                            onRefresh={list.bucket.refetch}
                        />
                        <div ref={list.sentinelRef} className="flex h-10 items-center justify-center">
                            {list.bucket.loading && list.bucket.skip > 0 && (
                                <RefreshCcw className="h-4 w-4 animate-spin text-[#8F9BBA]"/>
                            )}
                        </div>
                    </>
                ) : (
                    <ProfileView
                        loading={detail.detailLoading}
                        error={detail.detailError}
                        data={detail.detailData}
                        entityKey={list.activeEntityKey}
                        onBack={() => detail.setViewMode("list")}
                        onRefresh={detail.refetchDetail}
                        onEdit={actions.handleSaveEdit}
                        onDelete={() => actions.openConfirm("delete")}
                        onRestore={() => actions.openConfirm("restore")}
                        role={role}
                    />
                )}
            </main>

            <AssignDialog
                setAssignOpen={actions.setAssignOpen}
                assignOpen={actions.assignOpen}
                refetchDetail={detail.refetchDetail}
                selectedId={detail.selectedId}
                viewMode={detail.viewMode}
            />

            <EditDialog
                open={actions.editOpen}
                data={detail.detailData}
                onClose={() => actions.setEditOpen(false)}
                onSave={actions.handleSaveEdit}
                title="Edit record"
            />

            <ConfirmDialog
                open={actions.confirmOpen}
                onClose={() => actions.setConfirmOpen(false)}
                onConfirm={actions.handleConfirm}
                title={
                    actions.confirmMode === "delete"
                        ? "Delete record?"
                        : "Restore record?"
                }
                subtitle={
                    actions.confirmMode === "delete"
                        ? "This is a soft delete: the record will be deactivated and removed from lists."
                        : "The record will become active and appear in lists again."
                }
                confirmText={
                    actions.confirmMode === "delete" ? "Delete" : "Restore"
                }
                cancelText="Cancel"
            />
        </div>
    );
};

export default AnalyzePageContent;
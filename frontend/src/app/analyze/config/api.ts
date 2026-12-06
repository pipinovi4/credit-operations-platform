import {http} from "@/lib/http";
import {EntityKey} from "@/app/analyze/config/types";
import {ENTITY_TO_API} from "@/app/analyze/config/config";
import UserStorage from "@/services/UserStorage";

export function searchUsersApi(
    baseEndpoint: string,
    fieldParam: string,
    value: string,
    extraParams?: Record<string, string | boolean | null | undefined>,
) {
    let base = baseEndpoint;

    const params = new URLSearchParams();
    params.set(fieldParam, value.trim());

    if (extraParams) {
        Object.entries(extraParams).forEach(([k, v]) => {
            if (v === null || v === undefined || v === "") return;
            params.set(k, String(v));
        });
    }

    const url = `${base}?${params.toString()}`;

    // return raw JSON; normalization happens in the hook
    return http<any>(url, {method: "GET", tag: "user-search"});
}

/* broker self-attach/detach (to application) */
export function brokerSignApplication(applicationId: string, brokerId: string) {
    const params = new URLSearchParams({broker_id: brokerId});
    return http<{ status: string; broker_id: string }>(
        `/api/dashboard/admin/application/${applicationId}/assign-broker?${params.toString()}`,
        {method: "PATCH"}
    );
}

export function brokerUnsignApplication(applicationId: string) {
    return http<{ status: string }>(
        `/api/dashboard/admin/application/${applicationId}/assign-broker`,
        {method: "PATCH"}
    );
}

/* reassign by EMAIL (application) */
export function adminAssignWorker(applicationId: string, identifier: string | null) {
    const params = new URLSearchParams();
    if (identifier) params.set("identifier", identifier);

    const qs = params.toString();
    return http<{ status: string }>(
        `/api/dashboard/admin/application/${applicationId}/assign-worker${qs ? `?${qs}` : ""}`,
        {method: "PATCH"}
    );
}

export function adminAssignBroker(applicationId: string, identifier: string | null) {
    const params = new URLSearchParams();
    if (identifier) params.set("identifier", identifier);

    const qs = params.toString();
    return http<{ status: string }>(
        `/api/dashboard/admin/application/${applicationId}/assign-broker${qs ? `?${qs}` : ""}`,
        {method: "PATCH"}
    );
}

/* edit entities */
export function adminEditApplication(applicationId: string, fields: Record<string, any>) {
    return http<{ status: string }>(`/api/dashboard/admin/application/${applicationId}`, {
        method: "PATCH",
        json: fields,
    });
}

export function adminEditBroker(brokerId: string, fields: Record<string, any>) {
    return http<{ status: string }>(`/api/dashboard/admin/broker/${brokerId}`, {
        method: "PATCH",
        json: fields,
    });
}

export function adminEditWorker(workerId: string, fields: Record<string, any>) {
    return http<{ status: string }>(`/api/dashboard/admin/worker/${workerId}`, {
        method: "PATCH",
        json: fields,
    });
}

/* soft delete / restore user */
export function adminRestore(entity: EntityKey, entity_id: string) {
    const url =
        entity === "applications"
            ? `/api/dashboard/admin/application/${entity_id}/restore`
            : `/api/dashboard/admin/user/${entity_id}/restore`;

    return http<{ status: string }>(url, {method: "PATCH"});
}

export function adminSoftDelete(entity: EntityKey, entity_id: string) {
    const url =
        entity === "applications"
            ? `/api/dashboard/admin/application/${entity_id}/deactivate`
            : `/api/dashboard/admin/user/${entity_id}/deactivate`;

    return http<{ status: string }>(url, {method: "PATCH"});
}

export function getApplicationDetail(id: string, entity: EntityKey) {
    const user = UserStorage.get();
    if (!user) throw new Error("User not found in storage");

    const apiEntity = ENTITY_TO_API[entity];
    return http<any>(`/api/dashboard/${user.role.toLowerCase()}/${apiEntity}/${id}`);
}

export function replaceApplicationFile(params: {
    applicationId: string;
    fieldName: string;
    oldUrl: string;
    file: File;
    index?: number;
}) {
    const formData = new FormData();
    formData.append("application_id", params.applicationId);
    formData.append("field_name", params.fieldName);
    formData.append("old_url", params.oldUrl);

    if (params.index !== undefined) {
        formData.append("index", String(params.index));
    }

    formData.append("file", params.file);

    return http<{
        status: string;
        old_url: string;
        new_url: string;
        field_name: string;
        index?: number;
    }>("/api/entities/files/replace/new-file", {
        method: "PATCH",
        body: formData,
    });
}
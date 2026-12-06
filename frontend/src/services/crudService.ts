import {http} from "@/lib/http";

const getRole = (): string => {
    const user = localStorage.getItem("user");
    if (!user) throw new Error("User not found in localStorage");
    const parsed = JSON.parse(user);
    if (!parsed.role) throw new Error("User role missing");
    return parsed.role.toLowerCase();
};

// 🧠 UUID normalizer
const normalizePath = (rawPath: string): string =>
    rawPath.replace(
        /[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/gi,
        "{id}"
    );

export const roleBasedCrudService = {
    async get(id?: string) {
        const role = getRole();
        const path = `/api/entities/${role}${id ? `/${id}` : ""}`;

        return http(path, {
            method: "GET",
            tag: "entities.get",
        });
    },

    async create(data: any) {
        const role = getRole();

        return http(`/api/entities/create/${role}`, {
            method: "POST",
            json: data,
            tag: "entities.create",
        });
    },

    async update(id: string, data: any) {
        const role = getRole();

        return http(`/api/entities/update/${role}/${id}`, {
            method: "PUT", // or PUT if required by the backend
            json: data,
            tag: "entities.update",
        });
    },

    async delete(id: string) {
        const role = getRole();

        return http(`/api/entities/delete/${role}/${id}`, {
            method: "DELETE",
            tag: "entities.delete",
        });
    },
};

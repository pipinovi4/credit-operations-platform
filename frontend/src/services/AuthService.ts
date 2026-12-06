import UserStorage from "@/services/UserStorage";
import {http} from "@/lib/http";

/* ─────────── roles & helpers ─────────── */

type Role = "admin" | "worker" | "broker" | "client" | "team_lead";

const makePath = (action: "login" | "register", role: Role) =>
    `/api/auth/${action}/${role}/web`;

const makeInvite = (role: "worker" | "broker" | "admin" | "team_lead", token: string) =>
    `/api/auth/register/invite/${role}/${token}`;

/* ─────────── DTOs (if typed DTOs are needed, the existing InputOf/OutputOf can be retained,
   but they must match the routes. Simple types are used here. ) ─────────── */

type LoginInput = { email: string; password: string }; // replace with concrete types
type LoginOutput = any; // replace with concrete types
type RegisterInput<R extends Role> = any;
type RegisterOutput<R extends Role> = any;
type RefreshOutput = any;

/* ─────────── AuthService ─────────── */

export const authService = {
    /** `/api/auth/login/<role>/web` */
    async login(data: LoginInput): Promise<LoginOutput> {
        const res = await http<LoginOutput>("/api/auth/login/web", {
            method: "POST",
            json: data,
            noAuthRetry: true, // login must not trigger refresh
            tag: "auth.login",
        });
        UserStorage.set(res);
        return res;
    },

    /** `/api/auth/register/<role>/web` */
    async register<R extends Role>(role: R, data: RegisterInput<R>): Promise<RegisterOutput<R>> {
        const res = await http<RegisterOutput<R>>(makePath("register", role), {
            method: "POST",
            json: data,
            noAuthRetry: true,
            tag: `auth.register.${role}`,
        });
        UserStorage.set(res);
        return res;
    },

    /** `/api/session/refresh` */
    async refresh(): Promise<RefreshOutput> {
        return http<RefreshOutput>("/api/session/refresh", {
            method: "POST",
            noAuthRetry: true, // prevent a retry loop
            tag: "auth.refresh",
        });
    },

    /** `/api/session/logout` */
    async logout(): Promise<void> {
        await http("/api/session/logout", {
            method: "POST",
            noAuthRetry: true,
            tag: "auth.logout",
        });

        localStorage.removeItem("user");
        localStorage.removeItem("analyzeCache");
        localStorage.removeItem("analyzeState");

        // clear all StatCard caches
        Object.keys(localStorage)
            .filter(k => k.startsWith("statcard:"))
            .forEach(k => localStorage.removeItem(k));
    },

    /** `/api/auth/register/invite/<role>/<token>` */
    async registerWithToken<R extends "worker" | "broker" | "admin" | "team_lead">(
        role: R,
        token: string,
        data: RegisterInput<R>
    ): Promise<RegisterOutput<R>> {
        const res = await http<RegisterOutput<R>>(makeInvite(role, token), {
            method: "POST",
            json: data,
            noAuthRetry: true,
            tag: `auth.invite-register.${role}`,
        });

        UserStorage.set(res);
        return res;
    },
};

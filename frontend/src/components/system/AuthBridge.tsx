"use client";

import {useEffect} from "react";
import {useRouter} from "next/navigation";
import {http, setOnAuthExpired, resetAuthExpiredFlag} from "@/lib/http";
import {authService} from "@/services/AuthService";

export default function AuthBridge() {
    const router = useRouter();

    useEffect(() => {
        let redirecting = false;

        setOnAuthExpired(async () => {
            if (redirecting) return;

            const refreshed = await (async () => {
                try {
                    await http("/api/session/refresh", {method: "POST", noAuthRetry: true});
                    return true;
                } catch {
                    return false;
                }
            })();

            if (refreshed) {
                resetAuthExpiredFlag();
                return;
            }

            redirecting = true;
            try {
                await authService.logout();
            } catch {
            }

            localStorage.removeItem("user");
            router.replace("/auth/login");
        });
    }, [router]);

    return null;
}
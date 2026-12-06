'use client';

import React, {useEffect, useState} from 'react';
import {useRouter} from 'next/navigation';
import {getRole} from "@/app/analyze/config/utils";

import AnalyzePageContent from "./AnalyzePageContent";

const AnalyzePage: React.FC = () => {
    const router = useRouter();
    const [role, setRole] = useState(() => getRole());

    useEffect(() => {
        const onStorage = () => setRole(getRole());
        window.addEventListener("storage", onStorage);
        return () => window.removeEventListener("storage", onStorage);
    }, []);

    useEffect(() => {
        if (role === "worker" || role === "team_lead") {
            router.replace("/dashboard");
        }
    }, [role, router]);

    if (role === "worker") {
        return null;
    }

    return <AnalyzePageContent role={role} />;
};

export default AnalyzePage;
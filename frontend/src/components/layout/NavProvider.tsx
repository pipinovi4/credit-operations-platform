// src/components/layout/NavProvider.tsx
'use client';

import { usePathname } from 'next/navigation';
import Topbar from '@/components/layout/Topbar';
import Sidebar from '@/components/layout/Sidebar';
import React from 'react';

const SHOW_PREFIXES = ['/dashboard', '/analyze', '/account', '/credits'];

export default function NavProvider({ children }: { children: React.ReactNode }) {
    const pathname = usePathname();
    const showNav = SHOW_PREFIXES.some((p) => pathname.startsWith(p));

    if (!showNav) return <>{children}</>;

    return (
        <>
            <Sidebar />
            <Topbar />

            <main className="min-h-screen bg-[#F8FAFF] pl-0 lg:pl-[240px]">
                {children}
            </main>
        </>
    );
}
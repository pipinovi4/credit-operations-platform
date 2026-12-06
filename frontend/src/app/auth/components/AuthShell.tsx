'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { ArrowLeft } from 'lucide-react';
import { RegisterShellProps } from '@/app/auth/register/type';

export default function AuthShell({
    sidebarTitle,
    sidebarDescription,
    sidebarBadgeTitle,
    sidebarBadgeText,
    children,
}: RegisterShellProps) {
    const router = useRouter();

    return (
        <div className="h-[100dvh] overflow-hidden bg-[#F4F7FE] p-4 sm:p-5 lg:p-6">
            <div className="mx-auto grid h-full w-full max-w-7xl overflow-hidden rounded-[28px] border border-[#E9EDF7] bg-white shadow-[0_20px_60px_rgba(15,23,42,0.08)] lg:grid-cols-[1.05fr_0.95fr]">
                <aside className="hidden h-full overflow-hidden bg-gradient-to-br from-[#6C63FF] via-[#7C5CFC] to-[#8F6BFF] p-8 text-white lg:flex lg:flex-col lg:justify-between xl:p-10">
                    <div>
                        <div className="inline-flex items-center rounded-full border border-white/20 bg-white/10 px-4 py-1.5 text-[11px] font-semibold uppercase tracking-[0.24em] text-white/90">
                            Credit Ops
                        </div>

                        <h2 className="mt-6 max-w-md text-3xl font-bold leading-tight xl:mt-8 xl:text-4xl">
                            {sidebarTitle}
                        </h2>

                        <p className="mt-4 max-w-md text-sm leading-6 text-white/80">
                            {sidebarDescription}
                        </p>
                    </div>

                    <div className="rounded-3xl border border-white/15 bg-white/10 p-5 backdrop-blur-sm xl:p-6">
                        <div className="text-sm font-medium text-white/90">
                            {sidebarBadgeTitle}
                        </div>

                        <div className="mt-2 text-sm leading-6 text-white/75">
                            {sidebarBadgeText}
                        </div>
                    </div>
                </aside>

                <main className="flex h-full min-h-0 flex-col p-4 sm:p-6 lg:p-8 xl:p-10">
                    <button
                        type="button"
                        onClick={() => router.push('/dashboard')}
                        className="mb-4 flex w-fit items-center gap-2 rounded-2xl border border-[#E6ECF7] bg-white px-4 py-2.5 text-sm font-semibold text-[#2B3674] shadow-[0_8px_25px_rgba(15,23,42,0.04)] transition hover:border-[#DCD6FF] hover:bg-[#F7F4FF] active:scale-95"
                    >
                        <ArrowLeft size={17} className="text-[#6C63FF]" />
                        Back
                    </button>

                    <div className="flex min-h-0 flex-1 flex-col items-center">
                        <div className="flex h-full min-h-0 w-full max-w-md flex-col">
                            {children}
                        </div>
                    </div>
                </main>
            </div>
        </div>
    );
}
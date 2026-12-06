import './globals.css';
import React from 'react';
import type { Metadata } from 'next';
import { ReactQueryProvider } from '@/components/system/ReactQueryProvider';
import NavProvider from '@/components/layout/NavProvider';   // ⬅️ added
import { DM_Sans, Poppins } from 'next/font/google';
import AuthGuard from "@/components/guards/AuthGuard";
import {ProfileProvider} from "@/components/profile/useProfileModal";
import ProfileModal from "@/components/profile/ProfileModal";
import AuthBridge from "@/components/system/AuthBridge";

const dmSans = DM_Sans({
    variable: '--font-dm-sans',
    subsets : ['latin', 'latin-ext'],
    weight  : ['1000'],
});

const poppins = Poppins({
    variable: '--font-poppins',
    subsets : ['latin', 'latin-ext'],
    weight  : ['400', '700'],
});

export const metadata: Metadata = {
    title: 'Credit Operations Platform',
    description: 'Credit and client management system.',
    icons: {
        icon: "/favicon.ico",
    },
};

export default function RootLayout({
                                       children,
                                   }: {
    children: React.ReactNode;
}) {
    return (
        <html lang="en" className="h-full">
        <body
            className={` 
    ${dmSans.variable} ${poppins.variable} 
    antialiased min-h-screen bg-[#F8FAFF] overflow-x-hidden   /* base background, matching Splash */
  `}
        >
        <AuthBridge/>
        <ReactQueryProvider>
            <ProfileProvider>
                {/* global modal (renders and hides itself) */}
                <ProfileModal />
                <AuthGuard>
                    <NavProvider>{children}</NavProvider>
                </AuthGuard>
            </ProfileProvider>
        </ReactQueryProvider>
        </body>
        </html>
    );
}

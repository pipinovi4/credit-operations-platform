// src/components/guards/AuthGuard.tsx
'use client';

import {useEffect, useState} from 'react';
import {useRouter, usePathname} from 'next/navigation';
import LoadingScreen from '@/components/ui/LoadingScreen';

export default function AuthGuard({children}: { children: React.ReactNode }) {
    const [ready, setReady] = useState(false);
    const router = useRouter();
    const pathname = usePathname();

    useEffect(() => {
        const user = localStorage.getItem('user');

        const isAuthLogin = pathname.startsWith('/auth/login');
        const isAuthRegister = pathname.startsWith('/auth/register');
        const isAuthLogout = pathname.startsWith('/auth/logout');
        const isAuthPage = pathname.startsWith('/auth');

        if (user) {
            if (isAuthLogin || isAuthRegister) {
                router.replace('/dashboard');
                return;
            }
            setReady(true);
            return;
        }

        localStorage.removeItem('accessToken');

        // do not allow access to /auth/logout
        if (isAuthLogout) {
            router.replace('/auth/login');
            return;
        }

        if (!isAuthPage) {
            router.replace('/auth/login');
            return;
        }

        setReady(true);
    }, [pathname, router]);

    return ready ? <>{children}</> : <LoadingScreen/>;
}

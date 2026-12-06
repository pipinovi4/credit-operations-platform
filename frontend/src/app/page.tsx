// src/app/page.tsx
'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import LoadingScreen from '@/components/ui/LoadingScreen';

export default function HomePage() {
    const router = useRouter();

    useEffect(() => {
        const user = localStorage.getItem('user');

        if (user) {
            router.replace('/dashboard');
        } else {
            router.replace('/auth/login');
        }
    }, [router]);

    return <LoadingScreen />;
}
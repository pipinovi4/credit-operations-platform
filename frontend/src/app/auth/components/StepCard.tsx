'use client';

import React from 'react';

type Props = {
    children: React.ReactNode;
    className?: string;
};

export default function RegisterStepCard({ children, className }: Props) {
    return (
        <div
            className={[
                'rounded-[24px] border border-[#E9EDF7] bg-white p-6 shadow-[0_8px_30px_rgba(15,23,42,0.04)] sm:p-7',
                className ?? '',
            ].join(' ')}
        >
            {children}
        </div>
    );
}
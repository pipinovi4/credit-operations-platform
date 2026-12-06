'use client';

import React from 'react';
import { AnimatePresence, motion } from 'framer-motion';

type Props = {
    stepKey: string;
    children: React.ReactNode;
};

export default function AnimatedStep({ stepKey, children }: Props) {
    return (
        <AnimatePresence mode="wait" initial={false}>
            <motion.div
                key={stepKey}
                initial={{ opacity: 0, x: 24 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -24 }}
                transition={{ duration: 0.22, ease: 'easeOut' }}
                className="flex h-full min-h-0 flex-1 flex-col"
            >
                {children}
            </motion.div>
        </AnimatePresence>
    );
}
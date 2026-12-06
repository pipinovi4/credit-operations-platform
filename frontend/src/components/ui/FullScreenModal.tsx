/* FullscreenModal.tsx */
'use client';

import {createPortal} from 'react-dom';
import {AnimatePresence, motion} from 'framer-motion';
import clsx from "clsx";

type Props = {
    modalOpen: boolean;
    toggleModal: () => void;
    children: React.ReactNode;
    z_index?: number | null;
};

export default function FullscreenModal({
                                            modalOpen, toggleModal, children, z_index = null
                                        }: Props) {
    /* the portal stays in the DOM; AnimatePresence controls mounting and unmounting */
    return createPortal(
        <AnimatePresence>
            {modalOpen && (
                <motion.div
                    key="overlay"
                    /* overlay fade */
                    initial={{opacity: 0}}
                    animate={{opacity: 1}}
                    exit={{opacity: 0}}
                    transition={{duration: .25}}
                    className={clsx(
                        "fixed inset-0 flex items-center justify-center bg-black/40 backdrop-blur-sm z-[100]"
                    )}
                    onClick={toggleModal}
                >
                    <motion.div
                        key="dialog"
                        /* slight zoom and fade for the content */
                        initial={{scale: .92, opacity: 0}}
                        animate={{scale: 1, opacity: 1}}
                        exit={{scale: .92, opacity: 0}}
                        transition={{duration: .25}}
                        onClick={e => e.stopPropagation()}
                    >
                        {children}
                    </motion.div>
                </motion.div>
            )}
        </AnimatePresence>,
        document.body,
    );
}

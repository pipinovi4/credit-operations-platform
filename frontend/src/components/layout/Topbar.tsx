'use client';

import { UserIcon } from '@/components/icons';
import { useProfileModal } from '@/components/profile/useProfileModal';

const Topbar = () => {
    const { open } = useProfileModal();

    return (
        <div className="fixed top-4 right-5 z-50">
            <button
                type="button"
                onClick={open}
                aria-label="Open account"
                className="
                    group
                    flex h-12 w-12 items-center justify-center
                    rounded-full
                    border border-[#E7E9F8]
                    bg-white/90
                    shadow-[0_10px_30px_rgba(43,54,116,0.12)]
                    backdrop-blur-md
                    transition-all duration-300
                    hover:-translate-y-0.5
                    hover:scale-[1.04]
                    hover:border-[#DCD6FF]
                    hover:shadow-[0_14px_38px_rgba(75,34,244,0.18)]
                    active:scale-95
                "
            >
                <span
                    className="
                        flex h-9 w-9 items-center justify-center
                        rounded-full
                        bg-[#F5F2FF]
                        transition-colors duration-300
                        group-hover:bg-[#EEE9FF]
                    "
                >
                    <UserIcon className="h-6 w-6 text-[#4B22F4]" />
                </span>
            </button>
        </div>
    );
};

export default Topbar;
import React from 'react';
import {RefreshCw, MoreHorizontal, ChevronDown, ChevronUp} from 'lucide-react';
import DropdownSelect from '@/components/ui/Select';

type Props = {
    title: string;
    labels: string[];
    roleIndex: number;
    onChangeRole: (i: number) => void;
    onReload: () => void;
    loading: boolean;
};

const CardHeader: React.FC<Props> = ({
                                         title, labels, roleIndex,
                                         onChangeRole, onReload, loading
                                     }) => {
    const activeLabel = labels[roleIndex] ?? 'List';

    const options = labels.map((label, idx) => ({
        value: String(idx),
        label,
    }));
    return (
        <div className="flex justify-between items-start mb-4 relative z-10">
            <div className="flex flex-col gap-1">
                <h2 className="text-lg font-extrabold text-[#2B3674] tracking-tight">
                    {title}: {activeLabel}
                </h2>

                {labels.length > 1 && (
                    <div className="relative w-50">
                        {labels.length > 1 && (
                            <div className="with-full">
                                <DropdownSelect
                                    value={String(roleIndex)}
                                    onChange={(v) => onChangeRole(Number(v))}
                                    options={labels.map((label, idx) => ({
                                        value: String(idx),
                                        label,
                                    }))}
                                    buttonClassName="
                                        mt-1 px-3 py-2 rounded-lg
                                        bg-[#F4F7FE] hover:bg-[#EEF3FF]
                                        text-[13px] font-medium text-[#2B3674]
                                        border border-transparent focus:border-[#7144ff]
                                    "
                                />
                            </div>
                        )}
                    </div>
                )}
            </div>

            <div className="flex items-center gap-2">
                <button
                    onClick={onReload}
                    title="Refresh"
                    className="relative z-10 cursor-pointer p-2 rounded-lg text-[#7144ff] hover:opacity-90 transition"
                >
                    <RefreshCw size={18} className={loading ? 'animate-spin' : ''}/>
                </button>
            </div>
        </div>
    );
};

export default CardHeader;

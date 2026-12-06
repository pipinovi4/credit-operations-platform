import {AssignOpenType, ViewModeType} from "@/app/analyze/config/types";
import {adminAssignBroker, adminAssignWorker} from "@/app/analyze/config/api";

type Props = {
    assignOpen: AssignOpenType;
    selectedId: string | null;
    setAssignOpen: (isAssignOpen: AssignOpenType) => void;
    refetchDetail: () => Promise<void>;
    viewMode: ViewModeType
};

const AssignDialog = (props: Props) => {
    const {assignOpen, selectedId, setAssignOpen, refetchDetail, viewMode} = props;

    return !assignOpen ? null : (
        <div
            className="fixed inset-0 z-[92] flex items-center justify-center bg-black/40 backdrop-blur-sm"
            onClick={() => setAssignOpen(null)}
        >
            <div
                className="w-[min(520px,92vw)] rounded-2xl border border-slate-200 bg-white p-5 shadow-2xl"
                onClick={(e) => e.stopPropagation()}
            >
                <h3 className="text-base font-bold text-[#2B3674] mb-1">
                    {assignOpen === 'worker' ? 'Change worker' : 'Change broker'}
                </h3>
                <p className="text-sm text-slate-600 mb-3">
                    Enter <b>email</b> (leave blank to remove the assignment).
                </p>
                <input
                    id="assign-input"
                    type="email"
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-primary/40 focus:border-primary"
                    placeholder={assignOpen === 'worker' ? 'worker@email' : 'broker@email'}
                />
                <div className="mt-4 flex justify-end gap-2">
                    <button
                        className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm hover:bg-slate-50"
                        onClick={() => setAssignOpen(null)}
                    >
                        Cancel
                    </button>
                    <button
                        className="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-white"
                        onClick={async () => {
                            const val = (document.getElementById('assign-input') as HTMLInputElement).value.trim();
                            const identifier = val === '' ? null : val;
                            try {
                                if (!selectedId) return;
                                if (assignOpen === 'worker') {
                                    await adminAssignWorker(selectedId, identifier);
                                } else {
                                    await adminAssignBroker(selectedId, identifier);
                                }
                                setAssignOpen(null);
                                if (viewMode === 'detail') await refetchDetail();
                            } catch (e: any) {
                                alert(e.message || 'Assignment error');
                            }
                        }}
                    >
                        Save
                    </button>
                </div>
            </div>
        </div>
    );
}

export default AssignDialog;
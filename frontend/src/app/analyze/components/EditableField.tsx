import React from "react";
import {FieldCard} from "@/app/analyze/components/FieldCard";
import {getLabel, formatByKey} from "@/app/analyze/config/utils";
import SearchInput from "@/components/ui/SearchInput";

type EditableFieldProps = {
    k: string;
    v: any;
    isEditing: boolean;
    editable: boolean;
    onToggle: () => void;
    editingValue: string;
    onChange: (v: string) => void;
    onCommit: () => void;
    onCancel: () => void;
};

const EditableField: React.FC<EditableFieldProps> = React.memo((props) => {
    const {k, v, isEditing, editable, onToggle, editingValue, onChange, onCommit, onCancel} = props;

    return (
        <FieldCard
            label={getLabel(k)}
            onClick={editable ? onToggle : undefined}
        >
            {isEditing ? (
                <div className="w-full" onClick={(e) => e.stopPropagation()}>
                    <SearchInput
                        value={editingValue}
                        onChange={onChange}
                        autoFocus
                        showClear
                        onEnter={onCommit}
                        onClear={onCancel}
                        placeholder="Enter a value…"
                    />
                </div>
            ) : (
                <div className="text-sm font-medium text-slate-800 break-words">
                    {formatByKey(k, v)}
                </div>
            )}
        </FieldCard>
    );
});

export default EditableField;
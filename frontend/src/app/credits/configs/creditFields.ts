import {FieldDef} from "./fields";
import {CreditOut, formatMoney, toRuDateTime, statusLabel} from "./types";

export const creditFields = (): FieldDef<CreditOut>[] => [
    {key: "issued_at", label: "Issuance", type: "read", format: (v) => toRuDateTime(v), editable: false},
    {key: "total_amount", label: "Total issued", type: "number", editable: true},
    {key: "approved_amount", label: "System commission", type: "number", editable: true},
    {
        key: "broker_amount",
        label: "Broker amount",
        type: "number",
        editable: true,
        format: (value) => formatMoney(value),
    },
    {key: "comment", label: "Comment", type: "text", editable: true},

];

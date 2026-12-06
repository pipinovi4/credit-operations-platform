// @ts-ignore
import { FieldDef } from "./fields";
// @ts-ignore
import { ApplicationOut, toRuDateTime } from "./types";

// @ts-ignore
export const applicationFields: FieldDef<ApplicationOut>[] = [
  { key: "data.full_name", label: "Full name", editable: true },
  { key: "data.email", label: "Email", editable: true },
  { key: "data.phone", label: "Phone", editable: true },
  { key: "data.reg_address", label: "Actual address", editable: true },
  { key: "created_at", label: "Created", type: "read", format: (v) => toRuDateTime(v) },
  { key: "is_deleted", label: "Record status", type: "read", format: (v) => (v ? "Deleted" : "Active") },
];
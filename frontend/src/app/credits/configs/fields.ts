 // fields.ts
"use client";

/**
 * Dot-path typing + tiny getters/setters for nested data.
 * Allows FieldDef<T> keys like: "data.full_name"
 */

export type Primitive =
  | string
  | number
  | boolean
  | bigint
  | symbol
  | null
  | undefined
  | Date;

// prevent blowing up on arrays
type IsTuple<T> = T extends readonly any[]
  ? number extends T["length"]
    ? false
    : true
  : false;

type ArrayKey = number;

// Build paths: "a" | "a.b" | "a.b.c"
export type Path<T> = T extends Primitive
  ? never
  : T extends readonly (infer V)[]
    ? IsTuple<T> extends true
      ? {
          [K in Exclude<keyof T, keyof any[]>]: K extends string
            ? `${K}` | `${K}.${Path<T[K]>}`
            : never;
        }[Exclude<keyof T, keyof any[]>]
      : `${ArrayKey}` | `${ArrayKey}.${Path<V>}`
    : {
        [K in Extract<keyof T, string>]: T[K] extends Primitive
          ? `${K}`
          : `${K}` | `${K}.${Path<T[K]>}`;
      }[Extract<keyof T, string>];

// Resolve type by path
export type PathValue<T, P extends string> =
  P extends `${infer K}.${infer Rest}`
    ? K extends keyof T
      ? PathValue<T[K], Rest>
      : unknown
    : P extends keyof T
      ? T[P]
      : unknown;

export type FieldType = "text" | "number" | "date" | "read";

export type FieldDef<T> = {
  key: Path<T>;
  label: string;
  type?: FieldType;
  placeholder?: string;
  editable?: boolean;
  /**
   * Formatter for display-only
   */
  format?: (value: any, entity: T) => string;
};
// lib/utils.ts
// Combines truthy className strings (similar to clsx)
export function cn(...inputs: Array<string | false | null | undefined>): string {
    return inputs.filter(Boolean).join(' ');
}

import {ExternalLink, FileText, ImageIcon} from "lucide-react";
import {useEffect, useRef, useState} from "react";
import {http} from "@/lib/http";

export function guessFileKind(url: string) {
    const u = url.toLowerCase();

    if (u.match(/\.(png|jpg|jpeg|webp|gif)$/)) return "image";
    if (u.match(/\.(pdf)$/)) return "pdf";

    return "file";
}

function FileCard({url, idx}: { url: string; idx: number }) {
    const [signed, setSigned] = useState<string | null>(null);

    const kind = guessFileKind(url);
    const Icon = kind === "image" ? ImageIcon : FileText;

    const cache = useRef(new Map<string, string>());

    useEffect(() => {
        let cancelled = false;

        if (cache.current.has(url)) {
            setSigned(cache.current.get(url)!);
            return;
        }

        (async () => {
            try {
                const res = await http<{ url: string }>(
                    "/api/entities/files/presign-by-url",
                    {
                        method: "POST",
                        json: {url},
                    }
                );

                cache.current.set(url, res.url);

                if (!cancelled) setSigned(res.url);
            } catch {
                if (!cancelled) setSigned(null);
            }
        })();

        return () => {
            cancelled = true;
        };
    }, [url]);

    return (
        <div className="flex items-center justify-between gap-2 rounded-lg border border-slate-200 bg-white px-3 py-2">
            <div className="flex items-center gap-3 min-w-0">
                {kind === "image" && signed ? (
                    <img
                        src={signed}
                        className="h-10 w-10 rounded-md object-cover border border-slate-200"
                    />
                ) : (
                    <div
                        className="h-10 w-10 rounded-md border border-slate-200 bg-slate-50 flex items-center justify-center">
                        <Icon size={18} className="text-slate-600"/>
                    </div>
                )}

                <div className="min-w-0">
                    <div className="text-sm font-medium text-slate-800 truncate">
                        {kind === "image" ? "Image" : kind === "pdf" ? "PDF" : "File"} #{idx + 1}
                    </div>
                    <div className="text-[11px] text-slate-500 truncate">
                        {signed ?? "loading..."}
                    </div>
                </div>
            </div>

            <div className="flex items-center gap-2 shrink-0">
                {signed && (
                    <a
                        href={signed}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-xs font-semibold text-blue-700 hover:text-blue-800"
                    >
                        <ExternalLink size={14}/>
                        Open
                    </a>
                )}
            </div>
        </div>
    );
}

export default FileCard;
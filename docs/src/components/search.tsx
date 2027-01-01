import { useNavigate } from "@tanstack/react-router";
import { Search, X } from "lucide-react";
import { useEffect, useRef } from "react";

import { useDocsSearch } from "@/lib/search";

interface SearchDialogProps {
    open: boolean;
    onClose: () => void;
}

export function SearchDialog({ open, onClose }: SearchDialogProps) {
    const navigate = useNavigate();
    const inputRef = useRef<HTMLInputElement>(null);
    const { search, onSearchChange, data, isLoading, error } = useDocsSearch();

    useEffect(() => {
        if (!open) return;
        const timer = window.setTimeout(() => inputRef.current?.focus(), 0);
        const onKeyDown = (event: KeyboardEvent) => {
            if (event.key === "Escape") onClose();
        };
        window.addEventListener("keydown", onKeyDown);
        return () => {
            window.clearTimeout(timer);
            window.removeEventListener("keydown", onKeyDown);
        };
    }, [open, onClose]);

    if (!open) return null;

    const items = data?.items ?? [];

    return (
        <div
            className="docs-search-backdrop"
            role="presentation"
            onClick={(event) => {
                if (event.target === event.currentTarget) onClose();
            }}
        >
            <div className="docs-search-dialog" role="dialog" aria-modal="true" aria-label="検索" data-lenis-prevent>
                <div className="docs-search-head">
                    <Search size={16} aria-hidden="true" />
                    <input
                        ref={inputRef}
                        type="search"
                        value={search}
                        onChange={(event) => onSearchChange(event.target.value)}
                        placeholder="ドキュメントを検索..."
                        className="docs-search-input"
                        aria-label="検索キーワード"
                    />
                    <button type="button" className="docs-search-close" onClick={onClose} aria-label="検索を閉じる">
                        <X size={16} aria-hidden="true" />
                    </button>
                </div>

                <div className="docs-search-results" data-lenis-prevent>
                    {error && <p className="docs-search-empty">検索に失敗しました。</p>}
                    {!error && isLoading && items.length === 0 && <p className="docs-search-empty">検索中...</p>}
                    {!error && !isLoading && search.trim() && items.length === 0 && (
                        <p className="docs-search-empty">該当する項目が見つかりませんでした。</p>
                    )}
                    {!error && !search.trim() && (
                        <p className="docs-search-empty">キーワードを入力すると全文検索できます。</p>
                    )}
                    {items.map((item) => {
                        if ("type" in item && item.type === "table") return null;
                        const snippet = typeof item.content === "string" ? item.content : "";
                        return (
                            <button
                                key={item.id}
                                type="button"
                                className="docs-search-item"
                                onClick={() => {
                                    const [rawPath, hash] = item.url.split("#");
                                    const path = !rawPath || rawPath === "/" ? "/" : `${rawPath.replace(/\/+$/, "")}/`;
                                    onClose();
                                    void navigate({ to: path, hash });
                                }}
                            >
                                <span className="docs-search-item-title">{snippet}</span>
                                <span className="docs-search-item-snippet">{item.url}</span>
                            </button>
                        );
                    })}
                </div>
            </div>
        </div>
    );
}

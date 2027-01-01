import { Link, useRouterState } from "@tanstack/react-router";
import { Search, X } from "lucide-react";
import { type ReactNode, useEffect, useState } from "react";

import { SearchDialog } from "@/components/search";
import type { NavItem } from "@/lib/docs-index";
import { appName, docsRoute, githubUrl } from "@/lib/shared";

function normalize(path: string): string {
    if (path === "/") return "/";
    return `${path.replace(/\/+$/, "")}/`;
}

function NavList({ items, pathname, onNavigate }: { items: NavItem[]; pathname: string; onNavigate?: () => void }) {
    const current = normalize(pathname);

    return (
        <ul className="docs-nav-list">
            {items.map((item, idx) => {
                if (item.type === "separator") {
                    return (
                        <li key={`sep-${item.title}-${idx}`} className="docs-nav-separator">
                            {item.title}
                        </li>
                    );
                }

                if (item.type === "folder") {
                    return (
                        <li key={`folder-${item.title}-${idx}`}>
                            {item.url ? (
                                <Link
                                    to={item.url}
                                    className="docs-nav-link"
                                    data-active={current === normalize(item.url) ? "true" : undefined}
                                    onClick={onNavigate}
                                >
                                    {item.title}
                                </Link>
                            ) : (
                                <span className="docs-nav-separator">{item.title}</span>
                            )}
                            {item.children.length > 0 && (
                                <div className="docs-nav-children">
                                    <NavList items={item.children} pathname={pathname} onNavigate={onNavigate} />
                                </div>
                            )}
                        </li>
                    );
                }

                return (
                    <li key={item.url}>
                        <Link
                            to={item.url}
                            className="docs-nav-link"
                            data-active={current === normalize(item.url) ? "true" : undefined}
                            onClick={onNavigate}
                        >
                            {item.title}
                        </Link>
                    </li>
                );
            })}
        </ul>
    );
}

export function DocsHeader({ onOpenSearch, onOpenMenu }: { onOpenSearch?: () => void; onOpenMenu?: () => void }) {
    return (
        <header className="docs-header">
            <div className="docs-header-inner">
                <Link to={docsRoute} className="docs-brand">
                    {appName}
                </Link>

                <div className="docs-header-actions">
                    {onOpenSearch && (
                        <button
                            type="button"
                            className="docs-header-action docs-search-trigger-mobile"
                            onClick={onOpenSearch}
                        >
                            <Search size={15} aria-hidden="true" />
                            <span>検索</span>
                        </button>
                    )}
                    <a
                        href={githubUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="docs-header-action docs-header-github"
                    >
                        GitHub
                    </a>
                    {onOpenMenu && (
                        <button type="button" className="docs-header-action docs-menu-trigger" onClick={onOpenMenu}>
                            メニュー
                        </button>
                    )}
                </div>
            </div>
        </header>
    );
}

export function DocsShell({ nav, children }: { nav: NavItem[]; children: ReactNode }) {
    const pathname = useRouterState({ select: (state) => state.location.pathname });
    const [searchOpen, setSearchOpen] = useState(false);
    const [menuOpen, setMenuOpen] = useState(false);

    useEffect(() => {
        const onKeyDown = (event: KeyboardEvent) => {
            if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
                event.preventDefault();
                setSearchOpen(true);
            } else if (
                event.key === "/" &&
                !(event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement)
            ) {
                event.preventDefault();
                setSearchOpen(true);
            }
        };
        window.addEventListener("keydown", onKeyDown);
        return () => window.removeEventListener("keydown", onKeyDown);
    }, []);

    return (
        <>
            <DocsHeader onOpenSearch={() => setSearchOpen(true)} onOpenMenu={() => setMenuOpen(true)} />

            <div className="docs-frame">
                <nav className="docs-nav" aria-label="ドキュメント">
                    <button type="button" className="docs-search-trigger" onClick={() => setSearchOpen(true)}>
                        <Search size={15} aria-hidden="true" />
                        <span>検索</span>
                    </button>
                    <NavList items={nav} pathname={pathname} />
                </nav>
                {children}
            </div>

            {menuOpen && (
                <div
                    className="docs-drawer-backdrop"
                    role="presentation"
                    onClick={(event) => {
                        if (event.target === event.currentTarget) setMenuOpen(false);
                    }}
                >
                    <div
                        className="docs-drawer-panel"
                        role="dialog"
                        aria-modal="true"
                        aria-label="メニュー"
                        data-lenis-prevent
                    >
                        <div className="docs-drawer-head">
                            <span className="docs-brand">{appName}</span>
                            <button
                                type="button"
                                className="docs-search-close"
                                onClick={() => setMenuOpen(false)}
                                aria-label="メニューを閉じる"
                            >
                                <X size={16} aria-hidden="true" />
                            </button>
                        </div>
                        <NavList items={nav} pathname={pathname} onNavigate={() => setMenuOpen(false)} />
                        <div className="docs-drawer-footer">
                            <a
                                href={githubUrl}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="docs-nav-link"
                                onClick={() => setMenuOpen(false)}
                            >
                                GitHub
                            </a>
                        </div>
                    </div>
                </div>
            )}

            <SearchDialog open={searchOpen} onClose={() => setSearchOpen(false)} />
        </>
    );
}

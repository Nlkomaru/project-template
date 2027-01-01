import { type TOCItemType, useActiveAnchor } from "fumadocs-core/toc";

function TocList({ items }: { items: TOCItemType[] }) {
    const active = useActiveAnchor();

    return (
        <ul className="docs-toc-list">
            {items.map((item) => {
                const id = item.url.replace(/^#/, "");
                const isActive = active === id;
                const indent = Math.max(0, item.depth - 2) * 12;

                return (
                    <li key={item.url}>
                        <a
                            href={item.url}
                            className="docs-toc-link"
                            data-active={isActive ? "true" : undefined}
                            style={indent > 0 ? { paddingLeft: `${14 + indent}px` } : undefined}
                        >
                            {item.title}
                        </a>
                    </li>
                );
            })}
        </ul>
    );
}

export function DesktopToc({ items }: { items: TOCItemType[] }) {
    if (items.length === 0) return null;

    return (
        <aside className="docs-toc-desktop" aria-label="目次">
            <p className="docs-toc-label">目次</p>
            <TocList items={items} />
        </aside>
    );
}

export function MobileToc({ items }: { items: TOCItemType[] }) {
    if (items.length === 0) return null;

    return (
        <details className="docs-toc-mobile">
            <summary>目次</summary>
            <TocList items={items} />
        </details>
    );
}

import { createFileRoute, Link, notFound, useHydrated } from "@tanstack/react-router";
import { AnchorProvider } from "fumadocs-core/toc";
import { Suspense, use, useState } from "react";

import { useMDXComponents } from "@/components/mdx";
import { DesktopToc, MobileToc } from "@/components/toc";
import { type DocsIndexPage, loadDocsIndex } from "@/lib/docs-index";
import { appName } from "@/lib/shared";
import { docs } from "@/lib/source";

export const Route = createFileRoute("/_docs/$")({
    component: Page,
    loader: async ({ params }) => {
        const slugs = params._splat?.split("/").filter((v) => v.length > 0) ?? [];
        const index = await loadDocsIndex();
        const page = index.pages[slugs.join("/")];
        if (!page) throw notFound();

        await docs.getPage(page.path)?.preload();
        return page;
    },
    head: ({ loaderData }) => ({
        meta: loaderData
            ? [
                  { title: `${loaderData.title} | ${appName}` },
                  ...(loaderData.description ? [{ name: "description", content: loaderData.description }] : []),
              ]
            : [],
    }),
});

function Content({ info }: { info: DocsIndexPage }) {
    // Captured on mount: false for the server-rendered first page, true for every page navigated to.
    const [entered] = useState(useHydrated());
    const enterClass = entered ? " docs-enter" : "";
    const page = docs.getPage(info.path);
    if (!page) throw new Error(`unknown page: ${info.path}`);

    const { toc } = use(page.load());
    const MDX = page.body;

    return (
        <AnchorProvider toc={toc}>
            <main className={`docs-main${enterClass}`}>
                <article>
                    <header className="docs-article-header">
                        <h1 className="docs-title">{page.title}</h1>
                        {page.description && <p className="docs-lead">{page.description}</p>}
                    </header>

                    <MobileToc items={toc} />

                    <div className="docs-prose">
                        <MDX components={useMDXComponents()} />
                    </div>

                    {(info.prev || info.next) && (
                        <nav className="docs-pager" aria-label="前後のページ">
                            {info.prev && (
                                <Link to={info.prev.url} className="docs-pager-link">
                                    <span className="docs-pager-hint">前へ</span>
                                    <span className="docs-pager-title">{info.prev.title}</span>
                                </Link>
                            )}
                            {info.next && (
                                <Link to={info.next.url} className="docs-pager-link" data-align="end">
                                    <span className="docs-pager-hint">次へ</span>
                                    <span className="docs-pager-title">{info.next.title}</span>
                                </Link>
                            )}
                        </nav>
                    )}
                </article>
            </main>

            <DesktopToc items={toc} className={enterClass} />
        </AnchorProvider>
    );
}

function Page() {
    const info = Route.useLoaderData();

    return (
        <Suspense>
            <Content key={info.url} info={info} />
        </Suspense>
    );
}

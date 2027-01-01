let source: HTMLElement | undefined;

export function titleTransitionName(url: string): string {
    return `title-${url.replace(/^\/+|\/+$/g, "").replace(/[^\p{L}\p{N}]+/gu, "-")}`;
}

/** Let the clicked link's title move to the heading of the page it opens. */
export function startTitleTransition(link: HTMLElement, url: string) {
    endTitleTransition();
    source = link.querySelector<HTMLElement>("[data-title]") ?? undefined;
    source?.style.setProperty("view-transition-name", titleTransitionName(url));
}

/** Two elements with the same name cancel the transition, so the link gives it up once the heading exists. */
export function endTitleTransition() {
    source?.style.removeProperty("view-transition-name");
    source = undefined;
}

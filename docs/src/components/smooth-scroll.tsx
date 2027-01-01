import { useRouterState } from "@tanstack/react-router";
import Lenis from "lenis";
import { useEffect, useRef } from "react";

const PREVENT_SELECTOR = '[role="dialog"], [data-lenis-prevent], pre';

export function SmoothScroll() {
    const lenisRef = useRef<Lenis | null>(null);
    const pathname = useRouterState({ select: (state) => state.location.pathname });

    useEffect(() => {
        const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

        const destroyLenis = () => {
            lenisRef.current?.destroy();
            lenisRef.current = null;
        };

        const syncLenis = () => {
            if (reducedMotion.matches) {
                destroyLenis();
                return;
            }
            if (lenisRef.current) return;

            lenisRef.current = new Lenis({
                autoRaf: true,
                lerp: 0.12,
                smoothWheel: true,
                anchors: true,
                prevent: (node) => Boolean(node.closest(PREVENT_SELECTOR)),
            });
        };

        syncLenis();
        reducedMotion.addEventListener("change", syncLenis);

        return () => {
            reducedMotion.removeEventListener("change", syncLenis);
            destroyLenis();
        };
    }, []);

    useEffect(() => {
        const lenis = lenisRef.current;
        if (!lenis) return;

        lenis.scrollTo(window.scrollY, { immediate: true });
        lenis.resize();
    }, [pathname]);

    return null;
}

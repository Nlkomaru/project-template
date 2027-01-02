import type { ComponentProps } from "react";

export type ImageData = { src: string; width: number; height: number; blurDataURL?: string };

/** An image that keeps its space and shows a blurred preview until it has loaded. */
export function Image({ src, ...props }: Omit<ComponentProps<"img">, "src"> & { src?: string | ImageData }) {
    if (typeof src !== "object") return <img {...props} src={src} />;
    const { blurDataURL, ...image } = src;
    return (
        <img
            {...image}
            {...props}
            // Some browsers draw the alt text over the preview while loading
            style={
                blurDataURL ? { background: `url("${blurDataURL}") center / cover`, color: "transparent" } : undefined
            }
        />
    );
}

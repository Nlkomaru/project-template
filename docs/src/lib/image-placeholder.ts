import { decode, encode } from "blurhash";
import sharp, { type Sharp } from "sharp";
import type { Plugin } from "vite-plus";

const image = /\.(png|jpe?g|webp|avif)$/i;
const placeholder = /\.(png|jpe?g|webp|avif)\?placeholder$/i;

/** The BlurHash is decoded here, so the browser needs neither the decoder nor a canvas. */
async function blurDataURL(source: Sharp) {
    const { data, info } = await source
        .resize(32, 32, { fit: "inside" })
        .toColourspace("srgb")
        .ensureAlpha()
        .raw()
        .toBuffer({ resolveWithObject: true });
    const { width, height } = info;
    const hash = encode(new Uint8ClampedArray(data), width, height, 4, 4);
    const preview = await sharp(decode(hash, width, height), { raw: { width, height, channels: 4 } })
        .webp({ quality: 100 })
        .toBuffer();
    return `data:image/webp;base64,${preview.toString("base64")}`;
}

/**
 * Resolve `*.png?placeholder` to the image URL with its size and a BlurHash preview.
 * Images in MDX files are imported by fumadocs, and get the same treatment without the query.
 */
export function imagePlaceholder(): Plugin {
    return {
        name: "image-placeholder",
        enforce: "pre",
        async resolveId(id, importer) {
            if (!image.test(id) || !importer || !/\.mdx(\?|$)/.test(importer)) return;
            const resolved = await this.resolve(id, importer, { skipSelf: true });
            return resolved && `${resolved.id}?placeholder`;
        },
        async load(id) {
            if (!placeholder.test(id)) return;
            const file = id.slice(0, id.lastIndexOf("?"));
            this.addWatchFile(file);

            const source = sharp(file).autoOrient();
            const { autoOrient: size } = await source.metadata();
            const { isOpaque } = await source.stats();
            const data = {
                width: size.width,
                height: size.height,
                // A preview would stay visible behind a transparent image
                blurDataURL: isOpaque ? await blurDataURL(source) : undefined,
            };
            return `import src from ${JSON.stringify(file)};\nexport default { src, ...${JSON.stringify(data)} };`;
        },
    };
}

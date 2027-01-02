import { Link } from "@tanstack/react-router";
import { Check, Copy } from "lucide-react";
import type { MDXComponents } from "mdx/types";
import { type ComponentProps, useRef, useState } from "react";

import { Image } from "./image";

function CodeBlock(props: ComponentProps<"pre">) {
    const preRef = useRef<HTMLPreElement>(null);
    const [copied, setCopied] = useState(false);

    const handleCopy = async () => {
        const text = preRef.current?.innerText ?? "";
        if (!text) return;
        await navigator.clipboard.writeText(text);
        setCopied(true);
        window.setTimeout(() => setCopied(false), 1600);
    };

    return (
        <div className="docs-codeblock">
            <pre {...props} ref={preRef} />
            <button
                type="button"
                className="docs-code-copy"
                onClick={handleCopy}
                aria-label={copied ? "コピーしました" : "コードをコピー"}
            >
                {copied ? <Check size={15} /> : <Copy size={15} />}
            </button>
        </div>
    );
}

function MdxLink({ href = "", children, ...props }: ComponentProps<"a">) {
    const isExternal = /^https?:\/\//.test(href);
    if (isExternal) {
        return (
            <a href={href} target="_blank" rel="noopener noreferrer" {...props}>
                {children}
            </a>
        );
    }
    if (href.startsWith("#")) {
        return (
            <a href={href} {...props}>
                {children}
            </a>
        );
    }
    const [path, hash] = href.split("#");
    return (
        <Link to={path} hash={hash} {...props}>
            {children}
        </Link>
    );
}

/** A link styled as a solid pill, for the main action of a page. */
function Button(props: ComponentProps<"a">) {
    return <MdxLink {...props} className="docs-button" />;
}

function CalloutContainer({ children }: ComponentProps<"div">) {
    return <aside className="docs-callout">{children}</aside>;
}

function CalloutTitle({ children }: ComponentProps<"p">) {
    return <p className="docs-callout-title">{children}</p>;
}

function CalloutDescription({ children }: ComponentProps<"div">) {
    return <div className="docs-callout-body">{children}</div>;
}

export function getMDXComponents(components?: MDXComponents) {
    return {
        pre: CodeBlock,
        a: MdxLink,
        img: Image,
        Button,
        CalloutContainer,
        CalloutTitle,
        CalloutDescription,
        ...components,
    } satisfies MDXComponents;
}

export const useMDXComponents = getMDXComponents;

declare global {
    type MDXProvidedComponents = ReturnType<typeof getMDXComponents>;
}

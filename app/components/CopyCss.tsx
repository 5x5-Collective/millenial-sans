"use client";

import { useState } from "react";

const CSS = `@font-face {
  font-family: "Millennial Sans";
  src: url("MillennialSans-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "Millennial Sans";
  src: url("MillennialSans-Bold.woff2") format("woff2");
  font-weight: 700;
  font-style: normal;
  font-display: swap;
}

body {
  font-family: "Millennial Sans", sans-serif;
  font-feature-settings: "calt" 1;
  font-variant-ligatures: contextual;
}`;

export function CopyCss() {
  const [copied, setCopied] = useState(false);

  async function copy() {
    await navigator.clipboard.writeText(CSS);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1600);
  }

  return (
    <div className="css-wrap">
      <div className="css-toolbar">
        <button type="button" className="btn" onClick={copy}>
          {copied ? "Copied" : "Copy CSS"}
        </button>
      </div>
      <pre className="css-block">
        <code>{CSS}</code>
      </pre>
    </div>
  );
}

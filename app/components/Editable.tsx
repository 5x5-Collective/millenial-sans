"use client";

import { useEffect, useRef, type CSSProperties } from "react";

type EditableProps = {
  value: string;
  onChange: (value: string) => void;
  className?: string;
  style?: CSSProperties;
  ariaLabel: string;
};

export function Editable({
  value,
  onChange,
  className,
  style,
  ariaLabel,
}: EditableProps) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const node = ref.current;
    if (!node) return;
    if (document.activeElement === node) return;
    if (node.innerText !== value) {
      node.innerText = value;
    }
  }, [value]);

  return (
    <div
      ref={ref}
      className={className}
      style={style}
      contentEditable
      suppressContentEditableWarning
      role="textbox"
      aria-multiline="true"
      aria-label={ariaLabel}
      spellCheck={false}
      onInput={() => onChange(ref.current?.innerText ?? "")}
    />
  );
}

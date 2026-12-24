"use client";

import { useMemo, useState } from "react";
import { Editable } from "./Editable";

const DEFAULT_TEXT =
  "Hi Maya, I LITERALLY Cannot Believe Dr. Patel And Subramanian Canceled New York Plans—we track bugs in Linear while Linear regression runs in the background. Venmo Me ASAP, No Worries If Not!";

const PRESETS = [
  {
    label: "Group Chat",
    text: "Hi Maya, I LITERALLY Cannot Believe Priya Canceled Brooklyn Plans To Stay In With Oat Milk Matcha.",
  },
  {
    label: "Source-Casing & Brands",
    text: "we track bugs in Linear and code in Cursor. Linear regression is cool. Cursor blinked on screen.",
  },
  {
    label: "Unseen World Names",
    text: "Subramanian joined the call. Dabrowski sent the deck. Fujimoto, Jankovic, and Adeyemi are on it.",
  },
  {
    label: "Dr. Patel In New York",
    text: "Dr. Patel Flew From New York To San Francisco For Oat Milk Matcha And A Soft Launch.",
  },
  {
    label: "Surnames & Initials",
    text: "Sarah O'Brien, McDonald, And I. M. Pei Met Near Central Park In May.",
  },
  {
    label: "ALL CAPS Energy",
    text: "OMG THIS MATCHA IS SO GOOD PLEASE SEND THE VENMO ASAP",
  },
] as const;

export function Playground() {
  const [text, setText] = useState(DEFAULT_TEXT);
  const [calt, setCalt] = useState(true);
  const [split, setSplit] = useState(false);
  const [bold, setBold] = useState(false);
  const [size, setSize] = useState(40);

  const featureStyle = useMemo(
    () => ({
      fontWeight: bold ? 700 : 400,
      fontSize: `${size}px`,
    }),
    [bold, size],
  );

  return (
    <div className="playground">
      <div className="toolbar">
        <div className="seg" role="group" aria-label="Contextual Alternates">
          <button
            type="button"
            aria-pressed={calt}
            onClick={() => setCalt(true)}
          >
            calt On
          </button>
          <button
            type="button"
            aria-pressed={!calt}
            onClick={() => setCalt(false)}
          >
            calt Off
          </button>
        </div>

        <div className="seg" role="group" aria-label="Raw Versus Shaped">
          <button
            type="button"
            aria-pressed={!split}
            onClick={() => setSplit(false)}
          >
            Live
          </button>
          <button
            type="button"
            aria-pressed={split}
            onClick={() => setSplit(true)}
          >
            Raw Vs. Shaped
          </button>
        </div>

        <div className="seg" role="group" aria-label="Font Weight">
          <button
            type="button"
            aria-pressed={!bold}
            onClick={() => setBold(false)}
          >
            Regular
          </button>
          <button
            type="button"
            aria-pressed={bold}
            onClick={() => setBold(true)}
          >
            Bold
          </button>
        </div>

        <label className="slider">
          Size {size}px
          <input
            type="range"
            min={22}
            max={72}
            value={size}
            onChange={(event) => setSize(Number(event.target.value))}
          />
        </label>
      </div>

      <div className="chips">
        {PRESETS.map((preset) => (
          <button
            key={preset.label}
            type="button"
            className="chip"
            aria-pressed={text === preset.text}
            onClick={() => setText(preset.text)}
          >
            {preset.label}
          </button>
        ))}
      </div>

      <div className={`stage${split ? " split" : ""}`}>
        {split ? (
          <>
            <div className="pane">
              <p className="pane-label">What You Type</p>
              <Editable
                className="editor"
                ariaLabel="Raw Typed Text"
                value={text}
                onChange={setText}
                style={{
                  ...featureStyle,
                  fontFeatureSettings: '"calt" 0',
                  fontVariantLigatures: "none",
                }}
              />
            </div>
            <div className="pane">
              <p className="pane-label">What Millennial Sans Renders</p>
              <Editable
                className="editor"
                ariaLabel="Shaped Text"
                value={text}
                onChange={setText}
                style={{
                  ...featureStyle,
                  fontFeatureSettings: '"calt" 1',
                  fontVariantLigatures: "contextual",
                }}
              />
            </div>
          </>
        ) : (
          <div className="pane">
            <p className="pane-label">
              {calt ? "Live Rendering · calt On" : "Underlying Capitals · calt Off"}
            </p>
            <Editable
              className="editor"
              ariaLabel="Playground Editor"
              value={text}
              onChange={setText}
              style={{
                ...featureStyle,
                fontFeatureSettings: calt ? '"calt" 1' : '"calt" 0',
                fontVariantLigatures: calt ? "contextual" : "none",
              }}
            />
          </div>
        )}
      </div>

      <p className="hint">
        Click In And Type Like The Group Chat. The Underlying Characters Never
        Change — OpenType calt Runs The Compiled Classifier While Drawing.
      </p>
    </div>
  );
}

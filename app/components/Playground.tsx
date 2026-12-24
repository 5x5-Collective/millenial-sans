"use client";

import { useMemo, useState } from "react";
import { Editable } from "./Editable";

const DEFAULT_TEXT =
  "brb, mom needs the phone line. left my away message on AIM and downloaded Dashboard Confessional from LimeWire. Subramanian says Dr. Patel is moving back to Chicago, ttyl!";

const PRESETS = [
  {
    label: "away message",
    text: "brb, mom needs the phone line. I'll change my away message when I'm back on AIM.",
  },
  {
    label: "LimeWire & brands",
    text: "downloaded it from LimeWire. we track bugs in Linear. Linear regression is cool.",
  },
  {
    label: "unseen world names",
    text: "Subramanian changed her away message. Dabrowski burned a CD. ping Okafor on AIM.",
  },
  {
    label: "MySpace top 8",
    text: "Fujimoto, Jankovic and Adeyemi are in my MySpace Top 8.",
  },
  {
    label: "Dr. Patel in Chicago",
    text: "Dr. Patel moved from New York to Chicago with a new Motorola Razr.",
  },
  {
    label: "Title Case & months",
    text: "I Literally Cannot Believe Winamp Crashed Again. see you in May on Monday.",
  },
  {
    label: "all caps energy",
    text: "OMG BRB MOM NEEDS THE PHONE LINE TTYL",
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
            calt on
          </button>
          <button
            type="button"
            aria-pressed={!calt}
            onClick={() => setCalt(false)}
          >
            calt off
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
              <p className="pane-label">what you type</p>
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
              <p className="pane-label">what millennial sans renders</p>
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
              {calt ? "live rendering · calt on" : "underlying capitals · calt off"}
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
        Click In And Type Like It&apos;s 2005. The Underlying Characters Never
        Change — OpenType calt runs the compiled classifier while drawing.
      </p>
    </div>
  );
}

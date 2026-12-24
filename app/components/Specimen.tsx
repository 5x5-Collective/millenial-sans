"use client";

import { useState } from "react";
import { Editable } from "./Editable";

const ROWS = [
  "we track bugs in Linear. Linear regression is cool.",
  "we code in Cursor. Cursor blinked on screen.",
  "open it in Raycast and publish on Substack. Stripe pattern looks great.",
  "Subramanian joined the call. Dabrowski emailed the deck.",
  "Fujimoto, Jankovic, and Adeyemi are reviewing it. ping Okafor on slack.",
  "I Literally Cannot Believe This Happened To The Group Chat.",
  "Hey Priya, Did You See What Sarah Said In The Group Chat Today?",
  "Dr Patel And Dr. Patel Met Alex In New York For Oat Milk Matcha.",
  "New Plans In New York. Long Brunch On Long Island.",
  "Don't Forget O'Brien, McDonald And MacArthur. No Worries If Not.",
  "I. M. Pei Walked Through Central Park. It Was I. Then We Left.",
  "see you in May on Monday? Hi May, Dear April.",
  "Hi Devon, Can You Venmo Me For The Trader Joe's Run? No Worries If Not.",
  "Hi Team, Per My Last Email, Please Review The Deck Tomorrow With Alex.",
  "OMG WAIT WHAT IS HAPPENING RIGHT NOW",
];

export function Specimen() {
  const [rows, setRows] = useState(ROWS);

  function update(index: number, value: string) {
    setRows((current) => current.map((row, i) => (i === index ? value : row)));
  }

  return (
    <div className="specimen">
      <div className="spec-head">
        <span>What You Type</span>
        <span>What Millennial Sans Renders</span>
      </div>
      {rows.map((row, index) => (
        <div className="spec-row" key={index}>
          <Editable
            className="spec-cell raw"
            ariaLabel={`Typed Example ${index + 1}`}
            value={row}
            onChange={(value) => update(index, value)}
            style={{
              fontFeatureSettings: '"calt" 0',
              fontVariantLigatures: "none",
            }}
          />
          <Editable
            className="spec-cell shaped"
            ariaLabel={`Rendered Example ${index + 1}`}
            value={row}
            onChange={(value) => update(index, value)}
            style={{
              fontFeatureSettings: '"calt" 1',
              fontVariantLigatures: "contextual",
            }}
          />
        </div>
      ))}
    </div>
  );
}

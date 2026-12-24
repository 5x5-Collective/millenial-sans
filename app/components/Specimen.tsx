"use client";

import { useState } from "react";
import { Editable } from "./Editable";

const ROWS = [
  "I Literally Cannot Believe Jon And Donna Went To Brooklyn Without Me.",
  "Hey Priya, Did You See What Sarah Said In Slack Today?",
  "Dr Patel And Dr. Patel Met Alex In New York.",
  "New Feature In New York. Long Meeting On Long Island.",
  "United We Stand In The United States.",
  '"Hey Priya," Said Jon\'s Mom. (Donna) — New York\'s Finest.',
  "Don't Forget O'Brien, McDonald And MacArthur.",
  "J. K. Rowling And John F. Kennedy. It Was I. Then We Left.",
  "Aunt May, Sen. Warren And Gov. Newsom Walked Through Central Park.",
  "Wall Street, Silicon Valley And The New York Times.",
  "in May? on April 12? Will This Work? Hi May, Dear April.",
  "Hi Team, Please Review The Same Deck Tomorrow With Nikhil And Eli.",
  "OMG WAIT WHAT IS HAPPENING RIGHT NOW",
  "Thanks Everyone! Hey Guys, Hi All. Hey There.",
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

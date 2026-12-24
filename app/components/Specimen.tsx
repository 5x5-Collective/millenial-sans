"use client";

import { useState } from "react";
import { Editable } from "./Editable";

const ROWS = [
  "I Literally Cannot Believe Maya And Priya Canceled Brooklyn Plans To Stay In.",
  "Hey Priya, Did You See What Sarah Said In The Group Chat Today?",
  "Dr Patel And Dr. Patel Met Alex In New York For Oat Milk Matcha.",
  "New Plans In New York. Long Brunch On Long Island.",
  "United We Stand In The United States.",
  '"Hey Priya," Said Maya\'s Mom. (Sarah) — New York\'s Finest.',
  "Don't Forget O'Brien, McDonald And MacArthur. No Worries If Not.",
  "I. M. Pei And F. Scott Fitzgerald. It Was I. Then We Left.",
  "Aunt May, Sen. Warren And Gov. Newsom Walked Through Central Park.",
  "Wall Street, Silicon Valley And The New York Times.",
  "in May? on April 12? Will This Work? Hi May, Dear April.",
  "Hi Devon, Can You Venmo Me For The Trader Joe's Run? No Worries If Not.",
  "Hi Team, Per My Last Email, Please Review The Same Deck Tomorrow With Alex And Sam.",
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

"use client";

import { useState } from "react";
import { Editable } from "./Editable";

const ROWS = [
  "downloaded it from LimeWire. we track bugs in Linear. Linear regression is cool.",
  "left my away message on AIM. Aim higher next time.",
  "we code in Cursor. Cursor blinked on screen.",
  "Stripe pattern looks great, but I paid with Stripe.",
  "Subramanian changed her away message on AIM.",
  "ping Okafor on AIM before he signs off.",
  "Dabrowski burned a mix CD of The Postal Service for Fujimoto.",
  "Jankovic and Adeyemi commented on my MySpace profile.",
  "I Literally Cannot Believe Winamp Crashed Again.",
  "Dr. Patel and Dr Patel moved back to Chicago from New York.",
  "BRB MOM NEEDS THE PHONE LINE",
  "see you in May on Monday? Hi May, Dear April.",
  "I'll be on AIM after school. I think I'm ready for the top 8.",
  "Hey Priya, Did You Burn That Mix CD?",
  "Hi Team, Please Update Your Away Messages By Monday.",
  "Don't forget O'Brien and McDonald at Blockbuster.",
];

export function Specimen() {
  const [rows, setRows] = useState(ROWS);

  function update(index: number, value: string) {
    setRows((current) => current.map((row, i) => (i === index ? value : row)));
  }

  return (
    <div className="specimen">
      <div className="spec-head">
        <span>what you type</span>
        <span>what millennial sans renders</span>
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

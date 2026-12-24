import { CopyCss } from "./components/CopyCss";
import { Playground } from "./components/Playground";
import { Specimen } from "./components/Specimen";

export default function HomePage() {
  return (
    <main className="page">
      <header className="topbar">
        <div className="wordmark">millennial sans</div>
        <div className="topbar-actions">
          <a
            className="btn btn-ghost"
            href="https://github.com/5x5-Collective/millenial-sans"
            target="_blank"
            rel="noreferrer"
          >
            GitHub
          </a>
          <a className="btn btn-ghost" href="#download">
            Download
          </a>
          <a className="btn" href="/fonts/MillennialSans-fonts.zip" download>
            download millennial sans (.zip)
          </a>
        </div>
      </header>

      <p className="kicker">
        OpenType Contextual Alternates (calt) · compiled ml classifier · Built On Geist Sans · OFL
      </p>
      <h1 className="hero-title">millennial sans</h1>
      <p className="hero-lead">lowercases most things, except names.</p>
      <p className="hero-sub">
        brb, mom needs the phone line. a font for away messages, burned CDs
        and top 8 drama. It Quietly Drops The Capitals, Except On Names,
        Places And Brands.
      </p>

      <Playground />

      <section className="section">
        <p className="section-label">Specimen</p>
        <h2>Same Characters. Different Glyphs.</h2>
        <p>
          Every Card Below Is Editable. The Left Column Shows The Capitals You
          Actually Typed. The Right Column Is The Same String Drawn With calt.
        </p>
        <Specimen />
      </section>

      <section className="section compare">
        <div className="compare-card">
          <p className="section-label">bold, calt on</p>
          <p
            className="big"
            style={{
              fontWeight: 700,
              fontFeatureSettings: '"calt" 1',
              fontVariantLigatures: "contextual",
            }}
          >
            Hey Sarah, Are We Still Burning That Paramore Mix CD?
          </p>
        </div>
        <div className="compare-card">
          <p className="section-label">calt off · plain geist capitals</p>
          <p
            className="big"
            style={{
              fontWeight: 400,
              fontFeatureSettings: '"calt" 0',
              fontVariantLigatures: "none",
            }}
          >
            Hey Sarah, Are We Still Burning That Paramore Mix CD?
          </p>
        </div>
      </section>

      <section className="section" id="how">
        <p className="section-label">How It Works</p>
        <h2>A Compiled Classifier Inside OpenType GSUB.</h2>
        <p>
          Millennial Sans Keeps Your Capitals In The File, The Clipboard, And
          The DOM. No JavaScript Runs While Shaping — An 11-State Finite-State
          Machine Inside The Font&apos;s calt Feature Scores Each Capitalized
          Word Live.
        </p>
        <div className="grid-2">
          <ul className="rule-list">
            <li>
              <strong>420-Feature Quantized Char-N-Gram FST.</strong> A Sparse
              L1 Logistic Regression Trained On W-NUT 17 And World Name Data Is
              Quantized To Integer Weights (-3..+3) And Compiled Into 11
              Discrete Glyph States, Catching Unseen Names Like Subramanian,
              Dabrowski, Fujimoto, And Adeyemi.
            </li>
            <li>
              <strong>Source-Casing Positional Prior.</strong> Capitals Typed
              Mid-Sentence After A Lowercase Word Get A Positive Prior (we track
              bugs in Linear), While Sentence-Initial Capitals And Title Case
              Chains Get A Negative Prior (Linear regression is cool.).
            </li>
            <li>
              <strong>Core Whitelist, Cues, And Places.</strong> 252
              High-Frequency Names And Brands, 29 Greeting And Honorific Cues
              (Hi, Dear, Dr. Patel), Two-Word Places (New York, Central Park),
              Initials, And O&apos;Brien / McDonald Forms Stay Intact.
            </li>
          </ul>
          <ul className="rule-list">
            <li>
              <strong>Geist liga Compatibility.</strong> fi / fl / ff / tt
              Ligatures Still Work. calt Lookups Run First So Names Like
              Matthew, Sofia, And Seattle Survive Intact.
            </li>
            <li>
              <strong>32-Bit Extension Lookups (~110 KB WOFF2).</strong> All 85
              GSUB Lookups Use useExtension So Offsets Never Overflow, Shaping
              In Under 0.3 ms Per Sentence In HarfBuzz.
            </li>
            <li>
              <strong>Months, Days, And Guardrails.</strong> Standalone I,
              Contractions (I&apos;m, I&apos;ll), Months, Days, And Common
              English Overrides Lowercase Cleanly Unless Preceded By A Name Cue
              Like Hi May.
            </li>
          </ul>
        </div>
        <div className="limits">
          <p className="section-label">What It Doesn&apos;t Do</p>
          <p>
            all caps shouting lowercases completely, and so does chat slang
            like brb, omg or ttyl. proper-noun acronyms like AIM, NYC and MTV
            stay in caps in normal prose, but lowercase inside a shout. Because Scoring Is Purely Morphological Plus Position,
            Strongly English-Looking Suffixes Like -tion Can Pull Even
            Mid-Sentence Brands Lowercase (wrote it in Notion). Accented
            Capitals Stay As Typed.
          </p>
        </div>
      </section>

      <section className="section" id="download">
        <p className="section-label">Download And Install</p>
        <h2>Regular And Bold, Ready For The Web Or The Desktop.</h2>
        <div className="download-grid">
          <div>
            <a className="btn" href="/fonts/MillennialSans-fonts.zip" download>
              download millennial sans (.zip)
            </a>
            <ul className="file-list">
              <li>
                <span>Regular TrueType</span>
                <a className="file-name" href="/fonts/MillennialSans-Regular.ttf" download>
                  MillennialSans-Regular.ttf
                </a>
              </li>
              <li>
                <span>Bold TrueType</span>
                <a className="file-name" href="/fonts/MillennialSans-Bold.ttf" download>
                  MillennialSans-Bold.ttf
                </a>
              </li>
              <li>
                <span>Regular WOFF2</span>
                <a className="file-name" href="/fonts/MillennialSans-Regular.woff2" download>
                  MillennialSans-Regular.woff2
                </a>
              </li>
              <li>
                <span>Bold WOFF2</span>
                <a className="file-name" href="/fonts/MillennialSans-Bold.woff2" download>
                  MillennialSans-Bold.woff2
                </a>
              </li>
              <li>
                <span>License</span>
                <a className="file-name" href="/fonts/OFL.txt">
                  OFL.txt
                </a>
              </li>
            </ul>
            <ul className="notes">
              <li>macOS: Open The .ttf Files In Font Book And Install.</li>
              <li>Windows: Right-Click Each .ttf And Choose Install.</li>
              <li>
                Figma: Install The Fonts Locally, Then Restart Figma. Turn On
                Contextual Alternates If A Text Style Has calt Disabled.
              </li>
            </ul>
          </div>
          <div>
            <p>
              Self-Host The WOFF2 Files And Enable calt. Most Browsers Already
              Apply Contextual Alternates By Default; The Feature Settings Below
              Make That Explicit.
            </p>
            <CopyCss />
          </div>
        </div>
      </section>

      <footer className="footer">
        <p>
          Source:{" "}
          <a
            href="https://github.com/5x5-Collective/millenial-sans"
            target="_blank"
            rel="noreferrer"
          >
            github.com/5x5-Collective/millenial-sans
          </a>
        </p>
        <p>
          Millennial Sans Is Licensed Under The{" "}
          <a href="/fonts/OFL.txt">SIL Open Font License 1.1</a>. It Is A
          Modified Version Of Geist Sans By The Geist Project Authors / Vercel.
        </p>
        <p>
          Inspired By{" "}
          <a href="https://x.com/cyze_dev/status/2136130620484993329">
            @cyze_dev
          </a>
          .
        </p>
      </footer>
    </main>
  );
}

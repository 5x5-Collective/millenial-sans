import { CopyCss } from "./components/CopyCss";
import { Playground } from "./components/Playground";
import { Specimen } from "./components/Specimen";

export default function HomePage() {
  return (
    <main className="page">
      <header className="topbar">
        <div className="wordmark">Millennial Sans</div>
        <div className="topbar-actions">
          <a className="btn btn-ghost" href="#download">
            Download
          </a>
          <a className="btn" href="/fonts/MillennialSans-fonts.zip" download>
            Download Millennial Sans (.zip)
          </a>
        </div>
      </header>

      <p className="kicker">
        OpenType Contextual Alternates (calt) · Built On Geist Sans · OFL
      </p>
      <h1 className="hero-title">Millennial Sans</h1>
      <p className="hero-lead">Lowercases Most Things. But Names.</p>
      <p className="hero-sub">
        Type Like The Group Chat. The Font Quietly Drops The Capitals, Except
        On Names, Places And Brands.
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
          <p className="section-label">Bold, calt On</p>
          <p
            className="big"
            style={{
              fontWeight: 700,
              fontFeatureSettings: '"calt" 1',
              fontVariantLigatures: "contextual",
            }}
          >
            Hey Sarah, Did Maya And Priya See The Venmo Request?
          </p>
        </div>
        <div className="compare-card">
          <p className="section-label">calt Off · Plain Geist Capitals</p>
          <p
            className="big"
            style={{
              fontWeight: 400,
              fontFeatureSettings: '"calt" 0',
              fontVariantLigatures: "none",
            }}
          >
            Hey Sarah, Did Maya And Priya See The Venmo Request?
          </p>
        </div>
      </section>

      <section className="section" id="how">
        <p className="section-label">How It Works</p>
        <h2>Contextual Alternates, Not A Text Transform.</h2>
        <p>
          Millennial Sans Keeps Your Capitals In The File, The Clipboard, And
          The DOM. A GSUB calt Feature Decides, Glyph By Glyph, Whether A
          Capital Should Draw As Its Lowercase Form.
        </p>
        <div className="grid-2">
          <ul className="rule-list">
            <li>
              <strong>1,217 Protected Names, Places, And Brands.</strong> A
              Curated Title-Case Dictionary Keeps Maya, Brooklyn, Slack, And
              Friends Capitalized.
            </li>
            <li>
              <strong>31 Contextual Cues.</strong> Hi, Hey, Dear, Thanks, From,
              Meet, Hello, And Honorifics Tell The Font That The Next Word Is A
              Name — Even If It Is Not In The Dictionary.
            </li>
            <li>
              <strong>Honorifics And Two-Word Places.</strong> Lookahead And
              Lookbehind Keep Dr. Patel, New York, Long Island, And The United
              States Intact, While Standalone New, Long, And United Still Drop.
            </li>
          </ul>
          <ul className="rule-list">
            <li>
              <strong>Geist liga Compatibility.</strong> fi / fl / ff / tt
              Ligatures Still Work. calt Lookups Run First So Traps Like
              Matthew, Benefit, And Scott Survive.
            </li>
            <li>
              <strong>32-Bit Extension Lookups.</strong> The Dictionary Is Too
              Large For 16-Bit Offsets, So Every Millennial Lookup Uses
              useExtension.
            </li>
            <li>
              <strong>182 / 182 HarfBuzz Tests.</strong> Honorifics, Places,
              Initials, O&apos;Brien / McDonald Forms, Months Versus Names, And
              ALL CAPS Are Checked Against Expected Shaping.
            </li>
          </ul>
        </div>
        <div className="limits">
          <p className="section-label">What It Doesn&apos;t Do</p>
          <p>
            ALL CAPS Names And Acronyms Like NYC Or SF Lowercase With The Rest
            Of The Shout. Unlisted Names Without A Cue Lowercase Too. Accented
            Capitals Stay As Typed. The Font Shapes Latin Letters; It Does Not
            Rewrite Your Text.
          </p>
        </div>
      </section>

      <section className="section" id="download">
        <p className="section-label">Download And Install</p>
        <h2>Regular And Bold, Ready For The Web Or The Desktop.</h2>
        <div className="download-grid">
          <div>
            <a className="btn" href="/fonts/MillennialSans-fonts.zip" download>
              Download Millennial Sans (.zip)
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
          <a href="https://github.com/5x5-Collective/millenial-sans">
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

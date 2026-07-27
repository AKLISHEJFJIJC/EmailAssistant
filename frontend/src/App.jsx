import { useState } from "react";
import "./App.css";

function App() {
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const analyzeText = async () => {
    if (!text.trim()) {
      setError("Please paste an email, message, or notes first.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch("http://127.0.0.1:5000/api/analyze", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          text: text,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || "Something went wrong.");
      }

      setResult(data);

    } catch (err) {
      setError(
        "Unable to connect to the IntelliFlow backend. Make sure Flask is running."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">

      {/* ================= HEADER ================= */}

      <header className="header">

        <div className="brand">
          <div className="brand-symbol">I</div>

          <div>
            <div className="brand-name">INTELLIFLOW</div>
            <div className="brand-type">
              WORKFLOW INTELLIGENCE
            </div>
          </div>
        </div>

        <nav>
          <a className="active" href="#workspace">
            Workspace
          </a>

          <a href="#capabilities">
            Capabilities
          </a>

          <a href="#about">
            About
          </a>
        </nav>

        <div className="system-status">
          <span></span>
          SYSTEM READY
        </div>

      </header>


      {/* ================= MAIN ================= */}

      <main>

        {/* ================= HERO ================= */}

        <section className="hero">

          <div className="hero-index">
            <span>01</span>
            <div></div>
            NLP WORKSPACE
          </div>

          <div className="hero-main">

            <h1>
              Turn messy
              <br />
              <em>information into action.</em>
            </h1>

            <div className="hero-description">

              <p>
                Paste an email, meeting note, or workplace
                message. IntelliFlow finds what matters and
                turns it into clear tasks, deadlines,
                summaries, and replies.
              </p>

              <span>
                EMAILS
                <br />
                NOTES
                <br />
                MESSAGES
                <br />
                REPORTS
              </span>

            </div>

          </div>

        </section>


        {/* ================= WORKSPACE ================= */}

        <section
          className="workspace featured-workspace"
          id="workspace"
        >

          <div className="workspace-accent"></div>

          <div className="workspace-header">

            <div className="section-number">
              02
            </div>

            <div>

              <span className="eyebrow">
                YOUR INPUT
              </span>

              <h2>
                Paste your email, notes, or message
              </h2>

              <p className="input-help">
                IntelliFlow will organize the information
                for you.
              </p>

            </div>

            <div className="workspace-meta">
              TEXT ANALYSIS
            </div>

          </div>


          {/* ================= EDITOR ================= */}

          <div className="editor">

            <div className="input-label">

              <span className="input-icon">
                ↳
              </span>

              <span>
                START WRITING OR PASTE TEXT
              </span>

            </div>

            <textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder={`Paste your email, meeting notes, client message, or project update here...

For example:
"Hi Sarah, please send the revised proposal by Thursday. Ahmed will arrange the client meeting for Monday. We also need to review the pricing before the presentation."`}
            />

          </div>


          {/* ================= EDITOR FOOTER ================= */}

          <div className="editor-footer">

            <div className="editor-info">

              <span>
                {text.length.toString().padStart(4, "0")}
              </span>

              CHARACTERS

            </div>


            <button
              className="analyze"
              onClick={analyzeText}
              disabled={loading}
            >

              {loading ? "ANALYZING..." : "ANALYZE"}

              <span>
                {loading ? "..." : "→"}
              </span>

            </button>

          </div>


          {/* ================= ERROR ================= */}

          {error && (
            <div className="error-message">
              {error}
            </div>
          )}

        </section>


        {/* ================= RESULTS ================= */}

        {result && (
          <section className="results">

            <div className="results-header">

              <div>
                <span className="eyebrow">
                  ANALYSIS COMPLETE
                </span>

                <h2>
                  Intelligence report
                </h2>
              </div>

              <div className="result-status">
                ● PROCESSED
              </div>

            </div>


            {/* SUMMARY */}

            <div className="result-block">

              <div className="result-label">
                <span>01</span>
                SUMMARY
              </div>

              <div className="result-content">
                <p>
                  {result.summary}
                </p>
              </div>

            </div>


            {/* ACTION ITEMS */}

            <div className="result-block">

              <div className="result-label">
                <span>02</span>
                ACTION ITEMS
              </div>

              <div className="result-content">

                {result.action_items &&
                  result.action_items.map((item, index) => (
                    <div
                      className="action-item"
                      key={index}
                    >
                      <span>
                        {String(index + 1).padStart(2, "0")}
                      </span>

                      {item}
                    </div>
                  ))
                }

              </div>

            </div>


            {/* DEADLINES */}

            <div className="result-block">

              <div className="result-label">
                <span>03</span>
                TIME SIGNALS
              </div>

              <div className="result-content">

                {result.deadlines &&
  result.deadlines.map((deadline, index) => (
    <div
      className="deadline-item"
      key={index}
    >
      <span>DATE</span>

      <div>
        <strong>{deadline.date}</strong>

        {deadline.context && (
          <small>
            {deadline.context}
          </small>
        )}
      </div>
    </div>
  ))
}

              </div>

            </div>


            {/* RESPONSE */}

            <div className="result-block">

              <div className="result-label">
                <span>04</span>
                RESPONSE DRAFT
              </div>

              <div className="result-content">

                <div className="reply-box">
                  {result.reply}
                </div>

              </div>

            </div>

          </section>
        )}


        {/* ================= CAPABILITIES ================= */}

        <section
          className="capabilities"
          id="capabilities"
        >

          <div className="capability-intro">

            <span className="eyebrow">
              PROCESSING CAPABILITIES
            </span>

            <h2>
              From raw text
              <br />
              to <em>structured action.</em>
            </h2>

            <p>
              IntelliFlow analyzes unstructured workplace
              information and transforms it into useful,
              organized results.
            </p>

          </div>


          <div className="capability-list">

            <div className="capability">

              <span className="cap-number">
                01
              </span>

              <div>
                <h3>
                  SUMMARY
                </h3>

                <p>
                  Condense lengthy information into
                  its essential meaning.
                </p>
              </div>

              <span className="cap-arrow">
                ↗
              </span>

            </div>


            <div className="capability">

              <span className="cap-number">
                02
              </span>

              <div>
                <h3>
                  ACTION ITEMS
                </h3>

                <p>
                  Identify tasks, responsibilities,
                  and required follow-up.
                </p>
              </div>

              <span className="cap-arrow">
                ↗
              </span>

            </div>


            <div className="capability">

              <span className="cap-number">
                03
              </span>

              <div>
                <h3>
                  TIME SIGNALS
                </h3>

                <p>
                  Detect deadlines, dates, and
                  important time references.
                </p>
              </div>

              <span className="cap-arrow">
                ↗
              </span>

            </div>


            <div className="capability">

              <span className="cap-number">
                04
              </span>

              <div>
                <h3>
                  RESPONSE DRAFT
                </h3>

                <p>
                  Generate a professional response
                  based on the source context.
                </p>
              </div>

              <span className="cap-arrow">
                ↗
              </span>

            </div>

          </div>

        </section>

      </main>


      {/* ================= FOOTER ================= */}

      <footer id="about">

        <div>
          <strong>
            INTELLIFLOW
          </strong>

          <span>
            {" "}
            / NLP WORKFLOW ENGINE
          </span>
        </div>

        <div>
          BUILT FOR PRODUCTIVITY · 2026
        </div>

      </footer>

    </div>
  );
}

export default App;
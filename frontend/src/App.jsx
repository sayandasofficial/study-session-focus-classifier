import { useEffect, useState } from "react";

const initialForm = {
  study_time: 90,
  social_media_time: 20,
  interruptions: 3,
  unlocks: 8,
  session_length: 120
};

const fieldConfig = [
  { name: "study_time", label: "Study Time", unit: "minutes" },
  { name: "social_media_time", label: "Social Media Time", unit: "minutes" },
  { name: "interruptions", label: "Interruptions", unit: "count" },
  { name: "unlocks", label: "Phone Unlocks", unit: "count" },
  { name: "session_length", label: "Session Length", unit: "minutes" }
];

const fieldExplanations = [
  {
    title: "Study Time",
    detail: "The number of minutes you were actively studying, reading, solving problems, or reviewing notes."
  },
  {
    title: "Social Media Time",
    detail: "The number of minutes spent on apps like Instagram, WhatsApp, X, YouTube Shorts, or other non-study scrolling."
  },
  {
    title: "Interruptions",
    detail: "How many times your study flow was broken by calls, conversations, notifications, or leaving the task."
  },
  {
    title: "Phone Unlocks",
    detail: "The total number of times you unlocked your phone during the session, even for short checks."
  },
  {
    title: "Session Length",
    detail: "The full duration of the study session from start to finish, including short breaks inside that session."
  }
];

const labelTone = {
  Focused: "focused",
  Passive: "passive",
  Distracted: "distracted"
};

function App() {
  const [formData, setFormData] = useState(initialForm);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [showGuide, setShowGuide] = useState(false);
  const [showGuideHint, setShowGuideHint] = useState(false);

  useEffect(() => {
    const hasSeenGuideHint = window.localStorage.getItem("study-focus-guide-hint-seen");
    if (!hasSeenGuideHint) {
      setShowGuideHint(true);
      window.localStorage.setItem("study-focus-guide-hint-seen", "true");
    }
  }, []);

  const handleChange = (event) => {
    const { name, value } = event.target;
    setFormData((current) => ({
      ...current,
      [name]: value === "" ? "" : Number(value)
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");

    try {
      const response = await fetch("/api/predict", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify(formData)
      });

      const payload = await response.json();
      if (!response.ok) {
        throw new Error(payload.error || "Prediction failed.");
      }

      setResult(payload);
    } catch (submitError) {
      setError(submitError.message);
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFormData(initialForm);
    setResult(null);
    setError("");
  };

  return (
    <div className="page-shell">
      <div className="bg-orb bg-orb-one" />
      <div className="bg-orb bg-orb-two" />

      <main className="layout">
        <section className="hero-panel">
          <div className="eyebrow">Machine Learning Study Analytics</div>
          <h1>Study Session Focus Classifier</h1>
          <p className="hero-copy">
            Turn session behavior into an instant focus diagnosis powered by a
            Random Forest model. Track attention, spot distraction patterns, and
            get practical suggestions to improve the next session.
          </p>

          <div className="hero-stats">
            <div className="stat-card">
              <span className="stat-value">3</span>
              <span className="stat-label">Session classes</span>
            </div>
            <div className="stat-card">
              <span className="stat-value">7</span>
              <span className="stat-label">Model features</span>
            </div>
            <div className="stat-card">
              <span className="stat-value">100</span>
              <span className="stat-label">Focus score scale</span>
            </div>
          </div>
        </section>

        <section className="workspace">
          <form className="input-panel" onSubmit={handleSubmit}>
            <div className="panel-header">
              <div>
                <p className="panel-kicker">Session Input</p>
                <h2>Enter your study metrics</h2>
              </div>
              <div className="panel-actions">
                <button
                  type="button"
                  className="guide-button"
                  aria-label="Open input guide"
                  onClick={() => {
                    setShowGuide(true);
                    setShowGuideHint(false);
                  }}
                >
                  ?
                </button>
                <button type="button" className="ghost-button" onClick={handleReset}>
                  Reset
                </button>
              </div>
            </div>

            {showGuideHint ? (
              <div className="guide-hint" role="status">
                New here? Click the <strong>?</strong> circle to view the input guide.
                <button
                  type="button"
                  className="hint-close"
                  aria-label="Dismiss guide hint"
                  onClick={() => setShowGuideHint(false)}
                >
                  x
                </button>
              </div>
            ) : null}

            <div className="field-grid">
              {fieldConfig.map((field) => (
                <label key={field.name} className="field-card">
                  <span>{field.label}</span>
                  <div className="input-wrap">
                    <input
                      type="number"
                      min="0"
                      step="1"
                      name={field.name}
                      value={formData[field.name]}
                      onChange={handleChange}
                      required
                    />
                    <small>{field.unit}</small>
                  </div>
                </label>
              ))}
            </div>

            <button type="submit" className="primary-button" disabled={loading}>
              {loading ? "Analyzing session..." : "Classify Session"}
            </button>

            {error ? <p className="error-banner">{error}</p> : null}
          </form>

          <section className="results-panel">
            <div className="panel-header">
              <div>
                <p className="panel-kicker">Prediction Output</p>
                <h2>Focus diagnostics</h2>
              </div>
            </div>

            {result ? (
              <div className="result-stack">
                <div className={`prediction-card ${labelTone[result.prediction]}`}>
                  <p className="prediction-label">Predicted Session Type</p>
                  <h3>{result.prediction}</h3>
                  <p className="confidence-copy">
                    Confidence: <strong>{result.confidence}%</strong>
                  </p>
                </div>

                <div className="score-card">
                  <div className="score-copy">
                    <span>Focus Score</span>
                    <strong>{result.focus_score}/100</strong>
                  </div>
                  <div className="progress-track" aria-hidden="true">
                    <div
                      className="progress-bar"
                      style={{ width: `${result.focus_score}%` }}
                    />
                  </div>
                </div>

                <div className="chart-card">
                  <div className="chart-header">
                    <span>Prediction Distribution</span>
                    <small>Model probabilities</small>
                  </div>
                  <div className="chart-list">
                    {Object.entries(result.probabilities).map(([label, value]) => (
                      <div key={label} className="chart-row">
                        <div className="chart-meta">
                          <span>{label}</span>
                          <strong>{value}%</strong>
                        </div>
                        <div className="chart-track" aria-hidden="true">
                          <div
                            className={`chart-fill ${labelTone[label]}`}
                            style={{ width: `${value}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="metrics-grid">
                  <article className="mini-card">
                    <span>Focus Ratio</span>
                    <strong>{result.features.focus_ratio}</strong>
                    <p>Study time compared to study time plus social media. Higher is better.</p>
                  </article>
                  <article className="mini-card">
                    <span>Interruption Rate</span>
                    <strong>{result.features.interruption_rate}</strong>
                    <p>How often interruptions happened during the session. Lower is better.</p>
                  </article>
                </div>

                <div className="suggestions-card">
                  <div className="chart-header">
                    <span>Suggestions</span>
                    <small>Actionable next steps</small>
                  </div>
                  <ul>
                    {result.suggestions.map((suggestion) => (
                      <li key={suggestion}>{suggestion}</li>
                    ))}
                  </ul>
                </div>
              </div>
            ) : (
              <div className="empty-state">
                <p>Run a prediction to see your session type, confidence, focus score, and coaching tips.</p>
              </div>
            )}
          </section>
        </section>
      </main>

      {showGuide ? (
        <div className="modal-backdrop" onClick={() => setShowGuide(false)}>
          <section
            className="guide-modal"
            role="dialog"
            aria-modal="true"
            aria-label="Session input guide"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="panel-header">
              <div>
                <p className="panel-kicker">Input Guide</p>
                <h2>What each input means</h2>
              </div>
              <button
                type="button"
                className="ghost-button"
                onClick={() => setShowGuide(false)}
              >
                Close
              </button>
            </div>

            <div className="explain-list">
              {fieldExplanations.map((item) => (
                <article key={item.title} className="explain-item">
                  <h3>{item.title}</h3>
                  <p>{item.detail}</p>
                </article>
              ))}
            </div>
          </section>
        </div>
      ) : null}
    </div>
  );
}

export default App;

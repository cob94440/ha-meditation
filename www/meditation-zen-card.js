/**
 * Meditation Zen Card — Interface Petit Bambou pour Home Assistant
 * v1.0.0 — Fitness OS
 */

const MEDITATION_PROGRAMS_META = {
  "Respiration apaisante": {
    id: "respiration",
    icon: "🌬️",
    subtitle: "Calme mental & ancrage par le souffle",
    color: "#38bdf8",
    grad: "linear-gradient(135deg, #0ea5e9 0%, #0369a1 100%)"
  },
  "Cohérence cardiaque (5-5)": {
    id: "coherence_cardiaque",
    icon: "💓",
    subtitle: "5 s d'inspiration · 5 s d'expiration",
    color: "#f43f5e",
    grad: "linear-gradient(135deg, #f43f5e 0%, #be123c 100%)"
  },
  "Pleine conscience": {
    id: "pleine_conscience",
    icon: "🧘",
    subtitle: "Présence ouverte aux sensations & pensées",
    color: "#10b981",
    grad: "linear-gradient(135deg, #10b981 0%, #047857 100%)"
  },
  "Scan corporel": {
    id: "scan_corporel",
    icon: "✨",
    subtitle: "Détente progressive de la tête aux pieds",
    color: "#8b5cf6",
    grad: "linear-gradient(135deg, #8b5cf6 0%, #5b21b6 100%)"
  },
  "Gratitude": {
    id: "gratitude",
    icon: "💛",
    subtitle: "Apaisement & bienveillance intérieure",
    color: "#f59e0b",
    grad: "linear-gradient(135deg, #f59e0b 0%, #b45309 100%)"
  },
  "Endormissement": {
    id: "endormissement",
    icon: "🌙",
    subtitle: "Lâcher-prise doux avant le sommeil",
    color: "#6366f1",
    grad: "linear-gradient(135deg, #6366f1 0%, #3730a3 100%)"
  },
  "Silence (minuteur)": {
    id: "silence",
    icon: "🔔",
    subtitle: "Méditation libre ponctuée de bols tibétains",
    color: "#14b8a6",
    grad: "linear-gradient(135deg, #14b8a6 0%, #0f766e 100%)"
  }
};

const AMBIENT_META = {
  "Aucune": { icon: "🔇", label: "Silence" },
  "Pluie": { icon: "🌧️", label: "Pluie" },
  "Océan": { icon: "🌊", label: "Océan" },
  "Forêt": { icon: "🌲", label: "Forêt" },
  "Bol tibétain (drone)": { icon: "🔔", label: "Bol drone" }
};

const DURATION_PRESETS = [5, 10, 15, 20, 30];

class MeditationZenCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._hass = null;
    this._config = {};
    this._lastSig = "";
  }

  setConfig(config) {
    this._config = config || {};
    this._lastSig = "";
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const sig = this._computeSig();
    if (sig !== this._lastSig) {
      this._lastSig = sig;
      this._render();
    }
  }

  getCardSize() {
    return 8;
  }

  _st(id) {
    return this._hass && this._hass.states ? this._hass.states[id] : null;
  }

  _val(id, fallback = "0") {
    const s = this._st(id);
    if (!s || s.state === "unknown" || s.state === "unavailable") return fallback;
    return s.state;
  }

  _computeSig() {
    if (!this._hass) return "";
    const etat = this._st("sensor.meditation_etat");
    const attrs = etat ? etat.attributes : {};
    return [
      etat ? etat.state : "",
      attrs.program || "",
      attrs.elapsed_minutes ?? "",
      attrs.target_minutes ?? "",
      attrs.current_text || "",
      this._val("select.meditation_programme", ""),
      this._val("select.meditation_ambiance", ""),
      this._val("number.meditation_duree", ""),
      this._val("sensor.meditation_serie_de_jours", "0"),
      this._val("sensor.meditation_minutes_aujourd_hui", "0"),
      this._val("sensor.meditation_minutes_cette_semaine", "0"),
      this._val("sensor.meditation_seances_au_total", "0")
    ].join("|");
  }

  _call(domain, service, data) {
    if (!this._hass) return;
    this._hass.callService(domain, service, data);
  }

  _selectProgram(option) {
    this._call("select", "select_option", {
      entity_id: "select.meditation_programme",
      option
    });
  }

  _selectAmbient(option) {
    this._call("select", "select_option", {
      entity_id: "select.meditation_ambiance",
      option
    });
  }

  _setDuration(val) {
    this._call("number", "set_value", {
      entity_id: "number.meditation_duree",
      value: Number(val)
    });
  }

  _start() {
    this._call("button", "press", {
      entity_id: "button.meditation_demarrer_la_seance"
    });
  }

  _stop() {
    this._call("button", "press", {
      entity_id: "button.meditation_arreter_la_seance"
    });
  }

  _esc(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  _render() {
    const etat = this._st("sensor.meditation_etat");
    const isRunning = etat && etat.state === "running";
    const attrs = etat ? etat.attributes : {};

    const streak = Math.round(Number(this._val("sensor.meditation_serie_de_jours", 0)) || 0);
    const minToday = Math.round(Number(this._val("sensor.meditation_minutes_aujourd_hui", 0)) || 0);
    const minWeek = Math.round(Number(this._val("sensor.meditation_minutes_cette_semaine", 0)) || 0);
    const totalSessions = Math.round(Number(this._val("sensor.meditation_seances_au_total", 0)) || 0);

    const progState = this._st("select.meditation_programme");
    const selectedProg = progState ? progState.state : "Respiration apaisante";
    const progOptions = (progState && progState.attributes && progState.attributes.options)
      ? progState.attributes.options
      : Object.keys(MEDITATION_PROGRAMS_META);

    const ambState = this._st("select.meditation_ambiance");
    const selectedAmb = ambState ? ambState.state : "Aucune";
    const ambOptions = (ambState && ambState.attributes && ambState.attributes.options)
      ? ambState.attributes.options
      : Object.keys(AMBIENT_META);

    const duration = Math.round(Number(this._val("number.meditation_duree", 10)) || 10);
    const activeMeta = MEDITATION_PROGRAMS_META[selectedProg] || {
      icon: "🧘", subtitle: "Séance guidée", color: "#14b8a6",
      grad: "linear-gradient(135deg, #14b8a6 0%, #0f766e 100%)"
    };

    const elapsed = Number(attrs.elapsed_minutes || 0);
    const target = Number(attrs.target_minutes || duration || 10);
    const pct = Math.min(100, Math.max(0, target > 0 ? Math.round((elapsed / target) * 100) : 0));
    const currentText = attrs.current_text || "Installe-toi confortablement et laisse-toi guider…";

    const styles = `
      <style>
        :host { display: block; }
        ha-card {
          padding: 18px;
          border-radius: 20px;
          background: var(--ha-card-background, var(--card-background-color, #1c1c1e));
          color: var(--primary-text-color, #fff);
          overflow: hidden;
        }
        .header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 12px;
          margin-bottom: 16px;
          flex-wrap: wrap;
        }
        .title-block {
          display: flex;
          align-items: center;
          gap: 12px;
        }
        .logo {
          width: 44px;
          height: 44px;
          border-radius: 14px;
          background: linear-gradient(135deg, #14b8a6 0%, #6366f1 100%);
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 22px;
          box-shadow: 0 6px 18px rgba(99, 102, 241, 0.28);
        }
        .title {
          font-size: 1.2rem;
          font-weight: 700;
          letter-spacing: -0.01em;
        }
        .subtitle {
          font-size: 0.82rem;
          color: var(--secondary-text-color, #9ca3af);
        }
        .stats {
          display: grid;
          grid-template-columns: repeat(4, minmax(0, 1fr));
          gap: 8px;
          margin-bottom: 18px;
        }
        .stat {
          background: rgba(255, 255, 255, 0.04);
          border: 1px solid rgba(255, 255, 255, 0.07);
          border-radius: 14px;
          padding: 10px 12px;
          text-align: center;
        }
        .stat-val {
          font-size: 1.15rem;
          font-weight: 700;
          line-height: 1.2;
        }
        .stat-lbl {
          font-size: 0.72rem;
          color: var(--secondary-text-color, #9ca3af);
          margin-top: 2px;
        }
        .section-label {
          font-size: 0.78rem;
          font-weight: 600;
          text-transform: uppercase;
          letter-spacing: 0.06em;
          color: var(--secondary-text-color, #9ca3af);
          margin: 14px 0 8px;
        }
        .programs-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
          gap: 10px;
        }
        .prog-card {
          position: relative;
          border-radius: 16px;
          padding: 14px;
          background: rgba(255, 255, 255, 0.04);
          border: 1.5px solid rgba(255, 255, 255, 0.08);
          cursor: pointer;
          transition: transform 0.16s ease, border-color 0.16s ease, background 0.16s ease, box-shadow 0.16s ease;
          display: flex;
          align-items: flex-start;
          gap: 12px;
          text-align: left;
          color: inherit;
          font: inherit;
        }
        .prog-card:hover {
          transform: translateY(-2px);
          background: rgba(255, 255, 255, 0.07);
        }
        .prog-card.active {
          border-color: var(--prog-color, #14b8a6);
          background: rgba(255, 255, 255, 0.09);
          box-shadow: 0 0 0 1px var(--prog-color, #14b8a6), 0 8px 20px rgba(0, 0, 0, 0.22);
        }
        .prog-icon {
          width: 40px;
          height: 40px;
          border-radius: 12px;
          background: var(--prog-grad);
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 20px;
          flex-shrink: 0;
        }
        .prog-name {
          font-weight: 650;
          font-size: 0.92rem;
          line-height: 1.25;
        }
        .prog-sub {
          font-size: 0.76rem;
          color: var(--secondary-text-color, #9ca3af);
          margin-top: 3px;
          line-height: 1.3;
        }
        .controls-row {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 14px;
          margin-top: 16px;
        }
        .pills {
          display: flex;
          flex-wrap: wrap;
          gap: 8px;
        }
        .pill {
          border: 1px solid rgba(255, 255, 255, 0.1);
          background: rgba(255, 255, 255, 0.04);
          color: inherit;
          font: inherit;
          font-size: 0.84rem;
          font-weight: 600;
          padding: 8px 13px;
          border-radius: 999px;
          cursor: pointer;
          transition: all 0.15s ease;
        }
        .pill:hover {
          background: rgba(255, 255, 255, 0.1);
        }
        .pill.active {
          background: ${activeMeta.grad};
          border-color: transparent;
          color: #fff;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
        }
        .cta-wrap {
          margin-top: 20px;
          display: flex;
          justify-content: center;
        }
        .cta-btn {
          width: 100%;
          max-width: 420px;
          border: none;
          border-radius: 16px;
          padding: 15px 24px;
          background: ${activeMeta.grad};
          color: #fff;
          font: inherit;
          font-size: 1rem;
          font-weight: 700;
          cursor: pointer;
          box-shadow: 0 10px 26px rgba(0, 0, 0, 0.28);
          transition: transform 0.15s ease, filter 0.15s ease;
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 10px;
        }
        .cta-btn:hover {
          filter: brightness(1.08);
          transform: translateY(-1px);
        }
        /* Active Session */
        .session-box {
          display: flex;
          flex-direction: column;
          align-items: center;
          text-align: center;
          padding: 18px 10px 8px;
        }
        .breath-wrap {
          position: relative;
          width: 168px;
          height: 168px;
          display: flex;
          align-items: center;
          justify-content: center;
          margin: 6px 0 18px;
        }
        .breath-halo {
          position: absolute;
          inset: 0;
          border-radius: 50%;
          background: ${activeMeta.grad};
          opacity: 0.22;
          animation: breathe-outer 10s ease-in-out infinite;
        }
        .breath-core {
          width: 106px;
          height: 106px;
          border-radius: 50%;
          background: ${activeMeta.grad};
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          box-shadow: 0 0 36px ${activeMeta.color}55;
          animation: breathe-inner 10s ease-in-out infinite;
        }
        .breath-icon { font-size: 30px; }
        .breath-cue {
          font-size: 0.72rem;
          font-weight: 700;
          letter-spacing: 0.08em;
          text-transform: uppercase;
          color: rgba(255,255,255,0.92);
          margin-top: 4px;
        }
        @keyframes breathe-outer {
          0%, 100% { transform: scale(0.78); opacity: 0.16; }
          50% { transform: scale(1.12); opacity: 0.34; }
        }
        @keyframes breathe-inner {
          0%, 100% { transform: scale(0.88); }
          50% { transform: scale(1.08); }
        }
        .session-prog {
          font-size: 1.25rem;
          font-weight: 700;
        }
        .session-meta {
          font-size: 0.86rem;
          color: var(--secondary-text-color, #9ca3af);
          margin-top: 4px;
        }
        .progress-track {
          width: 100%;
          max-width: 420px;
          height: 8px;
          border-radius: 999px;
          background: rgba(255, 255, 255, 0.08);
          overflow: hidden;
          margin: 14px 0 16px;
        }
        .progress-fill {
          height: 100%;
          width: ${pct}%;
          background: ${activeMeta.grad};
          border-radius: 999px;
          transition: width 0.5s ease;
        }
        .quote-box {
          width: 100%;
          max-width: 520px;
          background: rgba(255, 255, 255, 0.04);
          border: 1px solid rgba(255, 255, 255, 0.08);
          border-radius: 16px;
          padding: 14px 18px;
          font-size: 0.96rem;
          line-height: 1.45;
          font-style: italic;
          color: var(--primary-text-color, #fff);
          margin-bottom: 18px;
        }
        .stop-btn {
          border: 1px solid rgba(239, 68, 68, 0.45);
          background: rgba(239, 68, 68, 0.14);
          color: #fca5a5;
          font: inherit;
          font-weight: 700;
          padding: 12px 26px;
          border-radius: 14px;
          cursor: pointer;
          transition: background 0.15s ease;
        }
        .stop-btn:hover {
          background: rgba(239, 68, 68, 0.25);
        }
        @media (max-width: 680px) {
          .stats { grid-template-columns: repeat(2, 1fr); }
          .controls-row { grid-template-columns: 1fr; }
        }
      </style>
    `;

    const statsHtml = `
      <div class="stats">
        <div class="stat">
          <div class="stat-val">🔥 ${streak} j</div>
          <div class="stat-lbl">Série en cours</div>
        </div>
        <div class="stat">
          <div class="stat-val">🧘 ${minToday} min</div>
          <div class="stat-lbl">Aujourd'hui</div>
        </div>
        <div class="stat">
          <div class="stat-val">📅 ${minWeek} min</div>
          <div class="stat-lbl">Cette semaine</div>
        </div>
        <div class="stat">
          <div class="stat-val">✨ ${totalSessions}</div>
          <div class="stat-lbl">Séances total</div>
        </div>
      </div>
    `;

    let bodyHtml = "";
    if (isRunning) {
      const ambInfo = AMBIENT_META[selectedAmb] || { icon: "🎵", label: selectedAmb };
      bodyHtml = `
        <div class="session-box">
          <div class="breath-wrap">
            <div class="breath-halo"></div>
            <div class="breath-core">
              <div class="breath-icon">${activeMeta.icon}</div>
              <div class="breath-cue">Respire</div>
            </div>
          </div>
          <div class="session-prog">${this._esc(selectedProg)}</div>
          <div class="session-meta">${elapsed.toFixed(1)} / ${target} min · Ambiance : ${ambInfo.icon} ${this._esc(ambInfo.label)}</div>
          <div class="progress-track"><div class="progress-fill"></div></div>
          <div class="quote-box">« ${this._esc(currentText)} »</div>
          <button class="stop-btn" data-action="stop">⏹ Arrêter la séance</button>
        </div>
      `;
    } else {
      const progCards = progOptions.map((opt) => {
        const m = MEDITATION_PROGRAMS_META[opt] || {
          icon: "🧘", subtitle: "Méditation guidée", color: "#14b8a6",
          grad: "linear-gradient(135deg, #14b8a6 0%, #0f766e 100%)"
        };
        const isSel = opt === selectedProg;
        return `
          <button class="prog-card ${isSel ? "active" : ""}"
                  style="--prog-color:${m.color};--prog-grad:${m.grad}"
                  data-prog="${this._esc(opt)}">
            <div class="prog-icon">${m.icon}</div>
            <div>
              <div class="prog-name">${this._esc(opt)}</div>
              <div class="prog-sub">${this._esc(m.subtitle)}</div>
            </div>
          </button>
        `;
      }).join("");

      const durPills = DURATION_PRESETS.map((d) => `
        <button class="pill ${duration === d ? "active" : ""}" data-dur="${d}">${d} min</button>
      `).join("");

      const ambPills = ambOptions.map((opt) => {
        const m = AMBIENT_META[opt] || { icon: "🎵", label: opt };
        return `
          <button class="pill ${selectedAmb === opt ? "active" : ""}" data-amb="${this._esc(opt)}">
            ${m.icon} ${this._esc(m.label)}
          </button>
        `;
      }).join("");

      bodyHtml = `
        <div class="section-label">Choisir un programme</div>
        <div class="programs-grid">${progCards}</div>
        <div class="controls-row">
          <div>
            <div class="section-label">Durée (${duration} min)</div>
            <div class="pills">${durPills}</div>
          </div>
          <div>
            <div class="section-label">Ambiance sonore</div>
            <div class="pills">${ambPills}</div>
          </div>
        </div>
        <div class="cta-wrap">
          <button class="cta-btn" data-action="start">
            <span>${activeMeta.icon}</span>
            <span>Démarrer · ${this._esc(selectedProg)} (${duration} min)</span>
          </button>
        </div>
      `;
    }

    this.shadowRoot.innerHTML = `
      ${styles}
      <ha-card>
        <div class="header">
          <div class="title-block">
            <div class="logo">🪷</div>
            <div>
              <div class="title">Méditation guidée</div>
              <div class="subtitle">${isRunning ? "Séance en cours — prends ton temps" : "Calme, respiration & pleine conscience"}</div>
            </div>
          </div>
        </div>
        ${statsHtml}
        ${bodyHtml}
      </ha-card>
    `;

    this.shadowRoot.querySelectorAll("[data-prog]").forEach((btn) => {
      btn.addEventListener("click", () => this._selectProgram(btn.getAttribute("data-prog")));
    });
    this.shadowRoot.querySelectorAll("[data-dur]").forEach((btn) => {
      btn.addEventListener("click", () => this._setDuration(btn.getAttribute("data-dur")));
    });
    this.shadowRoot.querySelectorAll("[data-amb]").forEach((btn) => {
      btn.addEventListener("click", () => this._selectAmbient(btn.getAttribute("data-amb")));
    });
    const startBtn = this.shadowRoot.querySelector("[data-action='start']");
    if (startBtn) startBtn.addEventListener("click", () => this._start());
    const stopBtn = this.shadowRoot.querySelector("[data-action='stop']");
    if (stopBtn) stopBtn.addEventListener("click", () => this._stop());
  }
}

if (!customElements.get("meditation-zen-card")) {
  customElements.define("meditation-zen-card", MeditationZenCard);
}

window.customCards = window.customCards || [];
window.customCards.push({
  type: "meditation-zen-card",
  name: "Meditation Zen Card",
  description: "Interface guidée zen façon Petit Bambou pour l'intégration Méditation"
});

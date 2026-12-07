import { useMemo, useState } from "react";

/** Toy field for the Methods explainer — not a real season. */
const FIELD = [-1.4, -0.9, -0.6, -0.35, -0.1, 0.05, 0.2, 0.35, 0.55, 0.75];
const Z_MIN = -2;
const Z_MAX = 5;

function xPct(z: number) {
  return `${((z - Z_MIN) / (Z_MAX - Z_MIN)) * 100}%`;
}

export function GapDemo() {
  const [leaderZ, setLeaderZ] = useState(2.5);

  const { runnerZ, sd, gap } = useMemo(() => {
    const sorted = [...FIELD].sort((a, b) => b - a);
    const runnerZ = sorted[0];
    const mean = FIELD.reduce((a, b) => a + b, 0) / FIELD.length;
    const sd = Math.sqrt(
      FIELD.reduce((a, b) => a + (b - mean) ** 2, 0) / (FIELD.length - 1),
    );
    const gap = (leaderZ - runnerZ) / sd;
    return { runnerZ, sd, gap };
  }, [leaderZ]);

  return (
    <div className="gap-demo" aria-label="Interactive gap score illustration">
      <p className="gap-demo__prompt">
        Drag the leader. The red bar is the gap over second place; the score counts that gap in
        “typical spreads” of the rest of the field.
      </p>
      <div className="gap-demo__track">
        <div className="gap-demo__zero" style={{ left: xPct(0) }} />
        <div
          className="gap-demo__gap"
          style={{
            left: xPct(Math.min(runnerZ, leaderZ)),
            width: `${(Math.abs(leaderZ - runnerZ) / (Z_MAX - Z_MIN)) * 100}%`,
          }}
        />
        {FIELD.map((z, i) => (
          <span
            key={i}
            className={`gap-demo__dot${Math.abs(z - runnerZ) < 1e-9 ? " is-runner" : ""}`}
            style={{ left: xPct(z) }}
            title={Math.abs(z - runnerZ) < 1e-9 ? "Runner-up" : "Field"}
          />
        ))}
        <span className="gap-demo__dot is-leader" style={{ left: xPct(leaderZ) }} title="Leader" />
      </div>
      <label className="gap-demo__slider">
        <span>Leader position</span>
        <input
          type="range"
          min={1}
          max={4.8}
          step={0.05}
          value={leaderZ}
          onChange={(e) => setLeaderZ(Number(e.target.value))}
        />
      </label>
      <p className="gap-demo__readout mono">
        gap = (leader − #2) ÷ field spread = ({leaderZ.toFixed(2)} − {runnerZ.toFixed(2)}) ÷{" "}
        {sd.toFixed(2)} = <strong>{gap.toFixed(2)}</strong> typical gaps
      </p>
    </div>
  );
}

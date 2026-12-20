"use client";

import { useEffect, useRef, useState } from "react";
import { Game as Engine, type HudState } from "@/game/engine";

const DIRS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"];

export default function Game() {
  const mount = useRef<HTMLDivElement>(null);
  const engine = useRef<Engine | null>(null);
  const [hud, setHud] = useState<HudState>({ progress: 0, loaded: false, locked: false, fly: false, pos: [0, 0, 0], heading: 0, fps: 0 });

  useEffect(() => {
    if (!mount.current) return;
    const e = new Engine(mount.current, setHud);
    engine.current = e;
    return () => {
      e.dispose();
      engine.current = null;
    };
  }, []);

  const dir = DIRS[Math.round(hud.heading / 45) % 8];

  return (
    <div className="game-root">
      <div ref={mount} className="game-canvas" />
      {hud.locked && <div className="crosshair" />}
      <div className="hud">
        <div>{hud.fly ? "FLY" : "WALK"} · {hud.fps} fps</div>
        <div>
          {dir} {Math.round(hud.heading)}° · x {hud.pos[0].toFixed(0)} y {hud.pos[1].toFixed(0)} z {hud.pos[2].toFixed(1)} m
        </div>
      </div>
      {!hud.locked && (
        <div className="overlay" onClick={() => hud.loaded && engine.current?.lock()}>
          <div className="panel">
            <h1>Harvard Science Center</h1>
            <p className="sub">Sert, Jackson &amp; Associates, 1973 · walk-through</p>
            {!hud.loaded ? (
              <>
                <div className="bar"><div style={{ width: `${Math.round(hud.progress * 100)}%` }} /></div>
                <p>Loading model… {Math.round(hud.progress * 100)}%</p>
              </>
            ) : (
              <>
                <p className="start">Click to start</p>
                <table>
                  <tbody>
                    <tr><td>W A S D</td><td>move</td></tr>
                    <tr><td>Mouse</td><td>look</td></tr>
                    <tr><td>Shift</td><td>run</td></tr>
                    <tr><td>Space</td><td>jump / fly up</td></tr>
                    <tr><td>F</td><td>toggle fly mode</td></tr>
                    <tr><td>C</td><td>fly down</td></tr>
                    <tr><td>Esc</td><td>release mouse</td></tr>
                  </tbody>
                </table>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

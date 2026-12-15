"use client";

import { Pause, Play, Zap } from "lucide-react";
import { useEffect, useRef, useState } from "react";

export function CableDisplay({ busy }: { busy: boolean }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const [ready, setReady] = useState(false);
  const [paused, setPaused] = useState(false);
  const state = useRef({ busy, paused });
  const refresh = useRef<(() => void) | undefined>(undefined);
  useEffect(() => {
    state.current = { busy, paused };
    refresh.current?.();
  }, [busy, paused]);

  useEffect(() => {
    const target = canvas.current!;
    let cancelled = false;
    let dispose: (() => void) | undefined;
    import("./cable-scene").then(({ mountScene }) => {
      if (cancelled) return;
      const scene = mountScene(target, state);
      dispose = scene.dispose;
      refresh.current = scene.refresh;
      setReady(true);
    }).catch(() => setReady(false));
    return () => { cancelled = true; refresh.current = undefined; dispose?.(); };
  }, []);

  return (
    <div className="cable-display">
      <canvas ref={canvas} aria-hidden="true" />
      {!ready && <div className="cables" aria-hidden="true">
        <span className="plug"><i /></span><Zap /><span className="plug type-a"><i /></span>
      </div>}
      {ready && <>
        <Zap className="charge-bolt" aria-hidden="true" />
        <button className="motion-control" type="button" onClick={() => setPaused(!paused)}
          aria-label={paused ? "เล่นภาพเคลื่อนไหว" : "หยุดภาพเคลื่อนไหว"}>
          {paused ? <Play /> : <Pause />}
        </button>
      </>}
    </div>
  );
}

import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { Quarto } from "./Scenes/Quarto";
import { ZOOM_CONFIGS } from "../constants";

// Ciclo de 4 segundos independente do FPS da composição
export function computeZoomCycle(frame: number, fps: number) {
  const cycleDuration = 4 * fps;
  const seg = Math.floor(frame / cycleDuration);
  const cfg = ZOOM_CONFIGS[seg % ZOOM_CONFIGS.length];
  return { zoomIn: cfg.zoomIn, cameraPosX: cfg.posX, cameraPosY: cfg.posY };
}

export function DynamicQuarto({
  zeAnimation = "idle" as const,
  zeScale = 0.85,
  baseFOV = 65,
}: {
  zeAnimation?: "idle" | "nodding" | "surprised" | "thinking" | "pointing";
  zeScale?: number;
  baseFOV?: number;
}) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { zoomIn, cameraPosX, cameraPosY } = computeZoomCycle(frame, fps);
  return (
    <Quarto
      zeAnimation={zeAnimation}
      zeScale={zeScale}
      zoomIn={zoomIn}
      cameraPosX={cameraPosX}
      cameraPosY={cameraPosY}
      cameraFOV={baseFOV}
    />
  );
}

import React, { useMemo } from "react";
import { useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";

interface Word {
  word: string;
  startFrame: number;
  endFrame: number;
  highlight?: boolean;
}

interface CineticCaptionProps {
  words: Word[];
  fontSize?: number;
  color?: string;
  highlightColor?: string;
  bottomOffset?: number;
}

export function secToFrame(sec: number, fps: number): number {
  return Math.round(sec * fps);
}

// 0,3 s a 60 fps — máximo de gap antes de ocultar
const PAUSE_MAX_FRAMES = 18;
// Pontuação final: . ! ? opcionalmente seguida de aspas/parênteses
const FINAL_PUNCT = /[.!?]['"»)]*$/;

// Estende endFrame de cada palavra para fechar gaps > PAUSE_MAX_FRAMES,
// mantendo distância mínima de PAUSE_MAX_FRAMES antes da próxima palavra.
function adjustGaps<T extends { startFrame: number; endFrame: number }>(arr: T[]): T[] {
  return arr.map((w, i) => {
    if (i < arr.length - 1) {
      const gap = arr[i + 1].startFrame - w.endFrame;
      if (gap > PAUSE_MAX_FRAMES) {
        return { ...w, endFrame: arr[i + 1].startFrame - PAUSE_MAX_FRAMES };
      }
    }
    return w;
  });
}

export function CineticCaption({
  words: rawWords,
  fontSize,
  color = "#FFFFFF",
  highlightColor = "#FFD600",
  bottomOffset,
}: CineticCaptionProps) {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  // Escala automática: design base em 1920 px de altura
  const scale = height / 1920;
  const effectiveFontSize    = fontSize     ?? Math.round(80 * scale);
  const effectiveBottomOffset = bottomOffset ?? Math.round(430 * scale);

  // Aplica ajuste de gaps em todas as palavras (garante ≤ 0,3 s de pausa visível)
  const words = useMemo(() => adjustGaps(rawWords), [rawWords]);

  // Palavra atualmente falada
  const currentWordIdx = words.findIndex(
    (w) => frame >= w.startFrame && frame < w.endFrame
  );

  // Durante pausa: encontra a última palavra que terminou e quantos frames atrás
  let lastActiveIdx = -1;
  let gapFrames = 0;
  if (currentWordIdx === -1) {
    for (let i = words.length - 1; i >= 0; i--) {
      if (frame >= words[i].endFrame) {
        lastActiveIdx = i;
        gapFrames = frame - words[i].endFrame;
        break;
      }
    }
    if (gapFrames > PAUSE_MAX_FRAMES) return null;
  }

  const displayIdx = currentWordIdx >= 0 ? currentWordIdx : lastActiveIdx;
  if (displayIdx < 0) return null;

  // Início da sentença atual (retroativo: última pontuação final antes de displayIdx)
  let sentenceStart = 0;
  for (let i = 1; i <= displayIdx; i++) {
    if (FINAL_PUNCT.test(words[i - 1].word)) {
      sentenceStart = i;
    }
  }

  // Janela de até 2 palavras (evita 2ª linha que cobre o rosto)
  const lineStart = Math.max(sentenceStart, displayIdx - 1);
  let lineEnd = Math.min(words.length - 1, lineStart + 1);

  // Item 4: nunca avança além da pontuação final (não une frases)
  for (let i = lineStart; i <= lineEnd; i++) {
    if (FINAL_PUNCT.test(words[i].word)) {
      lineEnd = i;
      break;
    }
  }

  const lineWords = words.slice(lineStart, lineEnd + 1);
  const isInGap = currentWordIdx === -1;

  // Contorno forte escalável com a resolução — recalcula só quando fontSize muda
  const outline = useMemo(() => {
    const sp = Math.round(effectiveFontSize * 0.04);
    return [
      `${sp}px ${sp}px 0 #000`,
      `-${sp}px -${sp}px 0 #000`,
      `${sp}px -${sp}px 0 #000`,
      `-${sp}px ${sp}px 0 #000`,
      `0 ${sp}px 0 #000`,
      `0 -${sp}px 0 #000`,
      `${sp}px 0 0 #000`,
      `-${sp}px 0 0 #000`,
      `0 0 ${sp * 3}px rgba(0,0,0,0.85)`,
    ].join(", ");
  }, [effectiveFontSize]);

  return (
    <div
      style={{
        position: "absolute",
        bottom: effectiveBottomOffset,
        left: 0,
        right: 0,
        display: "flex",
        flexDirection: "row",
        justifyContent: "center",
        alignItems: "center",
        gap: Math.round(effectiveFontSize * 0.18),
        flexWrap: "wrap",
        padding: `0 ${Math.round(width * 0.08)}px`,
        opacity: isInGap ? 0.6 : 1,
      }}
    >
      {lineWords.map((w, i) => {
        const isActive = frame >= w.startFrame && frame < w.endFrame;
        const isPast = frame >= w.endFrame;

        const entryScale = interpolate(
          frame,
          [w.startFrame, w.startFrame + 4],
          [0.85, 1],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.2)) }
        );

        const wordColor = w.highlight ? highlightColor : color;

        return (
          <span
            key={`${w.startFrame}-${i}`}
            style={{
              fontFamily: "'Arial Black', 'Impact', sans-serif",
              fontSize: effectiveFontSize,
              fontWeight: 900,
              lineHeight: 1.15,
              color: isActive ? wordColor : isPast ? "#aaaaaa" : "#dddddd",
              textShadow: outline,
              WebkitTextStroke: `${Math.round(effectiveFontSize * 0.025)}px #000000`,
              transform: `scale(${isActive ? entryScale : 1})`,
              display: "inline-block",
              letterSpacing: "0.02em",
            }}
          >
            {w.word.toUpperCase()}
          </span>
        );
      })}
    </div>
  );
}

import React from "react";
import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  Easing,
} from "remotion";
import { Quarto } from "../../components/Scenes/Quarto";
import { CineticCaption, secToFrame } from "../../components/Caption/CineticCaption";

// Cena de teste: Zé no quarto, gancho de abertura estilo @rmhkaiser
// "E se tu nunca esquecesse nada?"

export function TesteCena() {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Zoom-in suave (0→1 ao longo de 5 segundos, máximo 0.35)
  const zoomIn = interpolate(frame, [0, fps * 5], [0, 0.35], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.quad),
  });

  // Palavras sincronizadas com narração (timestamps em segundos)
  // Ajuste os tempos ao usar TTS real
  const words = [
    { word: "E", startFrame: secToFrame(0.3, fps), endFrame: secToFrame(0.6, fps) },
    { word: "se", startFrame: secToFrame(0.6, fps), endFrame: secToFrame(0.9, fps) },
    { word: "tu", startFrame: secToFrame(0.9, fps), endFrame: secToFrame(1.1, fps) },
    { word: "acordasse", startFrame: secToFrame(1.1, fps), endFrame: secToFrame(1.7, fps) },
    { word: "amanhã", startFrame: secToFrame(1.7, fps), endFrame: secToFrame(2.3, fps), highlight: true },
    { word: "e", startFrame: secToFrame(2.4, fps), endFrame: secToFrame(2.6, fps) },
    { word: "nunca", startFrame: secToFrame(2.6, fps), endFrame: secToFrame(3.0, fps), highlight: true },
    { word: "mais", startFrame: secToFrame(3.0, fps), endFrame: secToFrame(3.3, fps) },
    { word: "esquecesse", startFrame: secToFrame(3.3, fps), endFrame: secToFrame(4.0, fps), highlight: true },
    { word: "nada?", startFrame: secToFrame(4.0, fps), endFrame: secToFrame(5.0, fps) },
  ];

  // Animação do Zé: acorda lentamente (surprise no segundo 2)
  const animation = frame < fps * 2 ? "idle" : "surprised";

  // Fade-in inicial
  const opacity = interpolate(frame, [0, 15], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ opacity }}>
      {/* Cena 3D do quarto */}
      <Quarto
        zeAnimation={animation}
        zeScale={0.85}
        zoomIn={zoomIn}
        cameraPosY={-0.4}
        cameraFOV={65}
      />

      {/* Legendas cinéticas */}
      <CineticCaption words={words} fontSize={56} bottomOffset={160} />

      {/* Handle @canal (opcional) */}
      <div
        style={{
          position: "absolute",
          top: 50,
          right: 40,
          fontFamily: "'Arial', sans-serif",
          fontSize: 32,
          color: "rgba(255,255,255,0.85)",
          fontWeight: 700,
          textShadow: "2px 2px 4px rgba(0,0,0,0.5)",
        }}
      >
        @seu_canal
      </div>
    </AbsoluteFill>
  );
}

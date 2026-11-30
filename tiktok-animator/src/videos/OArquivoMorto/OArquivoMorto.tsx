import React from "react";
import {
  AbsoluteFill,
  Audio,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  Easing,
  Sequence,
} from "remotion";
import { Quarto } from "../../components/Scenes/Quarto";
import { SalaDeAula } from "../../components/Scenes/SalaDeAula";
import { Neuronio_Cena } from "../../components/Scenes/Neuronio";
import { SalaDeReunioes } from "../../components/Scenes/SalaDeReunioes";
import { CineticCaption, secToFrame } from "../../components/Caption/CineticCaption";

// ─── Zoom cíclico para cenas do Quarto (varia a cada 4 s = 240 frames) ──────
const ZOOM_CONFIGS = [
  { zoomIn: 0.10, posX:  0.00, posY: -0.40 },
  { zoomIn: 0.38, posX:  0.28, posY: -0.20 },
  { zoomIn: 0.20, posX: -0.22, posY: -0.50 },
  { zoomIn: 0.44, posX:  0.00, posY: -0.12 },
  { zoomIn: 0.26, posX:  0.18, posY: -0.35 },
];
const ZOOM_CYCLE = 240;

function computeZoomCycle(frame: number) {
  const frameInCycle = frame % ZOOM_CYCLE;
  const seg = Math.floor(frame / ZOOM_CYCLE);
  if (frameInCycle === 0) {
    // Hard cut to new zoom config — no lerp
    const cfg = ZOOM_CONFIGS[seg % ZOOM_CONFIGS.length];
    return { zoomIn: cfg.zoomIn, cameraPosX: cfg.posX, cameraPosY: cfg.posY };
  }
  const cfg = ZOOM_CONFIGS[seg % ZOOM_CONFIGS.length];
  return { zoomIn: cfg.zoomIn, cameraPosX: cfg.posX, cameraPosY: cfg.posY };
}

function DynamicQuarto({
  zeAnimation = "idle" as const,
  zeScale = 0.85,
  baseFOV = 65,
}: {
  zeAnimation?: "idle" | "nodding" | "surprised" | "thinking" | "pointing";
  zeScale?: number;
  baseFOV?: number;
}) {
  const frame = useCurrentFrame();
  const { zoomIn, cameraPosX, cameraPosY } = computeZoomCycle(frame);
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

const FPS = 60;

// Timestamps recalculados após trim de silêncios (73.2s, +1s buffer)
const T_CENA_01 = 0;       // Quarto — gancho (10.3s, narração 0–10.3s)
const T_CENA_02 = 619;     // SalaDeAula — problema (11.7s, narração 10.3–22.0s)
const T_CENA_03 = 1323;    // Neuronio — conceito (11.0s, narração 22.0–33.1s)
const T_CENA_04 = 1983;    // Quarto — técnica (16.7s, narração 33.1–49.8s)
const T_CENA_05 = 2986;    // SalaDeReunioes — virada (11.9s, narração 49.8–61.9s)
const T_CENA_06 = 3713;    // Quarto — payoff (7.5s, narração 61.9–70.2s)
const T_HOOK_START = 4213; // Gancho Parte 3 (4.0s de overlay)
const T_TOTAL = 4452;      // 74.2s total

const words: Array<{ word: string; startFrame: number; endFrame: number; highlight?: boolean }> = [

  { word: "Lembrar", startFrame: secToFrame(0.0, FPS), endFrame: secToFrame(0.441, FPS) },
  { word: "de", startFrame: secToFrame(0.511, FPS), endFrame: secToFrame(0.592, FPS) },
  { word: "tudo", startFrame: secToFrame(0.673, FPS), endFrame: secToFrame(0.964, FPS) },
  { word: "parece", startFrame: secToFrame(1.022, FPS), endFrame: secToFrame(1.335, FPS) },
  { word: "incrível.", startFrame: secToFrame(1.358, FPS), endFrame: secToFrame(2.078, FPS) },
  { word: "Mas", startFrame: secToFrame(2.189, FPS), endFrame: secToFrame(2.321, FPS) },
  { word: "o", startFrame: secToFrame(2.391, FPS), endFrame: secToFrame(2.414, FPS) },
  { word: "Zé", startFrame: secToFrame(2.46, FPS), endFrame: secToFrame(2.576, FPS) },
  { word: "passava", startFrame: secToFrame(2.634, FPS), endFrame: secToFrame(2.983, FPS) },
  { word: "as", startFrame: secToFrame(3.006, FPS), endFrame: secToFrame(3.052, FPS) },
  { word: "noites", startFrame: secToFrame(3.122, FPS), endFrame: secToFrame(3.47, FPS) },
  { word: "revivendo", startFrame: secToFrame(3.528, FPS), endFrame: secToFrame(3.993, FPS) },
  { word: "cada", startFrame: secToFrame(4.062, FPS), endFrame: secToFrame(4.318, FPS) },
  { word: "briga,", startFrame: secToFrame(4.376, FPS), endFrame: secToFrame(4.968, FPS) },
  { word: "cada", startFrame: secToFrame(5.054, FPS), endFrame: secToFrame(5.258, FPS) },
  { word: "falha,", startFrame: secToFrame(5.328, FPS), endFrame: secToFrame(5.978, FPS) },
  { word: "cada", startFrame: secToFrame(6.021, FPS), endFrame: secToFrame(6.214, FPS) },
  { word: "momento", startFrame: secToFrame(6.26, FPS), endFrame: secToFrame(6.655, FPS) },
  { word: "de", startFrame: secToFrame(6.702, FPS), endFrame: secToFrame(6.748, FPS) },
  { word: "vergonha", startFrame: secToFrame(6.794, FPS), endFrame: secToFrame(7.294, FPS) },
  { word: "com", startFrame: secToFrame(7.352, FPS), endFrame: secToFrame(7.503, FPS) },
  { word: "data,", startFrame: secToFrame(7.561, FPS), endFrame: secToFrame(8.199, FPS) },
  { word: "hora", startFrame: secToFrame(8.238, FPS), endFrame: secToFrame(8.628, FPS) },
  { word: "e", startFrame: secToFrame(8.872, FPS), endFrame: secToFrame(8.953, FPS) },
  { word: "emoção", startFrame: secToFrame(8.976, FPS), endFrame: secToFrame(9.429, FPS) },
  { word: "completa.", startFrame: secToFrame(9.464, FPS), endFrame: secToFrame(10.184, FPS) },
  { word: "O", startFrame: secToFrame(10.312, FPS), endFrame: secToFrame(10.346, FPS) },
  { word: "problema", startFrame: secToFrame(10.428, FPS), endFrame: secToFrame(10.822, FPS) },
  { word: "não", startFrame: secToFrame(10.88, FPS), endFrame: secToFrame(11.043, FPS) },
  { word: "era", startFrame: secToFrame(11.078, FPS), endFrame: secToFrame(11.24, FPS) },
  { word: "a", startFrame: secToFrame(11.264, FPS), endFrame: secToFrame(11.287, FPS) },
  { word: "memória", startFrame: secToFrame(11.345, FPS), endFrame: secToFrame(11.798, FPS) },
  { word: "em", startFrame: secToFrame(11.821, FPS), endFrame: secToFrame(11.879, FPS) },
  { word: "si.", startFrame: secToFrame(11.949, FPS), endFrame: secToFrame(12.343, FPS) },
  { word: "Era", startFrame: secToFrame(12.479, FPS), endFrame: secToFrame(12.672, FPS) },
  { word: "que", startFrame: secToFrame(12.73, FPS), endFrame: secToFrame(12.811, FPS) },
  { word: "o", startFrame: secToFrame(12.846, FPS), endFrame: secToFrame(12.881, FPS) },
  { word: "cérebro", startFrame: secToFrame(12.916, FPS), endFrame: secToFrame(13.438, FPS) },
  { word: "não", startFrame: secToFrame(13.589, FPS), endFrame: secToFrame(13.81, FPS) },
  { word: "conseguia", startFrame: secToFrame(13.856, FPS), endFrame: secToFrame(14.379, FPS) },
  { word: "distinguir", startFrame: secToFrame(14.437, FPS), endFrame: secToFrame(14.936, FPS) },
  { word: "o", startFrame: secToFrame(14.971, FPS), endFrame: secToFrame(14.994, FPS) },
  { word: "passado", startFrame: secToFrame(15.041, FPS), endFrame: secToFrame(15.54, FPS) },
  { word: "do", startFrame: secToFrame(15.586, FPS), endFrame: secToFrame(15.656, FPS) },
  { word: "presente.", startFrame: secToFrame(15.691, FPS), endFrame: secToFrame(16.411, FPS) },
  { word: "Uma", startFrame: secToFrame(16.518, FPS), endFrame: secToFrame(16.664, FPS) },
  { word: "conversa", startFrame: secToFrame(16.711, FPS), endFrame: secToFrame(17.175, FPS) },
  { word: "de", startFrame: secToFrame(17.221, FPS), endFrame: secToFrame(17.268, FPS) },
  { word: "2015", startFrame: secToFrame(17.361, FPS), endFrame: secToFrame(18.139, FPS) },
  { word: "ativava", startFrame: secToFrame(18.522, FPS), endFrame: secToFrame(19.103, FPS) },
  { word: "a", startFrame: secToFrame(19.126, FPS), endFrame: secToFrame(19.149, FPS) },
  { word: "amígdala", startFrame: secToFrame(19.172, FPS), endFrame: secToFrame(19.706, FPS) },
  { word: "como", startFrame: secToFrame(19.915, FPS), endFrame: secToFrame(20.122, FPS) },
  { word: "se", startFrame: secToFrame(20.168, FPS), endFrame: secToFrame(20.238, FPS) },
  { word: "estivesse", startFrame: secToFrame(20.261, FPS), endFrame: secToFrame(20.749, FPS) },
  { word: "acontecendo", startFrame: secToFrame(20.772, FPS), endFrame: secToFrame(21.341, FPS) },
  { word: "agora.", startFrame: secToFrame(21.364, FPS), endFrame: secToFrame(21.968, FPS) },
  { word: "A", startFrame: secToFrame(22.048, FPS), endFrame: secToFrame(22.079, FPS) },
  { word: "neurociência", startFrame: secToFrame(22.16, FPS), endFrame: secToFrame(22.961, FPS) },
  { word: "chama", startFrame: secToFrame(23.007, FPS), endFrame: secToFrame(23.286, FPS) },
  { word: "isso", startFrame: secToFrame(23.367, FPS), endFrame: secToFrame(23.6, FPS) },
  { word: "de", startFrame: secToFrame(23.646, FPS), endFrame: secToFrame(23.716, FPS) },
  { word: "memória", startFrame: secToFrame(23.762, FPS), endFrame: secToFrame(24.192, FPS) },
  { word: "emocional", startFrame: secToFrame(24.215, FPS), endFrame: secToFrame(24.784, FPS) },
  { word: "episódica.", startFrame: secToFrame(24.877, FPS), endFrame: secToFrame(25.84, FPS) },
  { word: "Quando", startFrame: secToFrame(25.905, FPS), endFrame: secToFrame(26.119, FPS) },
  { word: "o", startFrame: secToFrame(26.142, FPS), endFrame: secToFrame(26.166, FPS) },
  { word: "hipocampo", startFrame: secToFrame(26.201, FPS), endFrame: secToFrame(26.746, FPS) },
  { word: "grava", startFrame: secToFrame(26.781, FPS), endFrame: secToFrame(27.106, FPS) },
  { word: "um", startFrame: secToFrame(27.141, FPS), endFrame: secToFrame(27.199, FPS) },
  { word: "evento", startFrame: secToFrame(27.257, FPS), endFrame: secToFrame(27.64, FPS) },
  { word: "com", startFrame: secToFrame(27.687, FPS), endFrame: secToFrame(27.803, FPS) },
  { word: "carga", startFrame: secToFrame(27.849, FPS), endFrame: secToFrame(28.163, FPS) },
  { word: "alta,", startFrame: secToFrame(28.197, FPS), endFrame: secToFrame(28.697, FPS) },
  { word: "a", startFrame: secToFrame(28.833, FPS), endFrame: secToFrame(28.915, FPS) },
  { word: "amígdala", startFrame: secToFrame(28.938, FPS), endFrame: secToFrame(29.379, FPS) },
  { word: "fica", startFrame: secToFrame(29.437, FPS), endFrame: secToFrame(29.67, FPS) },
  { word: "de", startFrame: secToFrame(29.716, FPS), endFrame: secToFrame(29.774, FPS) },
  { word: "sentinela.", startFrame: secToFrame(29.821, FPS), endFrame: secToFrame(30.61, FPS) },
  { word: "Qualquer", startFrame: secToFrame(30.673, FPS), endFrame: secToFrame(30.998, FPS) },
  { word: "gatilho,", startFrame: secToFrame(31.044, FPS), endFrame: secToFrame(31.624, FPS) },
  { word: "ela", startFrame: secToFrame(31.683, FPS), endFrame: secToFrame(31.857, FPS) },
  { word: "dispara", startFrame: secToFrame(31.903, FPS), endFrame: secToFrame(32.309, FPS) },
  { word: "de", startFrame: secToFrame(32.356, FPS), endFrame: secToFrame(32.414, FPS) },
  { word: "novo.", startFrame: secToFrame(32.472, FPS), endFrame: secToFrame(33.006, FPS) },
  { word: "A", startFrame: secToFrame(33.054, FPS), endFrame: secToFrame(33.089, FPS) },
  { word: "virada", startFrame: secToFrame(33.171, FPS), endFrame: secToFrame(33.519, FPS) },
  { word: "foi", startFrame: secToFrame(33.565, FPS), endFrame: secToFrame(33.705, FPS) },
  { word: "uma", startFrame: secToFrame(33.728, FPS), endFrame: secToFrame(33.832, FPS) },
  { word: "técnica", startFrame: secToFrame(33.89, FPS), endFrame: secToFrame(34.332, FPS) },
  { word: "chamada", startFrame: secToFrame(34.378, FPS), endFrame: secToFrame(34.831, FPS) },
  { word: "nomeação", startFrame: secToFrame(34.889, FPS), endFrame: secToFrame(35.423, FPS) },
  { word: "emocional.", startFrame: secToFrame(35.446, FPS), endFrame: secToFrame(36.259, FPS) },
  { word: "Quando", startFrame: secToFrame(36.314, FPS), endFrame: secToFrame(36.516, FPS) },
  { word: "a", startFrame: secToFrame(36.539, FPS), endFrame: secToFrame(36.563, FPS) },
  { word: "memória", startFrame: secToFrame(36.597, FPS), endFrame: secToFrame(37.004, FPS) },
  { word: "ruim", startFrame: secToFrame(37.039, FPS), endFrame: secToFrame(37.236, FPS) },
  { word: "aparece,", startFrame: secToFrame(37.294, FPS), endFrame: secToFrame(37.921, FPS) },
  { word: "você", startFrame: secToFrame(37.991, FPS), endFrame: secToFrame(38.2, FPS) },
  { word: "não", startFrame: secToFrame(38.269, FPS), endFrame: secToFrame(38.385, FPS) },
  { word: "suprime.", startFrame: secToFrame(38.42, FPS), endFrame: secToFrame(39.094, FPS) },
  { word: "Você", startFrame: secToFrame(39.156, FPS), endFrame: secToFrame(39.358, FPS) },
  { word: "diz:", startFrame: secToFrame(39.44, FPS), endFrame: secToFrame(39.927, FPS) },
  { word: "isso", startFrame: secToFrame(40.035, FPS), endFrame: secToFrame(40.23, FPS) },
  { word: "é", startFrame: secToFrame(40.265, FPS), endFrame: secToFrame(40.288, FPS) },
  { word: "vergonha.", startFrame: secToFrame(40.323, FPS), endFrame: secToFrame(41.077, FPS) },
  { word: "Isso", startFrame: secToFrame(41.19, FPS), endFrame: secToFrame(41.373, FPS) },
  { word: "é", startFrame: secToFrame(41.419, FPS), endFrame: secToFrame(41.454, FPS) },
  { word: "raiva.", startFrame: secToFrame(41.512, FPS), endFrame: secToFrame(42.058, FPS) },
  { word: "Aconteceu", startFrame: secToFrame(42.171, FPS), endFrame: secToFrame(42.818, FPS) },
  { word: "em", startFrame: secToFrame(42.888, FPS), endFrame: secToFrame(42.934, FPS) },
  { word: "2017,", startFrame: secToFrame(42.992, FPS), endFrame: secToFrame(44.258, FPS) },
  { word: "acabou.", startFrame: secToFrame(44.347, FPS), endFrame: secToFrame(45.052, FPS) },
  { word: "O", startFrame: secToFrame(45.138, FPS), endFrame: secToFrame(45.186, FPS) },
  { word: "rótulo", startFrame: secToFrame(45.268, FPS), endFrame: secToFrame(45.628, FPS) },
  { word: "ativa", startFrame: secToFrame(45.674, FPS), endFrame: secToFrame(45.999, FPS) },
  { word: "o", startFrame: secToFrame(46.034, FPS), endFrame: secToFrame(46.069, FPS) },
  { word: "córtex", startFrame: secToFrame(46.115, FPS), endFrame: secToFrame(46.51, FPS) },
  { word: "pré-frontal", startFrame: secToFrame(46.556, FPS), endFrame: secToFrame(47.16, FPS) },
  { word: "e", startFrame: secToFrame(47.276, FPS), endFrame: secToFrame(47.392, FPS) },
  { word: "desliga", startFrame: secToFrame(47.45, FPS), endFrame: secToFrame(47.845, FPS) },
  { word: "a", startFrame: secToFrame(47.868, FPS), endFrame: secToFrame(47.996, FPS) },
  { word: "amígdala.", startFrame: secToFrame(48.019, FPS), endFrame: secToFrame(48.658, FPS) },
  { word: "Em", startFrame: secToFrame(48.77, FPS), endFrame: secToFrame(48.87, FPS) },
  { word: "segundos.", startFrame: secToFrame(48.928, FPS), endFrame: secToFrame(49.637, FPS) },
  { word: "Zé", startFrame: secToFrame(49.765, FPS), endFrame: secToFrame(49.939, FPS) },
  { word: "testou", startFrame: secToFrame(49.985, FPS), endFrame: secToFrame(50.322, FPS) },
  { word: "na", startFrame: secToFrame(50.38, FPS), endFrame: secToFrame(50.438, FPS) },
  { word: "reunião", startFrame: secToFrame(50.496, FPS), endFrame: secToFrame(50.856, FPS) },
  { word: "mais", startFrame: secToFrame(50.903, FPS), endFrame: secToFrame(51.112, FPS) },
  { word: "difícil", startFrame: secToFrame(51.146, FPS), endFrame: secToFrame(51.576, FPS) },
  { word: "da", startFrame: secToFrame(51.611, FPS), endFrame: secToFrame(51.68, FPS) },
  { word: "carreira.", startFrame: secToFrame(51.715, FPS), endFrame: secToFrame(52.354, FPS) },
  { word: "A", startFrame: secToFrame(52.451, FPS), endFrame: secToFrame(52.472, FPS) },
  { word: "memória", startFrame: secToFrame(52.542, FPS), endFrame: secToFrame(52.948, FPS) },
  { word: "do", startFrame: secToFrame(52.983, FPS), endFrame: secToFrame(53.052, FPS) },
  { word: "confronto", startFrame: secToFrame(53.099, FPS), endFrame: secToFrame(53.528, FPS) },
  { word: "anterior", startFrame: secToFrame(53.552, FPS), endFrame: secToFrame(53.993, FPS) },
  { word: "apareceu.", startFrame: secToFrame(54.039, FPS), endFrame: secToFrame(54.782, FPS) },
  { word: "Ele", startFrame: secToFrame(54.891, FPS), endFrame: secToFrame(55.052, FPS) },
  { word: "rotulou:", startFrame: secToFrame(55.087, FPS), endFrame: secToFrame(55.702, FPS) },
  { word: "raiva,", startFrame: secToFrame(55.866, FPS), endFrame: secToFrame(56.389, FPS) },
  { word: "2023,", startFrame: secToFrame(56.447, FPS), endFrame: secToFrame(57.678, FPS) },
  { word: "arquivada.", startFrame: secToFrame(57.807, FPS), endFrame: secToFrame(58.693, FPS) },
  { word: "Usou", startFrame: secToFrame(58.805, FPS), endFrame: secToFrame(59.101, FPS) },
  { word: "só", startFrame: secToFrame(59.182, FPS), endFrame: secToFrame(59.345, FPS) },
  { word: "os", startFrame: secToFrame(59.391, FPS), endFrame: secToFrame(59.461, FPS) },
  { word: "fatos.", startFrame: secToFrame(59.519, FPS), endFrame: secToFrame(60.169, FPS) },
  { word: "Nenhuma", startFrame: secToFrame(60.296, FPS), endFrame: secToFrame(60.698, FPS) },
  { word: "emoção", startFrame: secToFrame(60.721, FPS), endFrame: secToFrame(61.151, FPS) },
  { word: "no", startFrame: secToFrame(61.185, FPS), endFrame: secToFrame(61.255, FPS) },
  { word: "meio.", startFrame: secToFrame(61.313, FPS), endFrame: secToFrame(61.766, FPS) },
  { word: "Ele", startFrame: secToFrame(61.891, FPS), endFrame: secToFrame(62.077, FPS) },
  { word: "não", startFrame: secToFrame(62.123, FPS), endFrame: secToFrame(62.263, FPS) },
  { word: "apagou", startFrame: secToFrame(62.297, FPS), endFrame: secToFrame(62.669, FPS) },
  { word: "nada.", startFrame: secToFrame(62.727, FPS), endFrame: secToFrame(63.261, FPS) },
  { word: "Só", startFrame: secToFrame(63.385, FPS), endFrame: secToFrame(63.525, FPS) },
  { word: "aprendeu", startFrame: secToFrame(63.548, FPS), endFrame: secToFrame(63.978, FPS) },
  { word: "onde", startFrame: secToFrame(64.071, FPS), endFrame: secToFrame(64.303, FPS) },
  { word: "guardar.", startFrame: secToFrame(64.349, FPS), endFrame: secToFrame(65.034, FPS) },
  { word: "A", startFrame: secToFrame(65.136, FPS), endFrame: secToFrame(65.176, FPS) },
  { word: "memória", startFrame: secToFrame(65.257, FPS), endFrame: secToFrame(65.617, FPS) },
  { word: "perfeita", startFrame: secToFrame(65.652, FPS), endFrame: secToFrame(66.197, FPS) },
  { word: "deixou", startFrame: secToFrame(66.255, FPS), endFrame: secToFrame(66.592, FPS) },
  { word: "de", startFrame: secToFrame(66.65, FPS), endFrame: secToFrame(66.72, FPS) },
  { word: "ser", startFrame: secToFrame(66.778, FPS), endFrame: secToFrame(66.929, FPS) },
  { word: "uma", startFrame: secToFrame(66.975, FPS), endFrame: secToFrame(67.103, FPS) },
  { word: "maldição", startFrame: secToFrame(67.149, FPS), endFrame: secToFrame(67.765, FPS) },
  { word: "e", startFrame: secToFrame(67.974, FPS), endFrame: secToFrame(68.042, FPS) },
  { word: "virou", startFrame: secToFrame(68.088, FPS), endFrame: secToFrame(68.355, FPS) },
  { word: "o", startFrame: secToFrame(68.436, FPS), endFrame: secToFrame(68.471, FPS) },
  { word: "maior", startFrame: secToFrame(68.529, FPS), endFrame: secToFrame(68.878, FPS) },
  { word: "ativo", startFrame: secToFrame(68.936, FPS), endFrame: secToFrame(69.354, FPS) },
  { word: "que", startFrame: secToFrame(69.4, FPS), endFrame: secToFrame(69.47, FPS) },
  { word: "ele", startFrame: secToFrame(69.493, FPS), endFrame: secToFrame(69.621, FPS) },
  { word: "tem.", startFrame: secToFrame(69.667, FPS), endFrame: secToFrame(70.132, FPS) },
  { word: "Parte", startFrame: secToFrame(70.21, FPS), endFrame: secToFrame(70.476, FPS) },
  { word: "3", startFrame: secToFrame(70.592, FPS), endFrame: secToFrame(70.766, FPS) },
  { word: "em", startFrame: secToFrame(70.847, FPS), endFrame: secToFrame(70.905, FPS) },
  { word: "breve", startFrame: secToFrame(70.94, FPS), endFrame: secToFrame(71.347, FPS) },
  { word: "—", startFrame: secToFrame(71.497, FPS), endFrame: secToFrame(71.625, FPS) },
  { word: "segue", startFrame: secToFrame(71.687, FPS), endFrame: secToFrame(72.024, FPS) },
  { word: "para", startFrame: secToFrame(72.07, FPS), endFrame: secToFrame(72.256, FPS) },
  { word: "não", startFrame: secToFrame(72.302, FPS), endFrame: secToFrame(72.407, FPS) },
  { word: "perder.", startFrame: secToFrame(72.442, FPS), endFrame: secToFrame(73.207, FPS) },

];

function SceneFade({ children }: { children: React.ReactNode }) {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 8], [0, 1], { extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ opacity }}>{children}</AbsoluteFill>;
}

function HookParte3() {
  const frame = useCurrentFrame();
  const { width } = useVideoConfig();
  const s = width / 576; // fator de escala (1 a 576 px, 1,875 a 1080 px)

  const overlayOp  = interpolate(frame, [0, 25],   [0, 0.93], { extrapolateRight: "clamp" });
  const labelOp    = interpolate(frame, [22, 42],  [0, 1],    { extrapolateRight: "clamp" });
  const labelY     = interpolate(frame, [22, 42],  [28 * s, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const titleOp    = interpolate(frame, [38, 62],  [0, 1],    { extrapolateRight: "clamp" });
  const titleScale = interpolate(frame, [38, 62],  [0.68, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.4)) });
  const subtitleOp = interpolate(frame, [55, 78],  [0, 1],    { extrapolateRight: "clamp" });
  const ctaOp      = interpolate(frame, [110, 138],[0, 1],    { extrapolateRight: "clamp" });
  const arrowY     = interpolate(frame, [110, 300],[0, -8 * s], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) });

  const center: React.CSSProperties = {
    position: "absolute", inset: 0,
    display: "flex", flexDirection: "column",
    justifyContent: "center", alignItems: "center",
  };

  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "#05050f", opacity: overlayOp }} />
      <div style={center}>
        <div style={{ opacity: labelOp, transform: `translateY(${labelY}px)`, fontSize: 18 * s, letterSpacing: 10 * s, fontWeight: 700, color: "#5590E8", fontFamily: "Arial, sans-serif", textTransform: "uppercase", marginBottom: 10 * s }}>
          EM BREVE
        </div>
        <div style={{ opacity: titleOp, transform: `scale(${titleScale})`, fontSize: 108 * s, fontWeight: 900, lineHeight: 1, color: "#FFFFFF", fontFamily: "'Arial Black', Arial, sans-serif", letterSpacing: -3 * s }}>
          PARTE 3
        </div>
        <div style={{ opacity: subtitleOp, fontSize: 22 * s, color: "#99bbff", lineHeight: 1.55, fontFamily: "Arial, sans-serif", textAlign: "center", maxWidth: 400 * s, marginTop: 18 * s }}>
          O dia que a memória do Zé<br />salvou alguém além dele
        </div>
        <div style={{ opacity: ctaOp, marginTop: 52 * s, display: "flex", flexDirection: "column", alignItems: "center", gap: 6 * s, transform: `translateY(${arrowY}px)` }}>
          <div style={{ fontSize: 34 * s, color: "#FFD700" }}>↑</div>
          <div style={{ fontSize: 17 * s, fontWeight: 700, letterSpacing: 2 * s, color: "#FFD700", fontFamily: "Arial, sans-serif", textTransform: "uppercase" }}>
            Segue para não perder
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
}

export const OArquivoMorto: React.FC = () => {
  return (
    <AbsoluteFill style={{ background: "#1a1a2e" }}>
      <Audio src={staticFile("oarquivomorto.mp3")} />

      {/* CENA 1 — Quarto: gancho (12s) */}
      <Sequence from={T_CENA_01} durationInFrames={T_CENA_02 - T_CENA_01}>
        <SceneFade>
          <DynamicQuarto zeAnimation="surprised" zeScale={0.85} baseFOV={65} />
        </SceneFade>
      </Sequence>

      {/* CENA 2 — SalaDeAula: problema (13s) */}
      <Sequence from={T_CENA_02} durationInFrames={T_CENA_03 - T_CENA_02}>
        <SceneFade>
          <SalaDeAula zeAnimation="thinking" />
        </SceneFade>
      </Sequence>

      {/* CENA 3 — Neuronio: conceito (13s) */}
      <Sequence from={T_CENA_03} durationInFrames={T_CENA_04 - T_CENA_03}>
        <SceneFade>
          <Neuronio_Cena />
        </SceneFade>
      </Sequence>

      {/* CENA 4 — Quarto: técnica (19s) */}
      <Sequence from={T_CENA_04} durationInFrames={T_CENA_05 - T_CENA_04}>
        <SceneFade>
          <DynamicQuarto zeAnimation="pointing" zeScale={0.85} baseFOV={62} />
        </SceneFade>
      </Sequence>

      {/* CENA 5 — SalaDeReunioes: virada (13s) */}
      <Sequence from={T_CENA_05} durationInFrames={T_CENA_06 - T_CENA_05}>
        <SceneFade>
          <SalaDeReunioes zeAnimation="thinking" />
        </SceneFade>
      </Sequence>

      {/* CENA 6 — Quarto: payoff (13s) */}
      <Sequence from={T_CENA_06} durationInFrames={T_HOOK_START - T_CENA_06}>
        <SceneFade>
          <DynamicQuarto zeAnimation="idle" zeScale={0.85} baseFOV={60} />
        </SceneFade>
      </Sequence>

      {/* Legendas cinéticas — fontSize e bottomOffset auto (1080p) */}
      <CineticCaption words={words} />

      {/* GANCHO PARTE 3 — overlay escuro (4s) */}
      <Sequence from={T_HOOK_START} durationInFrames={T_TOTAL - T_HOOK_START}>
        <HookParte3 />
      </Sequence>
    </AbsoluteFill>
  );
};

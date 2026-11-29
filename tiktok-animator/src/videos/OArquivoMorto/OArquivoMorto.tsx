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
const ZOOM_TRANS = 30;

function computeZoomCycle(frame: number) {
  const seg  = Math.floor(frame / ZOOM_CYCLE);
  const sf   = frame % ZOOM_CYCLE;
  const from = ZOOM_CONFIGS[seg % ZOOM_CONFIGS.length];
  const to   = ZOOM_CONFIGS[(seg + 1) % ZOOM_CONFIGS.length];
  const t    = sf >= ZOOM_CYCLE - ZOOM_TRANS ? (sf - (ZOOM_CYCLE - ZOOM_TRANS)) / ZOOM_TRANS : 0;
  const lerp = (a: number, b: number) => a + (b - a) * t;
  return {
    zoomIn:     lerp(from.zoomIn, to.zoomIn),
    cameraPosX: lerp(from.posX,   to.posX),
    cameraPosY: lerp(from.posY,   to.posY),
  };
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

// Timestamps calculados com base nos timestamps reais do áudio (82.7s)
const T_CENA_01 = 0;     // Quarto — gancho (12s, narração 0–11.2s)
const T_CENA_02 = 720;   // SalaDeAula — problema (13s, narração 11.6–24.2s)
const T_CENA_03 = 1500;  // Neuronio — conceito (13s, narração 24.9–37.0s)
const T_CENA_04 = 2280;  // Quarto — técnica (19s, narração 37.5–56.2s)
const T_CENA_05 = 3420;  // SalaDeReunioes — virada (13s, narração 56.7–69.7s)
const T_CENA_06 = 4200;  // Quarto — payoff (13s, narração 70.0–82.7s)
const T_HOOK_START = 4980; // Gancho Parte 3 (4s de overlay)
const T_TOTAL = 5220;    // 87s total

const words: Array<{ word: string; startFrame: number; endFrame: number; highlight?: boolean }> = [

  { word: "Lembrar", startFrame: secToFrame(0.0, FPS), endFrame: secToFrame(0.441, FPS) },
  { word: "de", startFrame: secToFrame(0.511, FPS), endFrame: secToFrame(0.592, FPS) },
  { word: "tudo", startFrame: secToFrame(0.673, FPS), endFrame: secToFrame(0.964, FPS) },
  { word: "parece", startFrame: secToFrame(1.022, FPS), endFrame: secToFrame(1.335, FPS) },
  { word: "incrível.", startFrame: secToFrame(1.358, FPS), endFrame: secToFrame(2.078, FPS) },
  { word: "Mas", startFrame: secToFrame(2.461, FPS), endFrame: secToFrame(2.624, FPS) },
  { word: "o", startFrame: secToFrame(2.694, FPS), endFrame: secToFrame(2.717, FPS) },
  { word: "Zé", startFrame: secToFrame(2.763, FPS), endFrame: secToFrame(2.879, FPS) },
  { word: "passava", startFrame: secToFrame(2.937, FPS), endFrame: secToFrame(3.286, FPS) },
  { word: "as", startFrame: secToFrame(3.309, FPS), endFrame: secToFrame(3.355, FPS) },
  { word: "noites", startFrame: secToFrame(3.425, FPS), endFrame: secToFrame(3.773, FPS) },
  { word: "revivendo", startFrame: secToFrame(3.831, FPS), endFrame: secToFrame(4.296, FPS) },
  { word: "cada", startFrame: secToFrame(4.365, FPS), endFrame: secToFrame(4.621, FPS) },
  { word: "briga,", startFrame: secToFrame(4.679, FPS), endFrame: secToFrame(5.271, FPS) },
  { word: "cada", startFrame: secToFrame(5.445, FPS), endFrame: secToFrame(5.7, FPS) },
  { word: "falha,", startFrame: secToFrame(5.77, FPS), endFrame: secToFrame(6.42, FPS) },
  { word: "cada", startFrame: secToFrame(6.664, FPS), endFrame: secToFrame(6.908, FPS) },
  { word: "momento", startFrame: secToFrame(6.954, FPS), endFrame: secToFrame(7.349, FPS) },
  { word: "de", startFrame: secToFrame(7.396, FPS), endFrame: secToFrame(7.442, FPS) },
  { word: "vergonha", startFrame: secToFrame(7.488, FPS), endFrame: secToFrame(7.988, FPS) },
  { word: "com", startFrame: secToFrame(8.046, FPS), endFrame: secToFrame(8.197, FPS) },
  { word: "data,", startFrame: secToFrame(8.255, FPS), endFrame: secToFrame(8.893, FPS) },
  { word: "hora", startFrame: secToFrame(9.102, FPS), endFrame: secToFrame(9.555, FPS) },
  { word: "e", startFrame: secToFrame(9.799, FPS), endFrame: secToFrame(9.973, FPS) },
  { word: "emoção", startFrame: secToFrame(9.996, FPS), endFrame: secToFrame(10.449, FPS) },
  { word: "completa.", startFrame: secToFrame(10.484, FPS), endFrame: secToFrame(11.204, FPS) },
  { word: "O", startFrame: secToFrame(11.587, FPS), endFrame: secToFrame(11.656, FPS) },
  { word: "problema", startFrame: secToFrame(11.738, FPS), endFrame: secToFrame(12.132, FPS) },
  { word: "não", startFrame: secToFrame(12.19, FPS), endFrame: secToFrame(12.353, FPS) },
  { word: "era", startFrame: secToFrame(12.388, FPS), endFrame: secToFrame(12.55, FPS) },
  { word: "a", startFrame: secToFrame(12.574, FPS), endFrame: secToFrame(12.597, FPS) },
  { word: "memória", startFrame: secToFrame(12.655, FPS), endFrame: secToFrame(13.108, FPS) },
  { word: "em", startFrame: secToFrame(13.131, FPS), endFrame: secToFrame(13.189, FPS) },
  { word: "si.", startFrame: secToFrame(13.259, FPS), endFrame: secToFrame(13.653, FPS) },
  { word: "Era", startFrame: secToFrame(14.164, FPS), endFrame: secToFrame(14.385, FPS) },
  { word: "que", startFrame: secToFrame(14.443, FPS), endFrame: secToFrame(14.524, FPS) },
  { word: "o", startFrame: secToFrame(14.559, FPS), endFrame: secToFrame(14.594, FPS) },
  { word: "cérebro", startFrame: secToFrame(14.629, FPS), endFrame: secToFrame(15.151, FPS) },
  { word: "não", startFrame: secToFrame(15.302, FPS), endFrame: secToFrame(15.523, FPS) },
  { word: "conseguia", startFrame: secToFrame(15.569, FPS), endFrame: secToFrame(16.092, FPS) },
  { word: "distinguir", startFrame: secToFrame(16.15, FPS), endFrame: secToFrame(16.649, FPS) },
  { word: "o", startFrame: secToFrame(16.684, FPS), endFrame: secToFrame(16.707, FPS) },
  { word: "passado", startFrame: secToFrame(16.754, FPS), endFrame: secToFrame(17.253, FPS) },
  { word: "do", startFrame: secToFrame(17.299, FPS), endFrame: secToFrame(17.369, FPS) },
  { word: "presente.", startFrame: secToFrame(17.404, FPS), endFrame: secToFrame(18.124, FPS) },
  { word: "Uma", startFrame: secToFrame(18.634, FPS), endFrame: secToFrame(18.82, FPS) },
  { word: "conversa", startFrame: secToFrame(18.867, FPS), endFrame: secToFrame(19.331, FPS) },
  { word: "de", startFrame: secToFrame(19.377, FPS), endFrame: secToFrame(19.424, FPS) },
  { word: "2015", startFrame: secToFrame(19.517, FPS), endFrame: secToFrame(20.295, FPS) },
  { word: "ativava", startFrame: secToFrame(20.678, FPS), endFrame: secToFrame(21.305, FPS) },
  { word: "a", startFrame: secToFrame(21.328, FPS), endFrame: secToFrame(21.351, FPS) },
  { word: "amígdala", startFrame: secToFrame(21.374, FPS), endFrame: secToFrame(21.908, FPS) },
  { word: "como", startFrame: secToFrame(22.117, FPS), endFrame: secToFrame(22.338, FPS) },
  { word: "se", startFrame: secToFrame(22.384, FPS), endFrame: secToFrame(22.454, FPS) },
  { word: "estivesse", startFrame: secToFrame(22.477, FPS), endFrame: secToFrame(22.965, FPS) },
  { word: "acontecendo", startFrame: secToFrame(22.988, FPS), endFrame: secToFrame(23.557, FPS) },
  { word: "agora.", startFrame: secToFrame(23.58, FPS), endFrame: secToFrame(24.184, FPS) },
  { word: "A", startFrame: secToFrame(24.881, FPS), endFrame: secToFrame(24.939, FPS) },
  { word: "neurociência", startFrame: secToFrame(25.02, FPS), endFrame: secToFrame(25.821, FPS) },
  { word: "chama", startFrame: secToFrame(25.867, FPS), endFrame: secToFrame(26.146, FPS) },
  { word: "isso", startFrame: secToFrame(26.227, FPS), endFrame: secToFrame(26.46, FPS) },
  { word: "de", startFrame: secToFrame(26.506, FPS), endFrame: secToFrame(26.576, FPS) },
  { word: "memória", startFrame: secToFrame(26.622, FPS), endFrame: secToFrame(27.052, FPS) },
  { word: "emocional", startFrame: secToFrame(27.075, FPS), endFrame: secToFrame(27.644, FPS) },
  { word: "episódica.", startFrame: secToFrame(27.737, FPS), endFrame: secToFrame(28.7, FPS) },
  { word: "Quando", startFrame: secToFrame(29.397, FPS), endFrame: secToFrame(29.652, FPS) },
  { word: "o", startFrame: secToFrame(29.675, FPS), endFrame: secToFrame(29.699, FPS) },
  { word: "hipocampo", startFrame: secToFrame(29.734, FPS), endFrame: secToFrame(30.279, FPS) },
  { word: "grava", startFrame: secToFrame(30.314, FPS), endFrame: secToFrame(30.639, FPS) },
  { word: "um", startFrame: secToFrame(30.674, FPS), endFrame: secToFrame(30.732, FPS) },
  { word: "evento", startFrame: secToFrame(30.79, FPS), endFrame: secToFrame(31.173, FPS) },
  { word: "com", startFrame: secToFrame(31.22, FPS), endFrame: secToFrame(31.336, FPS) },
  { word: "carga", startFrame: secToFrame(31.382, FPS), endFrame: secToFrame(31.696, FPS) },
  { word: "alta,", startFrame: secToFrame(31.73, FPS), endFrame: secToFrame(32.23, FPS) },
  { word: "a", startFrame: secToFrame(32.473, FPS), endFrame: secToFrame(32.555, FPS) },
  { word: "amígdala", startFrame: secToFrame(32.578, FPS), endFrame: secToFrame(33.019, FPS) },
  { word: "fica", startFrame: secToFrame(33.077, FPS), endFrame: secToFrame(33.31, FPS) },
  { word: "de", startFrame: secToFrame(33.356, FPS), endFrame: secToFrame(33.414, FPS) },
  { word: "sentinela.", startFrame: secToFrame(33.461, FPS), endFrame: secToFrame(34.25, FPS) },
  { word: "Qualquer", startFrame: secToFrame(34.691, FPS), endFrame: secToFrame(35.04, FPS) },
  { word: "gatilho,", startFrame: secToFrame(35.086, FPS), endFrame: secToFrame(35.666, FPS) },
  { word: "ela", startFrame: secToFrame(35.725, FPS), endFrame: secToFrame(35.899, FPS) },
  { word: "dispara", startFrame: secToFrame(35.945, FPS), endFrame: secToFrame(36.351, FPS) },
  { word: "de", startFrame: secToFrame(36.398, FPS), endFrame: secToFrame(36.456, FPS) },
  { word: "novo.", startFrame: secToFrame(36.514, FPS), endFrame: secToFrame(37.048, FPS) },
  { word: "A", startFrame: secToFrame(37.489, FPS), endFrame: secToFrame(37.547, FPS) },
  { word: "virada", startFrame: secToFrame(37.629, FPS), endFrame: secToFrame(37.977, FPS) },
  { word: "foi", startFrame: secToFrame(38.023, FPS), endFrame: secToFrame(38.163, FPS) },
  { word: "uma", startFrame: secToFrame(38.186, FPS), endFrame: secToFrame(38.29, FPS) },
  { word: "técnica", startFrame: secToFrame(38.348, FPS), endFrame: secToFrame(38.79, FPS) },
  { word: "chamada", startFrame: secToFrame(38.836, FPS), endFrame: secToFrame(39.289, FPS) },
  { word: "nomeação", startFrame: secToFrame(39.347, FPS), endFrame: secToFrame(39.881, FPS) },
  { word: "emocional.", startFrame: secToFrame(39.904, FPS), endFrame: secToFrame(40.717, FPS) },
  { word: "Quando", startFrame: secToFrame(41.1, FPS), endFrame: secToFrame(41.332, FPS) },
  { word: "a", startFrame: secToFrame(41.355, FPS), endFrame: secToFrame(41.379, FPS) },
  { word: "memória", startFrame: secToFrame(41.413, FPS), endFrame: secToFrame(41.82, FPS) },
  { word: "ruim", startFrame: secToFrame(41.855, FPS), endFrame: secToFrame(42.052, FPS) },
  { word: "aparece,", startFrame: secToFrame(42.11, FPS), endFrame: secToFrame(42.737, FPS) },
  { word: "você", startFrame: secToFrame(42.807, FPS), endFrame: secToFrame(43.016, FPS) },
  { word: "não", startFrame: secToFrame(43.085, FPS), endFrame: secToFrame(43.201, FPS) },
  { word: "suprime.", startFrame: secToFrame(43.236, FPS), endFrame: secToFrame(43.91, FPS) },
  { word: "Você", startFrame: secToFrame(44.281, FPS), endFrame: secToFrame(44.513, FPS) },
  { word: "diz:", startFrame: secToFrame(44.595, FPS), endFrame: secToFrame(45.082, FPS) },
  { word: "isso", startFrame: secToFrame(45.523, FPS), endFrame: secToFrame(45.721, FPS) },
  { word: "é", startFrame: secToFrame(45.756, FPS), endFrame: secToFrame(45.779, FPS) },
  { word: "vergonha.", startFrame: secToFrame(45.814, FPS), endFrame: secToFrame(46.568, FPS) },
  { word: "Isso", startFrame: secToFrame(46.812, FPS), endFrame: secToFrame(47.033, FPS) },
  { word: "é", startFrame: secToFrame(47.079, FPS), endFrame: secToFrame(47.114, FPS) },
  { word: "raiva.", startFrame: secToFrame(47.172, FPS), endFrame: secToFrame(47.718, FPS) },
  { word: "Aconteceu", startFrame: secToFrame(48.101, FPS), endFrame: secToFrame(48.774, FPS) },
  { word: "em", startFrame: secToFrame(48.844, FPS), endFrame: secToFrame(48.89, FPS) },
  { word: "2017,", startFrame: secToFrame(48.948, FPS), endFrame: secToFrame(50.214, FPS) },
  { word: "acabou.", startFrame: secToFrame(50.388, FPS), endFrame: secToFrame(51.096, FPS) },
  { word: "O", startFrame: secToFrame(51.538, FPS), endFrame: secToFrame(51.63, FPS) },
  { word: "rótulo", startFrame: secToFrame(51.712, FPS), endFrame: secToFrame(52.072, FPS) },
  { word: "ativa", startFrame: secToFrame(52.118, FPS), endFrame: secToFrame(52.443, FPS) },
  { word: "o", startFrame: secToFrame(52.478, FPS), endFrame: secToFrame(52.513, FPS) },
  { word: "córtex", startFrame: secToFrame(52.559, FPS), endFrame: secToFrame(52.954, FPS) },
  { word: "pré-frontal", startFrame: secToFrame(53.0, FPS), endFrame: secToFrame(53.604, FPS) },
  { word: "e", startFrame: secToFrame(53.72, FPS), endFrame: secToFrame(53.836, FPS) },
  { word: "desliga", startFrame: secToFrame(53.894, FPS), endFrame: secToFrame(54.289, FPS) },
  { word: "a", startFrame: secToFrame(54.312, FPS), endFrame: secToFrame(54.44, FPS) },
  { word: "amígdala.", startFrame: secToFrame(54.463, FPS), endFrame: secToFrame(55.102, FPS) },
  { word: "Em", startFrame: secToFrame(55.346, FPS), endFrame: secToFrame(55.473, FPS) },
  { word: "segundos.", startFrame: secToFrame(55.531, FPS), endFrame: secToFrame(56.24, FPS) },
  { word: "Zé", startFrame: secToFrame(56.681, FPS), endFrame: secToFrame(56.855, FPS) },
  { word: "testou", startFrame: secToFrame(56.901, FPS), endFrame: secToFrame(57.238, FPS) },
  { word: "na", startFrame: secToFrame(57.296, FPS), endFrame: secToFrame(57.354, FPS) },
  { word: "reunião", startFrame: secToFrame(57.412, FPS), endFrame: secToFrame(57.772, FPS) },
  { word: "mais", startFrame: secToFrame(57.819, FPS), endFrame: secToFrame(58.028, FPS) },
  { word: "difícil", startFrame: secToFrame(58.062, FPS), endFrame: secToFrame(58.492, FPS) },
  { word: "da", startFrame: secToFrame(58.527, FPS), endFrame: secToFrame(58.596, FPS) },
  { word: "carreira.", startFrame: secToFrame(58.631, FPS), endFrame: secToFrame(59.27, FPS) },
  { word: "A", startFrame: secToFrame(59.595, FPS), endFrame: secToFrame(59.653, FPS) },
  { word: "memória", startFrame: secToFrame(59.723, FPS), endFrame: secToFrame(60.129, FPS) },
  { word: "do", startFrame: secToFrame(60.164, FPS), endFrame: secToFrame(60.233, FPS) },
  { word: "confronto", startFrame: secToFrame(60.28, FPS), endFrame: secToFrame(60.709, FPS) },
  { word: "anterior", startFrame: secToFrame(60.733, FPS), endFrame: secToFrame(61.174, FPS) },
  { word: "apareceu.", startFrame: secToFrame(61.22, FPS), endFrame: secToFrame(61.963, FPS) },
  { word: "Ele", startFrame: secToFrame(62.207, FPS), endFrame: secToFrame(62.416, FPS) },
  { word: "rotulou:", startFrame: secToFrame(62.451, FPS), endFrame: secToFrame(63.066, FPS) },
  { word: "raiva,", startFrame: secToFrame(63.449, FPS), endFrame: secToFrame(63.972, FPS) },
  { word: "2023,", startFrame: secToFrame(64.03, FPS), endFrame: secToFrame(65.261, FPS) },
  { word: "arquivada.", startFrame: secToFrame(65.412, FPS), endFrame: secToFrame(66.317, FPS) },
  { word: "Usou", startFrame: secToFrame(66.642, FPS), endFrame: secToFrame(66.979, FPS) },
  { word: "só", startFrame: secToFrame(67.06, FPS), endFrame: secToFrame(67.223, FPS) },
  { word: "os", startFrame: secToFrame(67.269, FPS), endFrame: secToFrame(67.339, FPS) },
  { word: "fatos.", startFrame: secToFrame(67.397, FPS), endFrame: secToFrame(68.047, FPS) },
  { word: "Nenhuma", startFrame: secToFrame(68.256, FPS), endFrame: secToFrame(68.674, FPS) },
  { word: "emoção", startFrame: secToFrame(68.697, FPS), endFrame: secToFrame(69.127, FPS) },
  { word: "no", startFrame: secToFrame(69.161, FPS), endFrame: secToFrame(69.231, FPS) },
  { word: "meio.", startFrame: secToFrame(69.289, FPS), endFrame: secToFrame(69.742, FPS) },
  { word: "Ele", startFrame: secToFrame(70.021, FPS), endFrame: secToFrame(70.253, FPS) },
  { word: "não", startFrame: secToFrame(70.299, FPS), endFrame: secToFrame(70.439, FPS) },
  { word: "apagou", startFrame: secToFrame(70.473, FPS), endFrame: secToFrame(70.845, FPS) },
  { word: "nada.", startFrame: secToFrame(70.903, FPS), endFrame: secToFrame(71.437, FPS) },
  { word: "Só", startFrame: secToFrame(71.82, FPS), endFrame: secToFrame(71.971, FPS) },
  { word: "aprendeu", startFrame: secToFrame(71.994, FPS), endFrame: secToFrame(72.424, FPS) },
  { word: "onde", startFrame: secToFrame(72.517, FPS), endFrame: secToFrame(72.749, FPS) },
  { word: "guardar.", startFrame: secToFrame(72.795, FPS), endFrame: secToFrame(73.48, FPS) },
  { word: "A", startFrame: secToFrame(73.922, FPS), endFrame: secToFrame(73.98, FPS) },
  { word: "memória", startFrame: secToFrame(74.061, FPS), endFrame: secToFrame(74.421, FPS) },
  { word: "perfeita", startFrame: secToFrame(74.456, FPS), endFrame: secToFrame(75.001, FPS) },
  { word: "deixou", startFrame: secToFrame(75.059, FPS), endFrame: secToFrame(75.396, FPS) },
  { word: "de", startFrame: secToFrame(75.454, FPS), endFrame: secToFrame(75.524, FPS) },
  { word: "ser", startFrame: secToFrame(75.582, FPS), endFrame: secToFrame(75.733, FPS) },
  { word: "uma", startFrame: secToFrame(75.779, FPS), endFrame: secToFrame(75.907, FPS) },
  { word: "maldição", startFrame: secToFrame(75.953, FPS), endFrame: secToFrame(76.569, FPS) },
  { word: "e", startFrame: secToFrame(76.778, FPS), endFrame: secToFrame(76.894, FPS) },
  { word: "virou", startFrame: secToFrame(76.94, FPS), endFrame: secToFrame(77.207, FPS) },
  { word: "o", startFrame: secToFrame(77.288, FPS), endFrame: secToFrame(77.323, FPS) },
  { word: "maior", startFrame: secToFrame(77.381, FPS), endFrame: secToFrame(77.73, FPS) },
  { word: "ativo", startFrame: secToFrame(77.788, FPS), endFrame: secToFrame(78.206, FPS) },
  { word: "que", startFrame: secToFrame(78.252, FPS), endFrame: secToFrame(78.322, FPS) },
  { word: "ele", startFrame: secToFrame(78.345, FPS), endFrame: secToFrame(78.473, FPS) },
  { word: "tem.", startFrame: secToFrame(78.519, FPS), endFrame: secToFrame(78.984, FPS) },
  { word: "Parte", startFrame: secToFrame(79.425, FPS), endFrame: secToFrame(79.75, FPS) },
  { word: "3", startFrame: secToFrame(79.866, FPS), endFrame: secToFrame(80.04, FPS) },
  { word: "em", startFrame: secToFrame(80.121, FPS), endFrame: secToFrame(80.179, FPS) },
  { word: "breve", startFrame: secToFrame(80.214, FPS), endFrame: secToFrame(80.621, FPS) },
  { word: "—", startFrame: secToFrame(80.771, FPS), endFrame: secToFrame(80.899, FPS) },
  { word: "segue", startFrame: secToFrame(81.143, FPS), endFrame: secToFrame(81.48, FPS) },
  { word: "para", startFrame: secToFrame(81.526, FPS), endFrame: secToFrame(81.712, FPS) },
  { word: "não", startFrame: secToFrame(81.758, FPS), endFrame: secToFrame(81.863, FPS) },
  { word: "perder.", startFrame: secToFrame(81.898, FPS), endFrame: secToFrame(82.664, FPS) },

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

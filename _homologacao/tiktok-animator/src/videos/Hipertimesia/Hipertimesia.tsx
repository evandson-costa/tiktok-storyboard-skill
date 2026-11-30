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
import { SalaDeReunioes } from "../../components/Scenes/SalaDeReunioes";
import { Neuronio_Cena } from "../../components/Scenes/Neuronio";
import { Rua } from "../../components/Scenes/Rua";
import { CineticCaption, secToFrame } from "../../components/Caption/CineticCaption";

const FPS = 60;

// Estende o endFrame de cada palavra para fechar gaps > 18 frames (0,3 s),
// mantendo o gap mínimo de 18 frames entre o fim de uma palavra e o início da próxima.
function adjustGaps<T extends { startFrame: number; endFrame: number }>(arr: T[]): T[] {
  const MAX_GAP = 18;
  return arr.map((w, i) => {
    if (i < arr.length - 1) {
      const gap = arr[i + 1].startFrame - w.endFrame;
      if (gap > MAX_GAP) return { ...w, endFrame: arr[i + 1].startFrame - MAX_GAP };
    }
    return w;
  });
}

// Timestamps de cena (frames globais)
const T_AULA_START    = secToFrame(10.09, FPS);
const T_Q2A_START     = secToFrame(21.6,  FPS);
const T_CEREBRO_START = secToFrame(32.7,  FPS);
const T_Q2B_START     = secToFrame(38.5,  FPS);
const T_REUNIAO_START = secToFrame(48.68, FPS);
const T_RUA_START     = secToFrame(64.08, FPS);
const T_Q3_START      = secToFrame(73.8,  FPS);
const T_HOOK_START    = 5540;
const T_TOTAL         = T_HOOK_START + 90; // 1,5 s de card final

const rawWords = [
  { word: "E", startFrame: secToFrame(0.0, FPS), endFrame: secToFrame(0.093, FPS) },
  { word: "se", startFrame: secToFrame(0.163, FPS), endFrame: secToFrame(0.244, FPS) },
  { word: "tu", startFrame: secToFrame(0.29, FPS), endFrame: secToFrame(0.372, FPS) },
  { word: "acordasse", startFrame: secToFrame(0.418, FPS), endFrame: secToFrame(0.917, FPS) },
  { word: "amanhã", startFrame: secToFrame(0.94, FPS), endFrame: secToFrame(1.347, FPS), highlight: true },
  { word: "e", startFrame: secToFrame(1.451, FPS), endFrame: secToFrame(1.567, FPS) },
  { word: "nunca", startFrame: secToFrame(1.625, FPS), endFrame: secToFrame(1.869, FPS), highlight: true },
  { word: "mais", startFrame: secToFrame(1.904, FPS), endFrame: secToFrame(2.078, FPS) },
  { word: "esquecesse", startFrame: secToFrame(2.136, FPS), endFrame: secToFrame(2.589, FPS) },
  { word: "nada?", startFrame: secToFrame(2.635, FPS), endFrame: secToFrame(4.005, FPS) },
  { word: "Zé", startFrame: secToFrame(4.11, FPS), endFrame: secToFrame(4.238, FPS) },
  { word: "não", startFrame: secToFrame(4.331, FPS), endFrame: secToFrame(4.447, FPS) },
  { word: "estudou", startFrame: secToFrame(4.493, FPS), endFrame: secToFrame(4.807, FPS) },
  { word: "nada", startFrame: secToFrame(4.865, FPS), endFrame: secToFrame(5.097, FPS) },
  { word: "na", startFrame: secToFrame(5.132, FPS), endFrame: secToFrame(5.213, FPS) },
  { word: "véspera", startFrame: secToFrame(5.271, FPS), endFrame: secToFrame(5.631, FPS) },
  { word: "da", startFrame: secToFrame(5.666, FPS), endFrame: secToFrame(5.735, FPS) },
  { word: "prova.", startFrame: secToFrame(5.782, FPS), endFrame: secToFrame(6.327, FPS) },
  { word: "Dez", startFrame: secToFrame(6.653, FPS), endFrame: secToFrame(6.931, FPS) },
  { word: "anos", startFrame: secToFrame(7.024, FPS), endFrame: secToFrame(7.245, FPS) },
  { word: "de", startFrame: secToFrame(7.268, FPS), endFrame: secToFrame(7.314, FPS) },
  { word: "história.", startFrame: secToFrame(7.349, FPS), endFrame: secToFrame(7.988, FPS) },
  { word: "Numa", startFrame: secToFrame(8.197, FPS), endFrame: secToFrame(8.406, FPS) },
  { word: "folha", startFrame: secToFrame(8.475, FPS), endFrame: secToFrame(8.742, FPS) },
  { word: "em", startFrame: secToFrame(8.766, FPS), endFrame: secToFrame(8.812, FPS) },
  { word: "branco.", startFrame: secToFrame(8.87, FPS), endFrame: secToFrame(10.089, FPS) },
  { word: "fechou", startFrame: secToFrame(10.136, FPS), endFrame: secToFrame(10.472, FPS) },
  { word: "os", startFrame: secToFrame(10.495, FPS), endFrame: secToFrame(10.553, FPS) },
  { word: "olhos.", startFrame: secToFrame(10.67, FPS), endFrame: secToFrame(11.122, FPS) },
  { word: "E", startFrame: secToFrame(11.366, FPS), endFrame: secToFrame(11.482, FPS) },
  { word: "viu", startFrame: secToFrame(11.564, FPS), endFrame: secToFrame(11.691, FPS) },
  { word: "o", startFrame: secToFrame(11.738, FPS), endFrame: secToFrame(11.761, FPS) },
  { word: "professor", startFrame: secToFrame(11.807, FPS), endFrame: secToFrame(12.237, FPS) },
  { word: "escrevendo", startFrame: secToFrame(12.283, FPS), endFrame: secToFrame(12.736, FPS) },
  { word: "no", startFrame: secToFrame(12.783, FPS), endFrame: secToFrame(12.841, FPS) },
  { word: "quadro.", startFrame: secToFrame(12.887, FPS), endFrame: secToFrame(13.421, FPS) },
  { word: "Exatamente.", startFrame: secToFrame(14.013, FPS), endFrame: secToFrame(15.058, FPS) },
  { word: "Em", startFrame: secToFrame(15.488, FPS), endFrame: secToFrame(15.627, FPS) },
  { word: "2017.", startFrame: secToFrame(15.673, FPS), endFrame: secToFrame(17.822, FPS) },
  { word: "tudo.", startFrame: secToFrame(17.88, FPS), endFrame: secToFrame(18.379, FPS) },
  { word: "Dez.", startFrame: secToFrame(18.808, FPS), endFrame: secToFrame(19.447, FPS) },
  { word: "Sem", startFrame: secToFrame(20.039, FPS), endFrame: secToFrame(20.271, FPS) },
  { word: "abrir", startFrame: secToFrame(20.329, FPS), endFrame: secToFrame(20.562, FPS) },
  { word: "um", startFrame: secToFrame(20.62, FPS), endFrame: secToFrame(20.666, FPS) },
  { word: "livro.", startFrame: secToFrame(20.724, FPS), endFrame: secToFrame(21.618, FPS) },
  { word: "existe.", startFrame: secToFrame(21.641, FPS), endFrame: secToFrame(22.268, FPS) },
  { word: "Chama", startFrame: secToFrame(22.86, FPS), endFrame: secToFrame(23.267, FPS) },
  { word: "Hipertimesia.", startFrame: secToFrame(23.336, FPS), endFrame: secToFrame(24.509, FPS), highlight: true },
  { word: "Menos", startFrame: secToFrame(25.101, FPS), endFrame: secToFrame(25.426, FPS) },
  { word: "de", startFrame: secToFrame(25.473, FPS), endFrame: secToFrame(25.542, FPS) },
  { word: "cem", startFrame: secToFrame(25.623, FPS), endFrame: secToFrame(25.809, FPS) },
  { word: "pessoas", startFrame: secToFrame(25.856, FPS), endFrame: secToFrame(26.285, FPS) },
  { word: "no", startFrame: secToFrame(26.32, FPS), endFrame: secToFrame(26.378, FPS) },
  { word: "mundo", startFrame: secToFrame(26.425, FPS), endFrame: secToFrame(26.668, FPS) },
  { word: "têm.", startFrame: secToFrame(26.715, FPS), endFrame: secToFrame(27.632, FPS) },
  { word: "tem", startFrame: secToFrame(27.69, FPS), endFrame: secToFrame(27.887, FPS) },
  { word: "consegue", startFrame: secToFrame(27.957, FPS), endFrame: secToFrame(28.305, FPS) },
  { word: "lembrar", startFrame: secToFrame(28.329, FPS), endFrame: secToFrame(28.677, FPS) },
  { word: "de", startFrame: secToFrame(28.735, FPS), endFrame: secToFrame(28.805, FPS) },
  { word: "qualquer", startFrame: secToFrame(28.851, FPS), endFrame: secToFrame(29.153, FPS) },
  { word: "dia", startFrame: secToFrame(29.223, FPS), endFrame: secToFrame(29.327, FPS) },
  { word: "da", startFrame: secToFrame(29.362, FPS), endFrame: secToFrame(29.443, FPS) },
  { word: "vida,", startFrame: secToFrame(29.501, FPS), endFrame: secToFrame(29.989, FPS) },
  { word: "com", startFrame: secToFrame(30.105, FPS), endFrame: secToFrame(30.256, FPS) },
  { word: "data,", startFrame: secToFrame(30.302, FPS), endFrame: secToFrame(30.825, FPS) },
  { word: "hora", startFrame: secToFrame(30.906, FPS), endFrame: secToFrame(31.301, FPS) },
  { word: "e", startFrame: secToFrame(31.359, FPS), endFrame: secToFrame(31.475, FPS) },
  { word: "emoção.", startFrame: secToFrame(31.498, FPS), endFrame: secToFrame(32.706, FPS) },
  { word: "hipocampo", startFrame: secToFrame(32.752, FPS), endFrame: secToFrame(33.321, FPS) },
  { word: "codifica", startFrame: secToFrame(33.367, FPS), endFrame: secToFrame(33.855, FPS) },
  { word: "o", startFrame: secToFrame(33.878, FPS), endFrame: secToFrame(33.913, FPS) },
  { word: "evento.", startFrame: secToFrame(33.959, FPS), endFrame: secToFrame(34.586, FPS) },
  { word: "A", startFrame: secToFrame(34.969, FPS), endFrame: secToFrame(35.074, FPS) },
  { word: "amígdala", startFrame: secToFrame(35.155, FPS), endFrame: secToFrame(35.666, FPS) },
  { word: "registra", startFrame: secToFrame(35.782, FPS), endFrame: secToFrame(36.339, FPS) },
  { word: "o", startFrame: secToFrame(36.363, FPS), endFrame: secToFrame(36.386, FPS) },
  { word: "quanto", startFrame: secToFrame(36.444, FPS), endFrame: secToFrame(36.734, FPS) },
  { word: "aquilo", startFrame: secToFrame(36.757, FPS), endFrame: secToFrame(37.001, FPS) },
  { word: "mexeu", startFrame: secToFrame(37.036, FPS), endFrame: secToFrame(37.326, FPS) },
  { word: "com", startFrame: secToFrame(37.373, FPS), endFrame: secToFrame(37.466, FPS) },
  { word: "você.", startFrame: secToFrame(37.512, FPS), endFrame: secToFrame(38.487, FPS) },
  { word: "cérebro", startFrame: secToFrame(38.58, FPS), endFrame: secToFrame(38.998, FPS) },
  { word: "normal", startFrame: secToFrame(39.045, FPS), endFrame: secToFrame(39.486, FPS) },
  { word: "joga", startFrame: secToFrame(39.544, FPS), endFrame: secToFrame(39.788, FPS) },
  { word: "fora", startFrame: secToFrame(39.857, FPS), endFrame: secToFrame(40.159, FPS) },
  { word: "o", startFrame: secToFrame(40.182, FPS), endFrame: secToFrame(40.206, FPS) },
  { word: "que", startFrame: secToFrame(40.252, FPS), endFrame: secToFrame(40.333, FPS) },
  { word: "parece", startFrame: secToFrame(40.38, FPS), endFrame: secToFrame(40.728, FPS) },
  { word: "inútil.", startFrame: secToFrame(40.763, FPS), endFrame: secToFrame(41.413, FPS) },
  { word: "É", startFrame: secToFrame(42.017, FPS), endFrame: secToFrame(42.086, FPS) },
  { word: "uma", startFrame: secToFrame(42.133, FPS), endFrame: secToFrame(42.237, FPS) },
  { word: "feature,", startFrame: secToFrame(42.319, FPS), endFrame: secToFrame(42.864, FPS) },
  { word: "não", startFrame: secToFrame(43.073, FPS), endFrame: secToFrame(43.236, FPS) },
  { word: "um", startFrame: secToFrame(43.259, FPS), endFrame: secToFrame(43.305, FPS) },
  { word: "bug.", startFrame: secToFrame(43.363, FPS), endFrame: secToFrame(44.408, FPS) },
  { word: "Zé", startFrame: secToFrame(44.524, FPS), endFrame: secToFrame(44.699, FPS) },
  { word: "não", startFrame: secToFrame(44.768, FPS), endFrame: secToFrame(44.849, FPS) },
  { word: "joga", startFrame: secToFrame(44.896, FPS), endFrame: secToFrame(45.117, FPS) },
  { word: "fora", startFrame: secToFrame(45.175, FPS), endFrame: secToFrame(45.453, FPS) },
  { word: "nada.", startFrame: secToFrame(45.511, FPS), endFrame: secToFrame(46.034, FPS) },
  { word: "A", startFrame: secToFrame(46.278, FPS), endFrame: secToFrame(46.359, FPS) },
  { word: "pasta", startFrame: secToFrame(46.428, FPS), endFrame: secToFrame(46.707, FPS) },
  { word: "dele", startFrame: secToFrame(46.765, FPS), endFrame: secToFrame(46.974, FPS) },
  { word: "nunca", startFrame: secToFrame(47.032, FPS), endFrame: secToFrame(47.288, FPS), highlight: true },
  { word: "deleta.", startFrame: secToFrame(47.334, FPS), endFrame: secToFrame(48.623, FPS) },
  { word: "meses", startFrame: secToFrame(48.681, FPS), endFrame: secToFrame(48.959, FPS) },
  { word: "depois,", startFrame: secToFrame(49.006, FPS), endFrame: secToFrame(49.54, FPS) },
  { word: "reunião", startFrame: secToFrame(49.621, FPS), endFrame: secToFrame(49.993, FPS) },
  { word: "de", startFrame: secToFrame(50.039, FPS), endFrame: secToFrame(50.086, FPS) },
  { word: "negócios.", startFrame: secToFrame(50.132, FPS), endFrame: secToFrame(50.945, FPS) },
  { word: "O", startFrame: secToFrame(51.328, FPS), endFrame: secToFrame(51.421, FPS) },
  { word: "cara", startFrame: secToFrame(51.49, FPS), endFrame: secToFrame(51.688, FPS) },
  { word: "do", startFrame: secToFrame(51.723, FPS), endFrame: secToFrame(51.792, FPS) },
  { word: "outro", startFrame: secToFrame(51.827, FPS), endFrame: secToFrame(52.036, FPS) },
  { word: "lado", startFrame: secToFrame(52.082, FPS), endFrame: secToFrame(52.372, FPS) },
  { word: "disse", startFrame: secToFrame(52.419, FPS), endFrame: secToFrame(52.628, FPS) },
  { word: "que", startFrame: secToFrame(52.674, FPS), endFrame: secToFrame(52.744, FPS) },
  { word: "não", startFrame: secToFrame(52.79, FPS), endFrame: secToFrame(52.895, FPS) },
  { word: "falou", startFrame: secToFrame(52.941, FPS), endFrame: secToFrame(53.197, FPS) },
  { word: "isso.", startFrame: secToFrame(53.243, FPS), endFrame: secToFrame(54.439, FPS) },
  { word: "Zé", startFrame: secToFrame(54.555, FPS), endFrame: secToFrame(54.671, FPS) },
  { word: "fechou", startFrame: secToFrame(54.729, FPS), endFrame: secToFrame(54.996, FPS) },
  { word: "os", startFrame: secToFrame(55.02, FPS), endFrame: secToFrame(55.078, FPS) },
  { word: "olhos", startFrame: secToFrame(55.17, FPS), endFrame: secToFrame(55.403, FPS) },
  { word: "um", startFrame: secToFrame(55.472, FPS), endFrame: secToFrame(55.53, FPS) },
  { word: "segundo.", startFrame: secToFrame(55.577, FPS), endFrame: secToFrame(56.273, FPS) },
  { word: "Rebobinou", startFrame: secToFrame(56.598, FPS), endFrame: secToFrame(57.121, FPS) },
  { word: "para", startFrame: secToFrame(57.179, FPS), endFrame: secToFrame(57.353, FPS) },
  { word: "o", startFrame: secToFrame(57.376, FPS), endFrame: secToFrame(57.4, FPS) },
  { word: "dia", startFrame: secToFrame(57.458, FPS), endFrame: secToFrame(57.667, FPS) },
  { word: "três", startFrame: secToFrame(57.748, FPS), endFrame: secToFrame(58.073, FPS) },
  { word: "de", startFrame: secToFrame(58.119, FPS), endFrame: secToFrame(58.177, FPS) },
  { word: "setembro.", startFrame: secToFrame(58.224, FPS), endFrame: secToFrame(58.967, FPS) },
  { word: "Dezenove", startFrame: secToFrame(59.292, FPS), endFrame: secToFrame(59.884, FPS) },
  { word: "horas", startFrame: secToFrame(59.907, FPS), endFrame: secToFrame(60.256, FPS) },
  { word: "e", startFrame: secToFrame(60.372, FPS), endFrame: secToFrame(60.465, FPS) },
  { word: "quarenta", startFrame: secToFrame(60.511, FPS), endFrame: secToFrame(60.894, FPS) },
  { word: "e", startFrame: secToFrame(60.929, FPS), endFrame: secToFrame(60.952, FPS) },
  { word: "dois", startFrame: secToFrame(60.987, FPS), endFrame: secToFrame(61.184, FPS) },
  { word: "minutos.", startFrame: secToFrame(61.231, FPS), endFrame: secToFrame(62.345, FPS) },
  { word: "cara", startFrame: secToFrame(62.438, FPS), endFrame: secToFrame(62.682, FPS) },
  { word: "calou", startFrame: secToFrame(62.729, FPS), endFrame: secToFrame(62.961, FPS) },
  { word: "a", startFrame: secToFrame(63.007, FPS), endFrame: secToFrame(63.03, FPS) },
  { word: "boca.", startFrame: secToFrame(63.088, FPS), endFrame: secToFrame(64.075, FPS) },
  { word: "Zé", startFrame: secToFrame(64.191, FPS), endFrame: secToFrame(64.307, FPS) },
  { word: "chegou", startFrame: secToFrame(64.354, FPS), endFrame: secToFrame(64.633, FPS) },
  { word: "numa", startFrame: secToFrame(64.679, FPS), endFrame: secToFrame(64.865, FPS) },
  { word: "cidade", startFrame: secToFrame(64.911, FPS), endFrame: secToFrame(65.329, FPS) },
  { word: "que", startFrame: secToFrame(65.387, FPS), endFrame: secToFrame(65.468, FPS) },
  { word: "nunca", startFrame: secToFrame(65.527, FPS), endFrame: secToFrame(65.747, FPS), highlight: true },
  { word: "tinha", startFrame: secToFrame(65.782, FPS), endFrame: secToFrame(65.968, FPS) },
  { word: "pisado.", startFrame: secToFrame(66.014, FPS), endFrame: secToFrame(66.711, FPS) },
  { word: "Mas", startFrame: secToFrame(67.036, FPS), endFrame: secToFrame(67.233, FPS) },
  { word: "viu", startFrame: secToFrame(67.291, FPS), endFrame: secToFrame(67.431, FPS) },
  { word: "essa", startFrame: secToFrame(67.489, FPS), endFrame: secToFrame(67.651, FPS) },
  { word: "rua", startFrame: secToFrame(67.698, FPS), endFrame: secToFrame(67.895, FPS) },
  { word: "numa", startFrame: secToFrame(67.93, FPS), endFrame: secToFrame(68.104, FPS) },
  { word: "foto", startFrame: secToFrame(68.174, FPS), endFrame: secToFrame(68.487, FPS) },
  { word: "dois", startFrame: secToFrame(68.545, FPS), endFrame: secToFrame(68.754, FPS) },
  { word: "anos", startFrame: secToFrame(68.835, FPS), endFrame: secToFrame(69.021, FPS) },
  { word: "atrás.", startFrame: secToFrame(69.091, FPS), endFrame: secToFrame(69.729, FPS) },
  { word: "Por", startFrame: secToFrame(70.113, FPS), endFrame: secToFrame(70.298, FPS) },
  { word: "dois", startFrame: secToFrame(70.368, FPS), endFrame: secToFrame(70.554, FPS) },
  { word: "segundos.", startFrame: secToFrame(70.577, FPS), endFrame: secToFrame(72.005, FPS) },
  { word: "no", startFrame: secToFrame(72.051, FPS), endFrame: secToFrame(72.121, FPS) },
  { word: "destino.", startFrame: secToFrame(72.167, FPS), endFrame: secToFrame(72.887, FPS) },
  { word: "Sem", startFrame: secToFrame(73.201, FPS), endFrame: secToFrame(73.41, FPS) },
  { word: "Google", startFrame: secToFrame(73.468, FPS), endFrame: secToFrame(73.746, FPS) },
  { word: "Maps.", startFrame: secToFrame(73.793, FPS), endFrame: secToFrame(74.931, FPS) },
  { word: "problema.", startFrame: secToFrame(75.0, FPS), endFrame: secToFrame(76.126, FPS) },
  { word: "lembra", startFrame: secToFrame(76.173, FPS), endFrame: secToFrame(76.475, FPS) },
  { word: "de", startFrame: secToFrame(76.521, FPS), endFrame: secToFrame(76.614, FPS) },
  { word: "cada", startFrame: secToFrame(76.672, FPS), endFrame: secToFrame(76.951, FPS) },
  { word: "momento", startFrame: secToFrame(76.986, FPS), endFrame: secToFrame(77.45, FPS) },
  { word: "de", startFrame: secToFrame(77.496, FPS), endFrame: secToFrame(77.543, FPS) },
  { word: "vergonha.", startFrame: secToFrame(77.589, FPS), endFrame: secToFrame(78.298, FPS) },
  { word: "De", startFrame: secToFrame(78.623, FPS), endFrame: secToFrame(78.739, FPS) },
  { word: "cada", startFrame: secToFrame(78.785, FPS), endFrame: secToFrame(79.041, FPS) },
  { word: "briga.", startFrame: secToFrame(79.087, FPS), endFrame: secToFrame(79.633, FPS) },
  { word: "Com", startFrame: secToFrame(79.876, FPS), endFrame: secToFrame(80.016, FPS) },
  { word: "a", startFrame: secToFrame(80.074, FPS), endFrame: secToFrame(80.097, FPS) },
  { word: "fala", startFrame: secToFrame(80.155, FPS), endFrame: secToFrame(80.364, FPS) },
  { word: "exata.", startFrame: secToFrame(80.387, FPS), endFrame: secToFrame(81.432, FPS) },
  { word: "cada", startFrame: secToFrame(81.479, FPS), endFrame: secToFrame(81.699, FPS) },
  { word: "dia", startFrame: secToFrame(81.757, FPS), endFrame: secToFrame(81.873, FPS) },
  { word: "ruim.", startFrame: secToFrame(81.92, FPS), endFrame: secToFrame(82.431, FPS) },
  { word: "Com", startFrame: secToFrame(82.674, FPS), endFrame: secToFrame(82.814, FPS) },
  { word: "detalhe.", startFrame: secToFrame(82.86, FPS), endFrame: secToFrame(83.499, FPS) },
  { word: "Sem", startFrame: secToFrame(83.882, FPS), endFrame: secToFrame(84.091, FPS) },
  { word: "opção", startFrame: secToFrame(84.149, FPS), endFrame: secToFrame(84.555, FPS) },
  { word: "de", startFrame: secToFrame(84.602, FPS), endFrame: secToFrame(84.66, FPS) },
  { word: "deletar.", startFrame: secToFrame(84.718, FPS), endFrame: secToFrame(86.099, FPS) },
  { word: "tem", startFrame: secToFrame(86.157, FPS), endFrame: secToFrame(86.343, FPS) },
  { word: "ctrl+Z.", startFrame: secToFrame(86.378, FPS), endFrame: secToFrame(88.049, FPS), highlight: true },
  { word: "aí,", startFrame: secToFrame(88.073, FPS), endFrame: secToFrame(88.526, FPS) },
  { word: "que", startFrame: secToFrame(88.642, FPS), endFrame: secToFrame(88.734, FPS) },
  { word: "na", startFrame: secToFrame(88.781, FPS), endFrame: secToFrame(88.851, FPS) },
  { word: "parte", startFrame: secToFrame(88.92, FPS), endFrame: secToFrame(89.187, FPS) },
  { word: "dois,", startFrame: secToFrame(89.234, FPS), endFrame: secToFrame(89.582, FPS) },
  { word: "o", startFrame: secToFrame(89.663, FPS), endFrame: secToFrame(89.721, FPS) },
  { word: "Zé", startFrame: secToFrame(89.779, FPS), endFrame: secToFrame(89.872, FPS) },
  { word: "descobre", startFrame: secToFrame(89.93, FPS), endFrame: secToFrame(90.395, FPS) },
  { word: "como", startFrame: secToFrame(90.441, FPS), endFrame: secToFrame(90.639, FPS) },
  { word: "usar", startFrame: secToFrame(90.662, FPS), endFrame: secToFrame(90.882, FPS) },
  { word: "isso", startFrame: secToFrame(90.94, FPS), endFrame: secToFrame(91.08, FPS) },
  { word: "sem", startFrame: secToFrame(91.126, FPS), endFrame: secToFrame(91.277, FPS) },
  { word: "enlouquecer.", startFrame: secToFrame(91.3, FPS), endFrame: secToFrame(92.276, FPS) },
];

// Aplica ajuste de gaps: estende endFrame para max 18 frames antes da próxima palavra
const words = adjustGaps(rawWords);

// ─── Zoom cíclico para cenas do Quarto ───────────────────────────────────────

const ZOOM_CONFIGS = [
  { zoomIn: 0.10, posX:  0.00, posY: -0.40 },
  { zoomIn: 0.38, posX:  0.28, posY: -0.20 },
  { zoomIn: 0.20, posX: -0.22, posY: -0.50 },
  { zoomIn: 0.44, posX:  0.00, posY: -0.12 },
  { zoomIn: 0.26, posX:  0.18, posY: -0.35 },
];
const ZOOM_CYCLE  = 240; // 4 s a 60 fps
const ZOOM_TRANS  = 30;  // 0,5 s de transição suave

function computeZoomCycle(frame: number) {
  const seg  = Math.floor(frame / ZOOM_CYCLE);
  const sf   = frame % ZOOM_CYCLE;
  const from = ZOOM_CONFIGS[seg % ZOOM_CONFIGS.length];
  const to   = ZOOM_CONFIGS[(seg + 1) % ZOOM_CONFIGS.length];
  const t    = sf >= ZOOM_CYCLE - ZOOM_TRANS
    ? (sf - (ZOOM_CYCLE - ZOOM_TRANS)) / ZOOM_TRANS
    : 0;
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

// ─── Gancho Parte 2 ──────────────────────────────────────────────────────────
function HookParte2() {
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
        <div style={{
          opacity: labelOp,
          transform: `translateY(${labelY}px)`,
          fontSize: 18 * s, letterSpacing: 10 * s, fontWeight: 700,
          color: "#5590E8", fontFamily: "Arial, sans-serif",
          textTransform: "uppercase", marginBottom: 10 * s,
        }}>
          EM BREVE
        </div>

        <div style={{
          opacity: titleOp,
          transform: `scale(${titleScale})`,
          fontSize: 108 * s, fontWeight: 900, lineHeight: 1,
          color: "#FFFFFF", fontFamily: "'Arial Black', Arial, sans-serif",
          letterSpacing: -3 * s,
        }}>
          PARTE 2
        </div>

        <div style={{
          opacity: subtitleOp,
          fontSize: 22 * s, color: "#99bbff", lineHeight: 1.55,
          fontFamily: "Arial, sans-serif", textAlign: "center",
          maxWidth: 400 * s, marginTop: 18 * s,
        }}>
          Como usar a memória perfeita<br />sem enlouquecer
        </div>

        <div style={{
          opacity: ctaOp, marginTop: 52 * s,
          display: "flex", flexDirection: "column", alignItems: "center", gap: 6 * s,
          transform: `translateY(${arrowY}px)`,
        }}>
          <div style={{ fontSize: 34 * s, color: "#FFD700" }}>↑</div>
          <div style={{
            fontSize: 17 * s, fontWeight: 700, letterSpacing: 2 * s,
            color: "#FFD700", fontFamily: "Arial, sans-serif",
            textTransform: "uppercase",
          }}>
            Segue para não perder
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
}

function SceneFade({ children }: { children: React.ReactNode }) {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 8], [0, 1], { extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ opacity }}>{children}</AbsoluteFill>;
}

export const Hipertimesia: React.FC = () => {
  return (
    <AbsoluteFill style={{ background: "#1a1a2e" }}>
      <Audio src={staticFile("hipertimesia.mp3")} />

      {/* CENA 1 — Quarto: gancho + véspera da prova */}
      <Sequence from={0} durationInFrames={T_AULA_START}>
        <SceneFade>
          <DynamicQuarto zeAnimation="idle" zeScale={0.85} baseFOV={65} />
        </SceneFade>
      </Sequence>

      {/* CENA 2 — Sala de aula: flashback do professor no quadro */}
      <Sequence from={T_AULA_START} durationInFrames={T_Q2A_START - T_AULA_START}>
        <SceneFade>
          <SalaDeAula zeAnimation="nodding" />
        </SceneFade>
      </Sequence>

      {/* CENA 3 — Quarto: hiperthymesia, cem pessoas, quem tem lembra */}
      <Sequence from={T_Q2A_START} durationInFrames={T_CEREBRO_START - T_Q2A_START}>
        <SceneFade>
          <DynamicQuarto zeAnimation="thinking" zeScale={0.85} baseFOV={62} />
        </SceneFade>
      </Sequence>

      {/* CENA 4 — Neurônio: hipocampo + amígdala */}
      <Sequence from={T_CEREBRO_START} durationInFrames={T_Q2B_START - T_CEREBRO_START}>
        <SceneFade>
          <Neuronio_Cena />
        </SceneFade>
      </Sequence>

      {/* CENA 5 — Quarto: feature não bug, pasta nunca deleta */}
      <Sequence from={T_Q2B_START} durationInFrames={T_REUNIAO_START - T_Q2B_START}>
        <SceneFade>
          <DynamicQuarto zeAnimation="idle" zeScale={0.85} baseFOV={63} />
        </SceneFade>
      </Sequence>

      {/* CENA 6 — Sala de reuniões: confronto do negócio */}
      <Sequence from={T_REUNIAO_START} durationInFrames={T_RUA_START - T_REUNIAO_START}>
        <SceneFade>
          <SalaDeReunioes zeAnimation="thinking" />
        </SceneFade>
      </Sequence>

      {/* CENA 7 — Rua: chegou numa cidade que nunca tinha pisado */}
      <Sequence from={T_RUA_START} durationInFrames={T_Q3_START - T_RUA_START}>
        <SceneFade>
          <Rua />
        </SceneFade>
      </Sequence>

      {/* CENA 8 — Quarto: problema + ctrl+Z + CTA */}
      <Sequence from={T_Q3_START} durationInFrames={T_HOOK_START - T_Q3_START}>
        <SceneFade>
          <DynamicQuarto zeAnimation="surprised" zeScale={0.85} baseFOV={60} />
        </SceneFade>
      </Sequence>

      {/* Legendas cinéticas — sempre por cima, usando frame global */}
      {/* bottomOffset=430 → ~78% a partir do topo em 1920px (abaixo do queixo) */}
      <CineticCaption words={words} fontSize={80} bottomOffset={430} />

      {/* GANCHO PARTE 2 — overlay escuro + título, cobre tudo */}
      <Sequence from={T_HOOK_START} durationInFrames={T_TOTAL - T_HOOK_START}>
        <HookParte2 />
      </Sequence>
    </AbsoluteFill>
  );
};

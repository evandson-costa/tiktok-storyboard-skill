// Narração gerada via gTTS + Whisper — substitua pelo ElevenLabs depois
// Arquivo: public/homologacaov1.mp3

import { Audio, staticFile } from 'remotion';
import { CineticCaption, secToFrame } from '../../components/Caption/CineticCaption';

const FPS = 60;

const words = [
  { word: "O", startFrame: secToFrame(0.0, FPS), endFrame: secToFrame(0.22, FPS) },
  { word: "seu", startFrame: secToFrame(0.22, FPS), endFrame: secToFrame(0.46, FPS) },
  { word: "cérebro", startFrame: secToFrame(0.46, FPS), endFrame: secToFrame(1.16, FPS) },
  { word: "toma", startFrame: secToFrame(1.16, FPS), endFrame: secToFrame(1.5, FPS) },
  { word: "decisões", startFrame: secToFrame(1.5, FPS), endFrame: secToFrame(2.34, FPS) },
  { word: "antes", startFrame: secToFrame(2.34, FPS), endFrame: secToFrame(2.76, FPS) },
  { word: "de", startFrame: secToFrame(2.76, FPS), endFrame: secToFrame(3.0, FPS) },
  { word: "você", startFrame: secToFrame(3.0, FPS), endFrame: secToFrame(3.34, FPS) },
  { word: "perceber.", startFrame: secToFrame(3.34, FPS), endFrame: secToFrame(4.02, FPS) },
  { word: "Os", startFrame: secToFrame(4.76, FPS), endFrame: secToFrame(4.96, FPS) },
  { word: "neurotransmissores", startFrame: secToFrame(4.96, FPS), endFrame: secToFrame(6.24, FPS) },
  { word: "ativam", startFrame: secToFrame(6.24, FPS), endFrame: secToFrame(7.0, FPS) },
  { word: "padrões", startFrame: secToFrame(7.0, FPS), endFrame: secToFrame(7.7, FPS) },
  { word: "sem", startFrame: secToFrame(7.7, FPS), endFrame: secToFrame(8.0, FPS) },
  { word: "que", startFrame: secToFrame(8.0, FPS), endFrame: secToFrame(8.2, FPS) },
  { word: "a", startFrame: secToFrame(8.2, FPS), endFrame: secToFrame(8.3, FPS) },
  { word: "consciência", startFrame: secToFrame(8.3, FPS), endFrame: secToFrame(9.08, FPS) },
  { word: "intervenha.", startFrame: secToFrame(9.08, FPS), endFrame: secToFrame(10.1, FPS) },
  { word: "Mas", startFrame: secToFrame(10.46, FPS), endFrame: secToFrame(10.82, FPS) },
  { word: "você", startFrame: secToFrame(10.82, FPS), endFrame: secToFrame(11.22, FPS) },
  { word: "pode", startFrame: secToFrame(11.22, FPS), endFrame: secToFrame(11.62, FPS) },
  { word: "reprogramar", startFrame: secToFrame(11.62, FPS), endFrame: secToFrame(12.64, FPS) },
  { word: "isso.", startFrame: secToFrame(12.64, FPS), endFrame: secToFrame(13.08, FPS) },
];

// No return da composição:
// <Audio src={staticFile('homologacaov1.mp3')} />
// <CineticCaption words={words} />
import React from "react";
import { Composition } from "remotion";
import { TesteCena } from "./videos/TesteCena/TesteCena";
import { Hipertimesia } from "./videos/Hipertimesia/Hipertimesia";
import { OArquivoMorto } from "./videos/OArquivoMorto/OArquivoMorto";
import { OArquivoMortoV2 } from "./videos/OArquivoMortoV2/OArquivoMortoV2";
import { HomologacaoV1 } from "./videos/HomologacaoV1/HomologacaoV1";

// Composições disponíveis
// Formato TikTok: 576x1024, 60fps
export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="TesteCena"
        component={TesteCena}
        durationInFrames={300}
        fps={60}
        width={576}
        height={1024}
      />
      <Composition
        id="Hipertimesia"
        component={Hipertimesia}
        durationInFrames={5630}
        fps={60}
        width={1080}
        height={1920}
      />
      <Composition
        id="OArquivoMorto"
        component={OArquivoMorto}
        durationInFrames={4452}
        fps={60}
        width={1080}
        height={1920}
      />
      <Composition
        id="OArquivoMortoV2"
        component={OArquivoMortoV2}
        durationInFrames={4452}
        fps={60}
        width={1080}
        height={1920}
      />
      <Composition
        id="HomologacaoV1"
        component={HomologacaoV1}
        durationInFrames={1140}
        fps={60}
        width={1080}
        height={1920}
      />
    </>
  );
};

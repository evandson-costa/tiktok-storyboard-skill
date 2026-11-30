import React from "react";
import { ThreeCanvas } from "@remotion/three";
import { useCurrentFrame, useVideoConfig, staticFile } from "remotion";
import { Ze } from "../Ze/Ze";

// Cena: Rua — dia, colorida, com carros e detalhes urbanos

function Carro({ x, z, color, rotation = 0 }: { x: number; z: number; color: string; rotation?: number }) {
  return (
    <group position={[x, -1.72, z]} rotation={[0, rotation, 0]}>
      {/* Carroceria */}
      <mesh position={[0, 0.14, 0]}>
        <boxGeometry args={[0.52, 0.28, 1.0]} />
        <meshToonMaterial color={color} />
      </mesh>
      {/* Teto */}
      <mesh position={[0, 0.36, 0.05]}>
        <boxGeometry args={[0.44, 0.22, 0.56]} />
        <meshToonMaterial color={color} />
      </mesh>
      {/* Para-brisa */}
      <mesh position={[0, 0.36, 0.3]}>
        <boxGeometry args={[0.42, 0.18, 0.04]} />
        <meshToonMaterial color="#aaddff" />
      </mesh>
      {/* Vidro traseiro */}
      <mesh position={[0, 0.36, -0.22]}>
        <boxGeometry args={[0.42, 0.18, 0.04]} />
        <meshToonMaterial color="#aaddff" />
      </mesh>
      {/* Rodas */}
      {([-0.28, 0.28] as number[]).flatMap((rx) =>
        ([-0.36, 0.36] as number[]).map((rz, i) => (
          <mesh key={`${rx}-${i}`} position={[rx, -0.02, rz]} rotation={[0, 0, Math.PI / 2]}>
            <cylinderGeometry args={[0.11, 0.11, 0.1, 10]} />
            <meshToonMaterial color="#222222" />
          </mesh>
        ))
      )}
      {/* Farol */}
      <mesh position={[0, 0.12, 0.52]}>
        <boxGeometry args={[0.3, 0.1, 0.04]} />
        <meshToonMaterial color="#fffde0" emissive="#fffde0" emissiveIntensity={0.5} />
      </mesh>
    </group>
  );
}


export function Rua({ zeAnimation = "idle" as const }: {
  zeAnimation?: "idle" | "nodding" | "surprised" | "thinking" | "pointing";
}) {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  // Carros se movendo
  const carMove1 = ((frame * 0.025) % 10) - 2;
  const carMove2 = (((frame * 0.018) + 4) % 10) - 2;
  const carMove3 = ((frame * 0.03) % 10) - 3;

  const fov = 55;

  return (
    <div style={{
      width, height,
      backgroundImage: `url(${staticFile("images/rua_bg.png")})`,
      backgroundSize: "cover",
      backgroundPosition: "center",
    }}>
      <ThreeCanvas
        width={width}
        height={height}
        camera={{ position: [0, 0.2, 5.0], fov }}
        gl={{ antialias: true, alpha: true }}
      >
        {/* Iluminação solar diurna */}
        <ambientLight intensity={0.7} color="#fff8f0" />
        <directionalLight position={[3, 8, 4]} intensity={1.4} color="#fff5d0" castShadow />
        <directionalLight position={[-4, 4, 2]} intensity={0.4} color="#c0d8ff" />

        {/* Piso — ancora os carros no plano correto */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -2.1, 2]}>
          <planeGeometry args={[6, 6]} />
          <meshToonMaterial color="#888899" transparent opacity={0.0} />
        </mesh>

        {/* CARROS em movimento */}
        {/* Faixa direita — vindo de baixo */}
        <Carro x={0.6} z={carMove1 * 1.2 - 2} color="#e84040" />
        {/* Faixa esquerda — vindo de cima */}
        <Carro x={-0.6} z={-carMove2 * 1.2 + 3} color="#4080e0" rotation={Math.PI} />
        {/* Segundo carro faixa direita (atrás) */}
        <Carro x={0.6} z={carMove3 * 1.2 - 1} color="#f0c030" />

        {/* Zé em primeiro plano — rua como cenário atrás */}
        <group position={[0, -0.7, 1.4]}>
          <Ze posX={0} posY={0} posZ={0} scale={0.82} animation={zeAnimation} />
        </group>
      </ThreeCanvas>
    </div>
  );
}

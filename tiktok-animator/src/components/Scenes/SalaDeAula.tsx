import React from "react";
import { ThreeCanvas } from "@remotion/three";
import { useCurrentFrame, useVideoConfig, staticFile } from "remotion";
import { Ze } from "../Ze/Ze";

// Cena: Sala de aula — memória do Zé, iluminação quente/sépia
// Usado no flashback: "Ele fechou os olhos. E viu o professor escrevendo no quadro."

interface SalaDeAulaProps {
  zeAnimation?: "idle" | "nodding" | "surprised" | "thinking" | "pointing";
}

function Quadronegro() {
  return (
    <group position={[0, 0.6, -3.9]}>
      {/* Moldura */}
      <mesh>
        <boxGeometry args={[4.2, 2.6, 0.1]} />
        <meshToonMaterial color="#3d2b1f" />
      </mesh>
      {/* Superfície verde */}
      <mesh position={[0, 0, 0.06]}>
        <boxGeometry args={[3.9, 2.3, 0.02]} />
        <meshToonMaterial color="#2a5c41" />
      </mesh>
      {/* Linhas de giz */}
      {[
        { x: -0.9, y: 0.5, w: 1.4 },
        { x: 0.4, y: 0.5, w: 0.9 },
        { x: -0.6, y: 0.1, w: 1.8 },
        { x: 0.5, y: -0.3, w: 1.0 },
        { x: -1.1, y: -0.3, w: 0.7 },
      ].map((line, i) => (
        <mesh key={i} position={[line.x, line.y, 0.09]}>
          <boxGeometry args={[line.w, 0.045, 0.01]} />
          <meshToonMaterial color="#f0ebe1" />
        </mesh>
      ))}
    </group>
  );
}

function Professor({ frame }: { frame: number }) {
  const escrita = Math.sin(frame * 0.12) * 0.2;
  return (
    <group position={[1.4, -0.3, -3.6]}>
      {/* Corpo */}
      <mesh>
        <boxGeometry args={[0.52, 0.95, 0.28]} />
        <meshToonMaterial color="#2c3e50" />
      </mesh>
      {/* Cabeça */}
      <mesh position={[0, 0.68, 0]}>
        <sphereGeometry args={[0.21, 8, 8]} />
        <meshToonMaterial color="#c4956a" />
      </mesh>
      {/* Braço escrevendo */}
      <group position={[0.32, 0.15, 0]} rotation={[0, 0, -0.6 + escrita]}>
        <mesh position={[0, -0.22, 0]}>
          <boxGeometry args={[0.09, 0.44, 0.09]} />
          <meshToonMaterial color="#2c3e50" />
        </mesh>
      </group>
    </group>
  );
}

function Carteira({ x, z }: { x: number; z: number }) {
  return (
    <group position={[x, -1.5, z]}>
      {/* Tampa */}
      <mesh position={[0, 0.42, 0]}>
        <boxGeometry args={[0.75, 0.06, 0.55]} />
        <meshToonMaterial color="#c4a35a" />
      </mesh>
      {/* Pernas */}
      {([-0.32, 0.32] as number[]).flatMap((lx) =>
        ([-0.22, 0.22] as number[]).map((lz, j) => (
          <mesh key={`${lx}-${j}`} position={[lx, -0.07, lz]}>
            <boxGeometry args={[0.05, 0.9, 0.05]} />
            <meshToonMaterial color="#8b6914" />
          </mesh>
        ))
      )}
    </group>
  );
}

export function SalaDeAula({ zeAnimation = "idle" }: SalaDeAulaProps) {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const fov = 55;

  return (
    <div style={{
      width, height,
      backgroundImage: `url(${staticFile("images/sala_aula_bg.png")})`,
      backgroundSize: "cover",
      backgroundPosition: "center",
    }}>
      <ThreeCanvas
        width={width}
        height={height}
        camera={{ position: [0, 0.6, 4.2], fov }}
        gl={{ antialias: true, alpha: true }}
      >
        {/* Iluminação sépia — memória */}
        <ambientLight intensity={0.65} color="#fff0c0" />
        <directionalLight position={[1, 5, 3]} intensity={1.3} color="#ffe090" castShadow />
        <directionalLight position={[-4, 2, 1]} intensity={0.25} color="#d0c090" />

        {/* Quadro-negro */}
        <Quadronegro />

        {/* Professor escrevendo */}
        <Professor frame={frame} />

        {/* Fileiras de carteiras */}
        {([-1.4, 0, 1.4] as number[]).flatMap((x) =>
          ([0.8, 2.0] as number[]).map((z) => (
            <Carteira key={`${x}-${z}`} x={x} z={z} />
          ))
        )}

        {/* Zé sentado na carteira da frente (centro) */}
        <group position={[0, -0.68, 0.8]}>
          <Ze posX={0} posY={0} posZ={0} scale={0.6} animation={zeAnimation} />
        </group>
      </ThreeCanvas>
    </div>
  );
}

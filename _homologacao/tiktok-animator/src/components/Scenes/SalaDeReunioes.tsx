import React from "react";
import { ThreeCanvas } from "@remotion/three";
import { useCurrentFrame, useVideoConfig, staticFile } from "remotion";
import { Ze } from "../Ze/Ze";

// Cena: Sala de reuniões — "Três meses depois, reunião de negócios."
// Ze de um lado, oponente do outro, mesa comprida

interface SalaDeReunioesProps {
  zeAnimation?: "idle" | "nodding" | "surprised" | "thinking" | "pointing";
}

function MesaDeReunioes() {
  return (
    <group position={[0, -1.0, 0]}>
      {/* Tampa da mesa */}
      <mesh position={[0, 0.44, 0]}>
        <boxGeometry args={[3.2, 0.08, 1.4]} />
        <meshToonMaterial color="#5a3a1a" />
      </mesh>
      {/* Faixa cromada na borda */}
      <mesh position={[0, 0.41, 0]}>
        <boxGeometry args={[3.24, 0.04, 1.44]} />
        <meshToonMaterial color="#888888" />
      </mesh>
      {/* Perna central */}
      <mesh position={[0, -0.1, 0]}>
        <boxGeometry args={[0.3, 1.0, 0.3]} />
        <meshToonMaterial color="#3a3a4a" />
      </mesh>
      {/* Base */}
      <mesh position={[0, -0.6, 0]}>
        <boxGeometry args={[1.4, 0.06, 0.8]} />
        <meshToonMaterial color="#3a3a4a" />
      </mesh>
    </group>
  );
}

function Oponente({ frame }: { frame: number }) {
  // Personagem antagonista — terno escuro, postura fechada
  const bracoDir = Math.sin(frame * 0.03) * 0.05;
  return (
    <group position={[0, -0.1, -1.6]}>
      {/* Corpo terno */}
      <mesh>
        <boxGeometry args={[0.54, 0.95, 0.28]} />
        <meshToonMaterial color="#1a1a2e" />
      </mesh>
      {/* Gravata */}
      <mesh position={[0.02, 0.05, 0.15]}>
        <boxGeometry args={[0.07, 0.6, 0.02]} />
        <meshToonMaterial color="#8b0000" />
      </mesh>
      {/* Cabeça */}
      <mesh position={[0, 0.69, 0]}>
        <sphereGeometry args={[0.22, 10, 10]} />
        <meshToonMaterial color="#c4956a" />
      </mesh>
      {/* Cabelo curto */}
      <mesh position={[0, 0.82, 0]}>
        <sphereGeometry args={[0.21, 10, 10]} />
        <meshToonMaterial color="#2a1a0a" />
      </mesh>
      {/* Ombros */}
      <mesh position={[0.35, 0.3, 0]}>
        <boxGeometry args={[0.16, 0.14, 0.3]} />
        <meshToonMaterial color="#1a1a2e" />
      </mesh>
      <mesh position={[-0.35, 0.3, 0]}>
        <boxGeometry args={[0.16, 0.14, 0.3]} />
        <meshToonMaterial color="#1a1a2e" />
      </mesh>
      {/* Braço direito sobre a mesa */}
      <mesh position={[0.3, 0.1 + bracoDir, 0.5]} rotation={[0.6, 0, 0.1]}>
        <boxGeometry args={[0.1, 0.5, 0.1]} />
        <meshToonMaterial color="#1a1a2e" />
      </mesh>
    </group>
  );
}


function CadeiraReuniao({ x, z, rotation }: { x: number; z: number; rotation: number }) {
  return (
    <group position={[x, -1.6, z]} rotation={[0, rotation, 0]}>
      <mesh position={[0, 0.44, 0]}>
        <boxGeometry args={[0.46, 0.06, 0.46]} />
        <meshToonMaterial color="#4a4a5a" />
      </mesh>
      <mesh position={[0, 0.7, -0.21]}>
        <boxGeometry args={[0.44, 0.52, 0.06]} />
        <meshToonMaterial color="#4a4a5a" />
      </mesh>
      {([-0.19, 0.19] as number[]).flatMap((lx) =>
        ([-0.19, 0.19] as number[]).map((lz, j) => (
          <mesh key={`${lx}-${j}`} position={[lx, -0.07, lz]}>
            <boxGeometry args={[0.05, 0.9, 0.05]} />
            <meshToonMaterial color="#3a3a4a" />
          </mesh>
        ))
      )}
    </group>
  );
}

export function SalaDeReunioes({ zeAnimation = "idle" }: SalaDeReunioesProps) {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const fov = 57;

  return (
    <div style={{
      width, height,
      backgroundImage: `url(${staticFile("images/reuniao_bg.png")})`,
      backgroundSize: "cover",
      backgroundPosition: "center",
    }}>
      <ThreeCanvas
        width={width}
        height={height}
        camera={{ position: [0, 0.5, 4.0], fov }}
        gl={{ antialias: true, alpha: true }}
      >
        {/* Iluminação de escritório — clara e neutra */}
        <ambientLight intensity={0.9} color="#ffffff" />
        <directionalLight position={[0, 6, 3]} intensity={1.4} color="#fff8f0" castShadow />
        <directionalLight position={[-4, 3, 2]} intensity={0.6} color="#d0e8ff" />
        <directionalLight position={[4, 3, 2]} intensity={0.5} color="#ffe8d0" />
        <pointLight position={[0, 3, 0]} intensity={0.8} color="#ffffff" />

        {/* Mesa de reuniões */}
        <MesaDeReunioes />

        {/* Cadeiras */}
        <CadeiraReuniao x={0} z={1.0} rotation={0} />
        <CadeiraReuniao x={0} z={-1.0} rotation={Math.PI} />

        {/* Oponente do outro lado */}
        <Oponente frame={frame} />

        {/* Zé do lado de cá */}
        <group position={[0, -0.62, 1.2]}>
          <Ze posX={0} posY={0} posZ={0} scale={0.68} animation={zeAnimation} />
        </group>
      </ThreeCanvas>
    </div>
  );
}

import React from "react";
import { ThreeCanvas } from "@remotion/three";
import { useCurrentFrame, useVideoConfig, staticFile } from "remotion";

// Cena: Neurônio — visualização abstrata de hipocampo + amígdala
// Sem o Zé — foco total no conceito visual

interface NodoProp {
  x: number; y: number; z: number;
  r: number; color: string; phase: number;
}

const HIPOCAMPO: NodoProp[] = [
  { x: -1.4, y: 0.6, z: 0, r: 0.22, color: "#4aa8ff", phase: 0 },
  { x: -0.9, y: -0.4, z: 0.5, r: 0.16, color: "#4aa8ff", phase: 1.2 },
  { x: -1.8, y: -0.2, z: -0.4, r: 0.14, color: "#6bbfff", phase: 2.1 },
  { x: -0.6, y: 0.8, z: -0.6, r: 0.12, color: "#6bbfff", phase: 0.7 },
  { x: -1.2, y: 1.2, z: 0.3, r: 0.1, color: "#88ccff", phase: 1.9 },
];

const AMIGDALA: NodoProp[] = [
  { x: 1.4, y: 0.2, z: 0, r: 0.22, color: "#ff6b4a", phase: 0.5 },
  { x: 0.8, y: -0.6, z: 0.4, r: 0.16, color: "#ff6b4a", phase: 1.7 },
  { x: 1.9, y: -0.1, z: -0.3, r: 0.14, color: "#ff8c6b", phase: 0.3 },
  { x: 1.1, y: 0.9, z: -0.5, r: 0.12, color: "#ff8c6b", phase: 2.4 },
  { x: 1.6, y: -0.9, z: 0.2, r: 0.1, color: "#ffaa88", phase: 1.1 },
];

// Pares de sinapses (índice hipocampo, índice amígdala)
const SINAPSES_CRUZADAS = [[0, 0], [1, 1], [0, 2], [2, 0]];

function Neuronio({ pos, r, color, frame, phase }: {
  pos: [number, number, number]; r: number; color: string; frame: number; phase: number;
}) {
  const pulse = 1 + Math.sin(frame * 0.08 + phase) * 0.18;
  return (
    <mesh position={pos} scale={pulse}>
      <sphereGeometry args={[r, 14, 14]} />
      <meshToonMaterial color={color} emissive={color} emissiveIntensity={0.4} />
    </mesh>
  );
}

function Sinapse({ from, to, color }: {
  from: [number, number, number]; to: [number, number, number]; color: string;
}) {
  const mid: [number, number, number] = [
    (from[0] + to[0]) / 2,
    (from[1] + to[1]) / 2,
    (from[2] + to[2]) / 2,
  ];
  const dx = to[0] - from[0];
  const dy = to[1] - from[1];
  const dz = to[2] - from[2];
  const len = Math.sqrt(dx * dx + dy * dy + dz * dz);

  // Roda o cilindro para alinhar com o vetor
  const theta = Math.atan2(dx, dz);
  const phi = Math.acos(dy / len);

  return (
    <mesh position={mid} rotation={[phi, theta, 0]}>
      <cylinderGeometry args={[0.012, 0.012, len, 6]} />
      <meshToonMaterial color={color} emissive={color} emissiveIntensity={0.3} />
    </mesh>
  );
}

export function Neuronio_Cena() {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  // Rotação lenta da câmera ao redor da cena
  const angle = frame * 0.004;
  const camX = Math.sin(angle) * 5.5;
  const camZ = Math.cos(angle) * 5.5;

  return (
    <div style={{
      width, height,
      backgroundImage: `url(${staticFile("images/neuronio_bg.png")})`,
      backgroundSize: "cover",
      backgroundPosition: "center",
    }}>
      <ThreeCanvas
        width={width}
        height={height}
        camera={{ position: [camX, 0.8, camZ], fov: 52 }}
        gl={{ antialias: true, alpha: true }}
      >
        {/* Iluminação suave — fundo escuro tipo scan cerebral */}
        <ambientLight intensity={0.15} color="#8899cc" />
        <pointLight position={[-2, 2, 2]} intensity={1.8} color="#4aa8ff" />
        <pointLight position={[2, 1, -1]} intensity={1.8} color="#ff6b4a" />
        <pointLight position={[0, -2, 1]} intensity={0.5} color="#ffffff" />

        {/* Sinapses internas — hipocampo */}
        {HIPOCAMPO.map((a, i) =>
          HIPOCAMPO.slice(i + 1).map((b, j) =>
            Math.abs(a.x - b.x) + Math.abs(a.y - b.y) < 1.4 ? (
              <Sinapse
                key={`hh-${i}-${j}`}
                from={[a.x, a.y, a.z]}
                to={[b.x, b.y, b.z]}
                color="#4488cc"
              />
            ) : null
          )
        )}

        {/* Sinapses internas — amígdala */}
        {AMIGDALA.map((a, i) =>
          AMIGDALA.slice(i + 1).map((b, j) =>
            Math.abs(a.x - b.x) + Math.abs(a.y - b.y) < 1.4 ? (
              <Sinapse
                key={`aa-${i}-${j}`}
                from={[a.x, a.y, a.z]}
                to={[b.x, b.y, b.z]}
                color="#cc4422"
              />
            ) : null
          )
        )}

        {/* Sinapses cruzadas hipocampo↔amígdala */}
        {SINAPSES_CRUZADAS.map(([hi, ai], idx) => (
          <Sinapse
            key={`cross-${idx}`}
            from={[HIPOCAMPO[hi].x, HIPOCAMPO[hi].y, HIPOCAMPO[hi].z]}
            to={[AMIGDALA[ai].x, AMIGDALA[ai].y, AMIGDALA[ai].z]}
            color="#8866aa"
          />
        ))}

        {/* Nodos — hipocampo (azul) */}
        {HIPOCAMPO.map((n, i) => (
          <Neuronio
            key={`h-${i}`}
            pos={[n.x, n.y, n.z]}
            r={n.r}
            color={n.color}
            frame={frame}
            phase={n.phase}
          />
        ))}

        {/* Nodos — amígdala (laranja/vermelho) */}
        {AMIGDALA.map((n, i) => (
          <Neuronio
            key={`a-${i}`}
            pos={[n.x, n.y, n.z]}
            r={n.r}
            color={n.color}
            frame={frame}
            phase={n.phase}
          />
        ))}
      </ThreeCanvas>
    </div>
  );
}

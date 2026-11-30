import React from "react";
import { ThreeCanvas } from "@remotion/three";
import { useCurrentFrame, useVideoConfig, interpolate, staticFile } from "remotion";
import { Ze } from "../Ze/Ze";

// Cena: Quarto do Zé — fundo quente aconchegante, cenário de história/estudo

interface QuartoProps {
  zeAnimation?: "idle" | "nodding" | "surprised" | "thinking" | "pointing";
  zeScale?: number;
  cameraPosX?: number;
  cameraPosY?: number;
  cameraFOV?: number;
  zoomIn?: number;
}

function QuartoCenario() {
  return (
    <group>
      {/* Cama */}
      <group position={[-1.8, -1.8, -1.5]}>
        {/* Colchão */}
        <mesh>
          <boxGeometry args={[2.2, 0.35, 1.4]} />
          <meshToonMaterial color="#6B9BC8" />
        </mesh>
        {/* Travesseiro */}
        <mesh position={[0.6, 0.25, 0]}>
          <boxGeometry args={[0.8, 0.18, 1.1]} />
          <meshToonMaterial color="#FFFFFF" />
        </mesh>
        {/* Cabeceira */}
        <mesh position={[1.2, 0.3, 0]}>
          <boxGeometry args={[0.15, 0.7, 1.4]} />
          <meshToonMaterial color="#5C3D1A" />
        </mesh>
      </group>

      {/* Estante de livros */}
      <group position={[2.4, 0, -2.3]}>
        <mesh>
          <boxGeometry args={[1.2, 2.4, 0.3]} />
          <meshToonMaterial color="#6B4423" />
        </mesh>
        {/* Livros */}
        {[
          { x: -0.3, color: "#E74C3C", w: 0.14 },
          { x: -0.12, color: "#3498DB", w: 0.12 },
          { x: 0.06, color: "#27AE60", w: 0.16 },
          { x: 0.26, color: "#F39C12", w: 0.13 },
        ].map((book, i) => (
          <mesh key={i} position={[book.x, 0.6, 0.18]}>
            <boxGeometry args={[book.w, 1.0, 0.22]} />
            <meshToonMaterial color={book.color} />
          </mesh>
        ))}
      </group>

      {/* Mapa histórico na parede */}
      <mesh position={[0.5, 0.8, -2.42]}>
        <planeGeometry args={[1.4, 0.9]} />
        <meshToonMaterial color="#D4A956" />
      </mesh>
      {/* Detalhe mapa */}
      <mesh position={[0.5, 0.8, -2.4]}>
        <planeGeometry args={[1.2, 0.7]} />
        <meshToonMaterial color="#C8914A" />
      </mesh>

      {/* Fotos na parede */}
      {[-0.6, 0, 0.6].map((x, i) => (
        <group key={i} position={[x - 1.5, 1.6, -2.38]}>
          <mesh>
            <planeGeometry args={[0.35, 0.28]} />
            <meshToonMaterial color={["#E8D5B0", "#D4E8C0", "#D0D8E8"][i]} />
          </mesh>
        </group>
      ))}
    </group>
  );
}

export function Quarto({
  zeAnimation = "idle",
  zeScale = 1,
  cameraPosX = 0,
  cameraPosY = 0,
  cameraFOV = 55,
  zoomIn = 0,
}: QuartoProps) {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const fov = interpolate(zoomIn, [0, 1], [cameraFOV, 35]);

  return (
    <div style={{
      width, height,
      backgroundImage: `url(${staticFile("images/quarto_bg.png")})`,
      backgroundSize: "cover",
      backgroundPosition: "center",
    }}>
      <ThreeCanvas
        width={width}
        height={height}
        camera={{ position: [cameraPosX, cameraPosY, 4.5], fov }}
        gl={{ antialias: true, alpha: true }}
      >
        {/* Iluminação quente tipo câmera do rmhkaiser */}
        <ambientLight intensity={0.6} color="#FFF5E0" />
        <directionalLight
          position={[2, 4, 3]}
          intensity={1.2}
          color="#FFE8C0"
          castShadow
        />
        <directionalLight
          position={[-3, 2, 2]}
          intensity={0.4}
          color="#C0D8FF"
        />

        {/* Cenário */}
        <QuartoCenario />

        {/* Zé centralizado */}
        <Ze
          posX={0}
          posY={-0.6}
          posZ={1.0}
          scale={zeScale}
          animation={zeAnimation}
        />
      </ThreeCanvas>
    </div>
  );
}

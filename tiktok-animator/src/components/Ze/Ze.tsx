import React from "react";


interface ZeProps {
  posX?: number;
  posY?: number;
  posZ?: number;
  scale?: number;
  animation?: "idle" | "nodding" | "surprised" | "thinking" | "pointing";
}

// ─── Paleta moderna ──────────────────────────────────────────────────────────
const PELE     = "#F2C88A";
const PELE_S   = "#D9A96A";   // sombra pele (nariz, orelha)
const CABELO   = "#1C1C1C";
const ROUPA    = "#5590E8";   // azul vivo
const ROUPA_S  = "#3A74D0";   // sombra hoodie
const OCULOS   = "#2C2C3A";
const CALCA    = "#2C3E5A";
const TENIS    = "#F8F8F8";
const TENIS_S  = "#C8C8C8";

function M({ c }: { c: string }) {
  return <meshToonMaterial color={c} />;
}

// ─── OLHOS ───────────────────────────────────────────────────────────────────
function Olhos() {
  const eye = (x: number) => (
    <group position={[x, 0.05, 0]}>
      {/* Branco */}
      <mesh position={[0, 0, 0.42]}>
        <sphereGeometry args={[0.082, 12, 12]} />
        <M c="#FFFFFF" />
      </mesh>
      {/* Íris escura */}
      <mesh position={[0, 0, 0.47]}>
        <sphereGeometry args={[0.058, 10, 10]} />
        <M c="#111111" />
      </mesh>
      {/* Brilho principal */}
      <mesh position={[-0.025 * Math.sign(x), 0.03, 0.51]}>
        <sphereGeometry args={[0.022, 8, 8]} />
        <meshBasicMaterial color="#FFFFFF" />
      </mesh>
      {/* Brilho pequeno */}
      <mesh position={[0.03 * Math.sign(x), -0.02, 0.51]}>
        <sphereGeometry args={[0.010, 6, 6]} />
        <meshBasicMaterial color="#FFFFFF" />
      </mesh>
    </group>
  );

  return (
    <>
      {eye(-0.145)}
      {eye(0.145)}

      {/* Blush esquerdo */}
      <mesh position={[-0.28, -0.07, 0.40]} rotation={[0, 0.15, 0]}>
        <cylinderGeometry args={[0.095, 0.095, 0.01, 16]} />
        <meshToonMaterial color="#F5A0A0" transparent opacity={0.60} />
      </mesh>
      {/* Blush direito */}
      <mesh position={[0.28, -0.07, 0.40]} rotation={[0, -0.15, 0]}>
        <cylinderGeometry args={[0.095, 0.095, 0.01, 16]} />
        <meshToonMaterial color="#F5A0A0" transparent opacity={0.60} />
      </mesh>
    </>
  );
}

// ─── ÓCULOS ──────────────────────────────────────────────────────────────────
function Oculos() {
  const lens = (x: number) => (
    <group position={[x, 0.05, 0]}>
      {/* Lente tintada azul */}
      <mesh position={[0, 0, 0.465]}>
        <circleGeometry args={[0.09, 24]} />
        <meshBasicMaterial color="#90C0F8" transparent opacity={0.28} />
      </mesh>
      {/* Armação */}
      <mesh position={[0, 0, 0.47]}>
        <torusGeometry args={[0.096, 0.016, 8, 24]} />
        <M c={OCULOS} />
      </mesh>
    </group>
  );

  return (
    <>
      {lens(-0.145)}
      {lens(0.145)}
      {/* Ponte */}
      <mesh position={[0, 0.05, 0.47]}>
        <boxGeometry args={[0.07, 0.014, 0.014]} />
        <M c={OCULOS} />
      </mesh>
      {/* Hastes */}
      <mesh position={[-0.26, 0.05, 0.36]} rotation={[0, -0.42, 0]}>
        <boxGeometry args={[0.11, 0.012, 0.012]} />
        <M c={OCULOS} />
      </mesh>
      <mesh position={[0.26, 0.05, 0.36]} rotation={[0, 0.42, 0]}>
        <boxGeometry args={[0.11, 0.012, 0.012]} />
        <M c={OCULOS} />
      </mesh>
    </>
  );
}

// ─── SOBRANCELHAS ────────────────────────────────────────────────────────────
function Sobrancelhas({ tilt = 0 }: { tilt?: number }) {
  return (
    <>
      <mesh position={[-0.145, 0.205, 0.44]} rotation={[0, 0, 0.14 + tilt]}>
        <boxGeometry args={[0.13, 0.028, 0.02]} />
        <M c={CABELO} />
      </mesh>
      <mesh position={[0.145, 0.205, 0.44]} rotation={[0, 0, -0.14 - tilt]}>
        <boxGeometry args={[0.13, 0.028, 0.02]} />
        <M c={CABELO} />
      </mesh>
    </>
  );
}

// ─── BOCA ────────────────────────────────────────────────────────────────────
function Boca({ aberta = false }: { aberta?: boolean }) {
  if (aberta) {
    return (
      <mesh position={[0, -0.175, 0.44]}>
        <torusGeometry args={[0.058, 0.018, 8, 16, Math.PI]} />
        <M c="#5A1A0A" />
      </mesh>
    );
  }
  return (
    <>
      <mesh position={[-0.055, -0.168, 0.445]} rotation={[0, 0, 0.38]}>
        <boxGeometry args={[0.088, 0.024, 0.016]} />
        <M c="#7A3A20" />
      </mesh>
      <mesh position={[0.055, -0.168, 0.445]} rotation={[0, 0, -0.38]}>
        <boxGeometry args={[0.088, 0.024, 0.016]} />
        <M c="#7A3A20" />
      </mesh>
    </>
  );
}

// ─── CABELO ──────────────────────────────────────────────────────────────────
function Cabelo() {
  return (
    <>
      {/* Calota — achatada levemente no Z para look flat */}
      <mesh position={[0, 0.26, -0.02]} scale={[1.0, 0.80, 0.88]}>
        <sphereGeometry args={[0.47, 16, 16, 0, Math.PI * 2, 0, Math.PI * 0.56]} />
        <M c={CABELO} />
      </mesh>
      {/* Volume lateral esquerdo */}
      <mesh position={[-0.42, 0.06, -0.02]} scale={[0.9, 1.15, 0.78]}>
        <sphereGeometry args={[0.145, 10, 10]} />
        <M c={CABELO} />
      </mesh>
      {/* Volume lateral direito */}
      <mesh position={[0.42, 0.06, -0.02]} scale={[0.9, 1.15, 0.78]}>
        <sphereGeometry args={[0.145, 10, 10]} />
        <M c={CABELO} />
      </mesh>
      {/* Mecha central — cai levemente pra frente */}
      <mesh position={[-0.06, 0.34, 0.33]} rotation={[0.52, -0.12, -0.08]}>
        <boxGeometry args={[0.18, 0.20, 0.06]} />
        <M c={CABELO} />
      </mesh>
      {/* Mecha lateral esquerda */}
      <mesh position={[0.08, 0.32, 0.34]} rotation={[0.44, 0.12, 0.10]}>
        <boxGeometry args={[0.13, 0.16, 0.06]} />
        <M c={CABELO} />
      </mesh>
      {/* Fio solto lado esquerdo */}
      <mesh position={[-0.44, 0.15, 0.17]} rotation={[0.18, 0, -0.18]}>
        <boxGeometry args={[0.07, 0.30, 0.05]} />
        <M c={CABELO} />
      </mesh>
    </>
  );
}

// ─── CABEÇA ──────────────────────────────────────────────────────────────────
const Cabeca = React.memo(function Cabeca({ animation }: { animation: string }) {
  const surpresa = animation === "surprised";
  return (
    <group>
      {/* Rosto — levemente oval/achatado */}
      <mesh scale={[1, 1.06, 0.90]}>
        <sphereGeometry args={[0.46, 20, 20]} />
        <M c={PELE} />
      </mesh>
      {/* Queixo mais suave */}
      <mesh position={[0, -0.36, 0.17]} scale={[0.88, 0.48, 0.70]}>
        <sphereGeometry args={[0.26, 10, 10]} />
        <M c={PELE} />
      </mesh>
      {/* Orelha esquerda */}
      <mesh position={[-0.47, 0, 0]} scale={[0.5, 0.65, 0.5]}>
        <sphereGeometry args={[0.18, 8, 8]} />
        <M c={PELE} />
      </mesh>
      {/* Orelha direita */}
      <mesh position={[0.47, 0, 0]} scale={[0.5, 0.65, 0.5]}>
        <sphereGeometry args={[0.18, 8, 8]} />
        <M c={PELE} />
      </mesh>
      <Cabelo />
      <Olhos />
      <Sobrancelhas tilt={surpresa ? 0.28 : 0} />
      <Oculos />
      {/* Nariz */}
      <mesh position={[0, -0.03, 0.455]}>
        <sphereGeometry args={[0.034, 8, 8]} />
        <M c={PELE_S} />
      </mesh>
      <Boca aberta={surpresa} />
    </group>
  );
});

// ─── PESCOÇO ─────────────────────────────────────────────────────────────────
const Pescoco = React.memo(function Pescoco() {
  return (
    <mesh position={[0, -0.52, 0]}>
      <cylinderGeometry args={[0.150, 0.165, 0.22, 12]} />
      <M c={PELE} />
    </mesh>
  );
});

// ─── HOODIE ──────────────────────────────────────────────────────────────────
const Hoodie = React.memo(function Hoodie() {
  return (
    <group position={[0, -1.15, 0]}>
      {/* Corpo principal */}
      <mesh>
        <boxGeometry args={[0.80, 0.95, 0.52]} />
        <M c={ROUPA} />
      </mesh>
      {/* Ombros arredondados */}
      <mesh position={[-0.44, 0.35, 0]} scale={[1.0, 0.58, 1.0]}>
        <sphereGeometry args={[0.21, 10, 10]} />
        <M c={ROUPA} />
      </mesh>
      <mesh position={[0.44, 0.35, 0]} scale={[1.0, 0.58, 1.0]}>
        <sphereGeometry args={[0.21, 10, 10]} />
        <M c={ROUPA} />
      </mesh>
      {/* Gola do hoodie */}
      <mesh position={[0, 0.44, 0.22]}>
        <boxGeometry args={[0.30, 0.10, 0.08]} />
        <M c={ROUPA_S} />
      </mesh>
      {/* Bolso canguru */}
      <mesh position={[0, -0.18, 0.272]}>
        <boxGeometry args={[0.46, 0.27, 0.05]} />
        <M c={ROUPA_S} />
      </mesh>
      {/* Divisória do bolso */}
      <mesh position={[0, -0.18, 0.298]}>
        <boxGeometry args={[0.016, 0.26, 0.012]} />
        <M c={ROUPA} />
      </mesh>
      {/* Costuras laterais */}
      <mesh position={[-0.405, 0, 0]}>
        <boxGeometry args={[0.022, 0.95, 0.52]} />
        <M c={ROUPA_S} />
      </mesh>
      <mesh position={[0.405, 0, 0]}>
        <boxGeometry args={[0.022, 0.95, 0.52]} />
        <M c={ROUPA_S} />
      </mesh>

      {/* ── Braço esquerdo — pivô no ombro ── */}
      <group position={[-0.46, 0.24, 0]} rotation={[0, 0, 0.18]}>
        <mesh position={[0, -0.33, 0]}>
          <cylinderGeometry args={[0.128, 0.114, 0.66, 10]} />
          <M c={ROUPA} />
        </mesh>
        {/* Punho esq */}
        <mesh position={[0, -0.69, 0]}>
          <cylinderGeometry args={[0.120, 0.110, 0.10, 10]} />
          <M c={ROUPA_S} />
        </mesh>
        {/* Mão esq */}
        <mesh position={[0, -0.80, 0]} scale={[1.05, 0.90, 1.0]}>
          <sphereGeometry args={[0.125, 10, 10]} />
          <M c={PELE} />
        </mesh>
      </group>

      {/* ── Braço direito — pivô no ombro ── */}
      <group position={[0.46, 0.24, 0]} rotation={[0, 0, -0.18]}>
        <mesh position={[0, -0.33, 0]}>
          <cylinderGeometry args={[0.128, 0.114, 0.66, 10]} />
          <M c={ROUPA} />
        </mesh>
        {/* Punho dir */}
        <mesh position={[0, -0.69, 0]}>
          <cylinderGeometry args={[0.120, 0.110, 0.10, 10]} />
          <M c={ROUPA_S} />
        </mesh>
        {/* Mão dir */}
        <mesh position={[0, -0.80, 0]} scale={[1.05, 0.90, 1.0]}>
          <sphereGeometry args={[0.125, 10, 10]} />
          <M c={PELE} />
        </mesh>
      </group>
    </group>
  );
});

// ─── PERNAS + TÊNIS ──────────────────────────────────────────────────────────
const Pernas = React.memo(function Pernas() {
  const tenis = (x: number) => (
    <group position={[x, -0.47, 0.06]}>
      {/* Cabedal */}
      <mesh>
        <boxGeometry args={[0.26, 0.17, 0.38]} />
        <M c={TENIS} />
      </mesh>
      {/* Sola */}
      <mesh position={[0, -0.11, 0]}>
        <boxGeometry args={[0.28, 0.07, 0.42]} />
        <M c={TENIS_S} />
      </mesh>
      {/* Biqueira arredondada */}
      <mesh position={[0, -0.03, 0.21]} scale={[0.88, 0.68, 0.58]}>
        <sphereGeometry args={[0.145, 10, 10]} />
        <M c={TENIS} />
      </mesh>
      {/* Detalhe lingueta */}
      <mesh position={[0, 0.04, 0.17]}>
        <boxGeometry args={[0.16, 0.10, 0.04]} />
        <M c={TENIS_S} />
      </mesh>
    </group>
  );

  return (
    <group position={[0, -2.08, 0]}>
      {/* Calça esquerda */}
      <mesh position={[-0.21, 0, 0]}>
        <boxGeometry args={[0.26, 0.74, 0.28]} />
        <M c={CALCA} />
      </mesh>
      {/* Calça direita */}
      <mesh position={[0.21, 0, 0]}>
        <boxGeometry args={[0.26, 0.74, 0.28]} />
        <M c={CALCA} />
      </mesh>
      {tenis(-0.21)}
      {tenis(0.21)}
    </group>
  );
});

// ─── EXPORT ──────────────────────────────────────────────────────────────────
export function Ze({
  posX = 0, posY = 0, posZ = 0, scale = 1, animation = "idle",
}: ZeProps) {
  // Poses estáticas — sem oscilação por frame
  const noddingRot    = animation === "nodding"   ? 0.14  : 0;
  const surprisedScale = animation === "surprised" ? 1.08  : 1;
  const thinkingTilt  = animation === "thinking"  ? 0.14  : 0;
  const pointingRot   = animation === "pointing"  ? -0.35 : 0;

  return (
    <group
      position={[posX, posY, posZ]}
      scale={[scale * surprisedScale, scale * surprisedScale, scale]}
    >
      <group rotation={[noddingRot, pointingRot, thinkingTilt]}>
        <Cabeca animation={animation} />
      </group>
      <Pescoco />
      <Hoodie />
      <Pernas />
    </group>
  );
}

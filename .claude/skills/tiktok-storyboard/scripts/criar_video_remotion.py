"""
criar_video_remotion.py
-----------------------
Gera uma composicao Remotion a partir de um roteiro.json e atualiza Root.tsx.

Uso:
  python3 criar_video_remotion.py <roteiro.json> [--project <pasta_tiktok-animator>]

roteiro.json:
  {
    "titulo": "NomeSemEspacos",
    "audio_file": "nomedomp3.mp3",
    "fps": 60,
    "cenas": [
      {"tipo": "Quarto", "funcao": "gancho", "duracao_s": 4.0,
       "ze_animation": "idle", "fala": "Texto desta cena."},
      ...
    ]
  }

Tipos validos:  Quarto | SalaDeAula | SalaDeReunioes | Neuronio | Rua
Animacoes Ze:   idle | nodding | surprised | thinking | pointing
"""
import sys, json, re, argparse, shutil
from pathlib import Path

# ---------------------------------------------------------------------------
# Templates — usam marcadores em vez de f-strings para evitar conflitos com
# as chaves do JSX/TSX (ex.: style={{ opacity }}).
# ---------------------------------------------------------------------------

TEMPLATE_TSX = """\
import React from "react";
import {
  AbsoluteFill,
  Audio,
  staticFile,
  Sequence,
} from "remotion";
import { SceneFade } from "../../components/SceneFade";
import { DynamicQuarto } from "../../components/DynamicQuarto";
%%IMPORTS%%
import { CineticCaption, secToFrame } from "../../components/Caption/CineticCaption";

const FPS = %%FPS%%;

%%TIMESTAMPS%%
const T_TOTAL = %%TOTAL_FRAMES%%;

const words: Array<{ word: string; startFrame: number; endFrame: number; highlight?: boolean }> = [
%%WORDS%%
];

export const %%TITULO%%: React.FC = () => {
  return (
    <AbsoluteFill style={{ background: "#1a1a2e" }}>
      <Audio src={staticFile("%%AUDIO%%")} />

%%SEQUENCES%%

      {/* Legendas cineticas — frame global — fontSize e bottomOffset auto (1080p) */}
      <CineticCaption words={words} />
    </AbsoluteFill>
  );
};
"""

TEMPLATE_SEQ = """\
      {/* %%LABEL%% */}
      <Sequence from={%%FROM%%} durationInFrames={%%DUR%%}>
        <SceneFade>
          %%INNER%%
        </SceneFade>
      </Sequence>"""

# ---------------------------------------------------------------------------
# Mapeamento de imports por tipo de cena
# ---------------------------------------------------------------------------

IMPORTS_MAP = {
    "Quarto":          'import { Quarto } from "../../components/Scenes/Quarto";',
    "SalaDeAula":      'import { SalaDeAula } from "../../components/Scenes/SalaDeAula";',
    "SalaDeReunioes":  'import { SalaDeReunioes } from "../../components/Scenes/SalaDeReunioes";',
    "Neuronio":        'import { Neuronio_Cena } from "../../components/Scenes/Neuronio";',
    "Rua":             'import { Rua } from "../../components/Scenes/Rua";',
}

# Mapeamento FOV base por indice de cena (maximo 5 cenas distintas de Quarto)
_FOV_BY_IDX = [65, 62, 63, 60, 60]


def scene_inner(tipo: str, idx: int, cena: dict) -> str:
    ze = cena.get("ze_animation", "idle")
    if tipo == "Quarto":
        fov = _FOV_BY_IDX[min(idx, len(_FOV_BY_IDX) - 1)]
        return f'<DynamicQuarto zeAnimation="{ze}" zeScale={{0.85}} baseFOV={{{fov}}} />'
    if tipo == "SalaDeAula":
        return f'<SalaDeAula zeAnimation="{ze}" />'
    if tipo == "SalaDeReunioes":
        return f'<SalaDeReunioes zeAnimation="{ze}" />'
    if tipo == "Neuronio":
        return "<Neuronio_Cena />"
    if tipo == "Rua":
        return f'<Rua zeAnimation="{ze}" />'
    return f"<div>Cena desconhecida: {tipo}</div>"


# ---------------------------------------------------------------------------
# Extrai array de words do arquivo _remotion.tsx gerado por gerar_narracao.py
# ---------------------------------------------------------------------------

def extrair_words(remotion_tsx: Path) -> str:
    if not remotion_tsx.exists():
        return (
            "  // TODO: substitua por o array de words de "
            f"public/{remotion_tsx.name}\n"
            "  // Formato: { word: 'palavra', startFrame: secToFrame(0.0, 60), "
            "endFrame: secToFrame(0.5, 60) },"
        )
    raw = remotion_tsx.read_text(encoding="utf-8", errors="ignore")
    # Extrai conteudo entre "const words = [" e "];"
    m = re.search(r"const words\s*=\s*\[(.*?)\];", raw, re.DOTALL)
    if m:
        return m.group(1)
    # Fallback: se nao encontrou, devolve placeholder
    return (
        f"  // Nao foi possivel extrair words de {remotion_tsx.name}.\n"
        "  // Cole aqui o conteudo do array manualmente."
    )


# ---------------------------------------------------------------------------
# Atualiza Root.tsx
# ---------------------------------------------------------------------------

def atualizar_root(root_tsx: Path, titulo: str, total_frames: int, fps: int):
    conteudo = root_tsx.read_text(encoding="utf-8")

    novo_import = f'import {{ {titulo} }} from "./videos/{titulo}/{titulo}";'
    nova_composicao = (
        f'      <Composition\n'
        f'        id="{titulo}"\n'
        f'        component={{{titulo}}}\n'
        f'        durationInFrames={{{total_frames}}}\n'
        f'        fps={{{fps}}}\n'
        f'        width={{1080}}\n'
        f'        height={{1920}}\n'
        f'      />'
    )

    # Adiciona import apos ultimo import existente
    if novo_import in conteudo:
        print(f"  import {titulo} ja existe em Root.tsx")
    else:
        # Insere apos a ultima linha de import
        ultimo_import = max(
            (m.end() for m in re.finditer(r'^import .*;\n', conteudo, re.MULTILINE)),
            default=0
        )
        conteudo = conteudo[:ultimo_import] + novo_import + "\n" + conteudo[ultimo_import:]
        print(f"  Adicionado import de {titulo} em Root.tsx")

    # Adiciona Composition antes do fechamento do fragment </>
    if f'id="{titulo}"' in conteudo:
        print(f"  Composition {titulo} ja existe em Root.tsx")
    else:
        conteudo = conteudo.replace("    </>\n  );", f"{nova_composicao}\n    </>\n  );")
        print(f"  Adicionado <Composition id=\"{titulo}\"> em Root.tsx")

    root_tsx.write_text(conteudo, encoding="utf-8")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Gera composicao Remotion a partir de roteiro.json")
    parser.add_argument("roteiro", help="Caminho para roteiro.json")
    parser.add_argument("--project", default=None,
                        help="Caminho para a pasta tiktok-animator (padrao: detectado automaticamente)")
    args = parser.parse_args()

    roteiro_path = Path(args.roteiro).resolve()
    if not roteiro_path.exists():
        print(f"ERRO: roteiro nao encontrado: {roteiro_path}")
        sys.exit(1)

    roteiro = json.loads(roteiro_path.read_text(encoding="utf-8"))
    titulo     = roteiro["titulo"]           # ex.: "Prosopagnosia"
    audio_file = roteiro.get("audio_file", f"{titulo.lower()}.mp3")
    fps        = roteiro.get("fps", 30)
    cenas      = roteiro["cenas"]

    # Localiza pasta do projeto
    if args.project:
        project_dir = Path(args.project).resolve()
    else:
        # Sobe ate encontrar package.json com remotion
        candidate = Path.cwd()
        project_dir = None
        for _ in range(6):
            if (candidate / "package.json").exists():
                pkg = json.loads((candidate / "package.json").read_text(encoding="utf-8", errors="ignore"))
                deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
                if "remotion" in deps:
                    project_dir = candidate
                    break
            candidate = candidate.parent
        if project_dir is None:
            print("ERRO: nao encontrei o projeto Remotion. Use --project <pasta>.")
            sys.exit(1)

    print(f"Projeto: {project_dir}")
    print(f"Titulo:  {titulo}")
    print(f"Cenas:   {len(cenas)}")

    # Calcula timestamps em frames
    timestamps = [0]
    for c in cenas:
        timestamps.append(timestamps[-1] + round(c["duracao_s"] * fps))
    total_frames = timestamps[-1]

    # Imports necessarios (sem duplicatas, na ordem de aparicao)
    tipos_vistos = []
    for c in cenas:
        t = c["tipo"]
        if t not in tipos_vistos:
            tipos_vistos.append(t)
    imports_str = "\n".join(IMPORTS_MAP[t] for t in tipos_vistos if t in IMPORTS_MAP)

    # Constantes de timestamp
    ts_lines = []
    for i, c in enumerate(cenas):
        ts_lines.append(
            f"const T_CENA_{i + 1:02d} = {timestamps[i]};  "
            f"// {c['tipo']} — {c.get('funcao', '')} ({c['duracao_s']}s)"
        )
    timestamps_str = "\n".join(ts_lines)

    # Extrai words array
    remotion_tsx_path = project_dir / "public" / f"{titulo.lower()}_remotion.tsx"
    words_str = extrair_words(remotion_tsx_path)

    # Gera blocos Sequence
    seq_blocks = []
    for i, cena in enumerate(cenas):
        inner = scene_inner(cena["tipo"], i, cena)
        label = f"CENA {i + 1} — {cena['tipo']}: {cena.get('funcao', '')} ({cena['duracao_s']}s)"
        bloco = (
            TEMPLATE_SEQ
            .replace("%%LABEL%%", label)
            .replace("%%FROM%%", str(timestamps[i]))
            .replace("%%DUR%%", str(timestamps[i + 1] - timestamps[i]))
            .replace("%%INNER%%", inner)
        )
        seq_blocks.append(bloco)
    sequences_str = "\n\n".join(seq_blocks)

    # Monta TSX final
    tsx = (
        TEMPLATE_TSX
        .replace("%%IMPORTS%%", imports_str)
        .replace("%%FPS%%", str(fps))
        .replace("%%TIMESTAMPS%%", timestamps_str)
        .replace("%%TOTAL_FRAMES%%", str(total_frames))
        .replace("%%WORDS%%", words_str)
        .replace("%%TITULO%%", titulo)
        .replace("%%AUDIO%%", audio_file)
        .replace("%%SEQUENCES%%", sequences_str)
    )

    # Cria diretorio e escreve arquivo
    video_dir = project_dir / "src" / "videos" / titulo
    video_dir.mkdir(parents=True, exist_ok=True)
    tsx_path = video_dir / f"{titulo}.tsx"
    tsx_path.write_text(tsx, encoding="utf-8")
    print(f"\nComposicao criada: {tsx_path}")

    # Atualiza Root.tsx
    root_tsx = project_dir / "src" / "Root.tsx"
    if root_tsx.exists():
        # Backup
        shutil.copy2(root_tsx, root_tsx.with_suffix(".tsx.bak"))
        atualizar_root(root_tsx, titulo, total_frames, fps)
        print(f"Root.tsx atualizado: {root_tsx}")
    else:
        print(f"AVISO: Root.tsx nao encontrado em {root_tsx}")

    print()
    print("Proximos passos:")
    print(f"  1. Gerar narracao (se ainda nao fez):")
    print(f"     python gerar_narracao.py --texto \"<fala completa>\" --nome {titulo.lower()} --voz mateus")
    print(f"  2. Se words estiver com placeholder, copie o conteudo de:")
    print(f"     {remotion_tsx_path}")
    print(f"  3. Preview:  npx remotion preview")
    print(f"  4. Render:   npx remotion render {titulo} out/{titulo.lower()}.mp4")


if __name__ == "__main__":
    main()

"""
sugerir_roteiros.py
-------------------
Le notes.json de um video analisado e imprime contexto estruturado
para Claude gerar 3 sugestoes de roteiro no mesmo estilo.

Uso:
  python3 sugerir_roteiros.py ./tiktok_storyboards/<id_video>
"""
import sys, json
from pathlib import Path


def main():
    if len(sys.argv) < 2:
        print("Uso: python3 sugerir_roteiros.py <pasta_do_video>")
        sys.exit(1)

    pasta = Path(sys.argv[1])
    notes_path = pasta / "notes.json"

    if not notes_path.exists():
        print(f"notes.json nao encontrado em {pasta}")
        print("Execute primeiro: build_report.py <pasta>")
        sys.exit(1)

    notes = json.loads(notes_path.read_text(encoding="utf-8"))
    ctx = notes.get("contexto", {})
    cenas = notes.get("cenas", {})
    beats = notes.get("beats", [])

    # Calcula duracoes a partir dos beats
    duracoes = []
    if beats:
        for b in beats:
            try:
                dur = float(b.get("fim", 0)) - float(b.get("inicio", 0))
                if dur > 0:
                    duracoes.append(round(dur, 1))
            except (TypeError, ValueError):
                pass

    duracao_total = round(sum(duracoes), 1) if duracoes else "?"
    duracao_media = round(sum(duracoes) / len(duracoes), 1) if duracoes else "?"
    n_cenas = len(cenas) if cenas else len(beats)

    # Transcrição (primeiras 1200 chars para nao poluir)
    trans_path = pasta / "transcricao.txt"
    transcricao = ""
    if trans_path.exists():
        raw = trans_path.read_text(encoding="utf-8", errors="ignore").strip()
        transcricao = raw[:1200] + ("..." if len(raw) > 1200 else "")

    sep = "=" * 62

    print(sep)
    print("CONTEXTO DO VIDEO ANALISADO — para sugestoes de roteiro")
    print(sep)
    print(f"Nicho:            {ctx.get('nicho', '-')}")
    print(f"Tipo de video:    {notes.get('tipo_video', '-')}")
    print(f"Num. de cenas:    {n_cenas}")
    print(f"Duracao total:    {duracao_total}s")
    print(f"Dur. media/cena:  {duracao_media}s")
    print()

    for campo, label in [
        ("resumo", "RESUMO"),
        ("gancho", "GANCHO"),
        ("estrutura", "ESTRUTURA"),
        ("estilo_visual", "ESTILO VISUAL"),
        ("audio", "AUDIO"),
        ("ritmo", "RITMO"),
        ("por_que_funciona", "POR QUE FUNCIONA"),
        ("como_modelar", "COMO MODELAR"),
    ]:
        valor = ctx.get(campo)
        if valor:
            print(f"{label}:")
            print(f"  {valor}")
            print()

    fp = notes.get("ficha_personagem")
    if fp:
        print("PERSONAGEM:")
        print(f"  Nome: {fp.get('nome', '-')}")
        print(f"  Desc: {fp.get('descricao_base', '-')}")
        print()

    cm = notes.get("como_modelar", {})
    formula = cm.get("formula", [])
    if formula:
        print("FORMULA:")
        for step in formula:
            print(f"  - {step}")
        print()

    variacoes = cm.get("variacoes", [])
    if variacoes:
        print("VARIACOES SUGERIDAS:")
        for v in variacoes:
            print(f"  - {v}")
        print()

    if transcricao:
        print("TRANSCRICAO (primeiros 1200 chars):")
        print(transcricao)
        print()

    # Resumo de cenas com funcao e duracao
    if cenas:
        print("CENAS DETECTADAS:")
        for num, c in cenas.items():
            titulo_c = c.get("titulo", "")
            funcao_c = c.get("funcao", "")
            print(f"  Cena {num}: {titulo_c} [{funcao_c}]")
        print()

    print(sep)
    print("FIM DO CONTEXTO")
    print(sep)
    print()
    print("Cenarios 3D disponiveis no Remotion:")
    print("  Quarto        — quarto do Ze, noite (gancho, payoff, reflexao)")
    print("  SalaDeAula    — sala de aula sepia, professor (flashback, infancia)")
    print("  SalaDeReunioes— corporativo iluminado (tensao, trabalho)")
    print("  Neuronio      — rede neural abstrata, escuro (conceito, ciencia)")
    print("  Rua           — rua colorida, dia (cotidiano, liberdade)")
    print()
    print("Personagem: Ze (jovem, cabelo escuro, oculos redondos, camiseta azul)")
    print("Animacoes: idle | nodding | surprised | thinking | pointing")
    print()
    print("Gere 3 roteiros abaixo no mesmo nicho/estilo do video acima.")


if __name__ == "__main__":
    main()

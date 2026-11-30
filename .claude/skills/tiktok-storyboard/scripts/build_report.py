#!/usr/bin/env python3
"""
Builds the final storyboard deliverables from analysis.json + notes.json.
"""
import base64
import functools
import html
import io
import json
import sys
from pathlib import Path

from PIL import Image


@functools.lru_cache(maxsize=256)
def b64img(path: Path, width=540):
    try:
        im = Image.open(path).convert("RGB")
        if im.width > width:
            im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=85)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception:
        return ""


def ts(t):
    m, s = divmod(t, 60)
    return f"{int(m):02d}:{s:05.2f}"


def merge_removed(shots, remove):
    out = []
    for sh in shots:
        if sh["index"] in remove and out:
            prev = out[-1]
            prev["end"] = sh["end"]
            prev["duration"] = round(prev["end"] - prev["start"], 3)
            prev["speech"] = (prev.get("speech", "") + " " + sh.get("speech", "")).strip()
            if "end" in sh["frames"]:
                prev["frames"]["end"] = sh["frames"]["end"]
        else:
            out.append(dict(sh, frames=dict(sh["frames"])))
    for i, sh in enumerate(out, 1):
        sh["orig_index"], sh["index"] = sh["index"], i
    return out


LABELS = [("resumo", "Resumo"), ("nicho", "Nicho / tema"), ("gancho", "Gancho (primeiros segundos)"),
          ("estrutura", "Estrutura narrativa"), ("estilo_visual", "Estilo visual"),
          ("personagens", "Personagens / consistência"), ("audio", "Áudio / voz / música"),
          ("ritmo", "Ritmo e edição"), ("cta", "CTA"), ("por_que_funciona", "Por que funciona"),
          ("como_modelar", "Como modelar")]

SCENE_FIELDS = [("funcao", "Função"), ("imagem", "Imagem âncora"), ("animacao", "Animação (I2V)"),
                ("texto_na_tela", "Texto na tela"),
                ("prompt_imagem_longo", "Prompt de imagem (longo)"),
                ("prompt_imagem_curto", "Prompt de imagem (curto)"),
                ("prompt_imagem", "Prompt de imagem"),
                ("prompt_video", "Prompt de vídeo"),
                ("prompt_video_completo", "Prompt de vídeo (completo)")]

COPY_PROMPT_FIELDS = {"prompt_imagem_longo", "prompt_imagem_curto", "prompt_imagem",
                      "prompt_video", "prompt_video_completo"}


def js_escape(s):
    """Escape string for inline JS single-quoted string."""
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n").replace("\r", "")


def copy_btn(text):
    escaped = js_escape(text)
    return (f'<button class="copy-btn" onclick="navigator.clipboard.writeText(\'{escaped}\')">'
            '&#128203; Copiar</button>')


def prompt_block(label, text):
    if not text:
        return ""
    e = html.escape
    btn = copy_btn(text)
    return f'<dt>{e(label)}</dt><dd><pre class="prompt">{e(text)}</pre>{btn}</dd>'


def render_copy_field(key, label, value):
    if not value:
        return ""
    e = html.escape
    if key in COPY_PROMPT_FIELDS:
        return prompt_block(label, value)
    return f"<dt>{e(label)}</dt><dd>{e(value)}</dd>"


def main():
    out = Path(sys.argv[1])
    a = json.loads((out / "analysis.json").read_text(encoding="utf-8"))
    notes_p = out / "notes.json"
    notes = json.loads(notes_p.read_text(encoding="utf-8")) if notes_p.exists() else {}
    ctx = notes.get("contexto", {})
    shots = merge_removed(a["shots"], set(notes.get("remove_cenas", [])))
    cn = notes.get("cenas", {})
    meta = a.get("metadata", {})
    tr = a.get("transcription")
    tipo = notes.get("tipo_video") or a.get("tipo_provavel", "multi_ancora")
    tipo_just = notes.get("tipo_justificativa", "")
    beats = notes.get("beats", [])
    ficha = notes.get("ficha_personagem", {})
    como_modelar = notes.get("como_modelar", {})
    grade_files = a.get("grade_files", [])
    audio_class = a.get("audio_classification", {})

    def note(sh, key):
        n = cn.get(str(sh.get("orig_index", sh["index"]))) or cn.get(str(sh["index"])) or {}
        return n.get(key, "")

    # ------------------------------------------------------------------ markdown
    md = [f"# Storyboard — {meta.get('title') or meta.get('id') or 'vídeo'}", ""]
    md += [f"- **Link:** {a['source']}",
           f"- **Perfil:** @{meta.get('uploader_id') or meta.get('uploader', '?')}",
           f"- **Duração:** {a['duration']}s · **Imagens âncora:** {len(shots)} · "
           f"**Média por cena:** {a['duration'] / max(1, len(shots)):.1f}s",
           f"- **Tipo de vídeo:** {tipo}"]
    if meta.get("view_count") is not None:
        md.append(f"- **Views:** {meta.get('view_count')} · **Likes:** {meta.get('like_count')}")
    if meta.get("description"):
        md += ["", "**Legenda do post:**", "", "> " + meta["description"].replace("\n", "\n> ")]
    md += ["", "## Contexto", ""]
    for k, lbl in LABELS:
        if ctx.get(k):
            md += [f"**{lbl}:** {ctx[k]}", ""]
    if tipo in ("geracao_unica", "multi_shot_gerado") and beats:
        md += ["## Beats / Momentos de ação", ""]
        for b in beats:
            md.append(f"- `{b.get('inicio','')}–{b.get('fim','')}` **{b.get('acao','')}** "
                      f"| câmera: {b.get('camera','')} | áudio: {b.get('audio','')}")
        md.append("")
    md += ["## Cenas", ""]
    for sh in shots:
        md += [f"### Cena {sh['index']:02d} — {note(sh, 'titulo')}".rstrip(" —"),
               f"`{ts(sh['start'])} → {ts(sh['end'])}` ({sh['duration']:.1f}s)",
               "", f"![cena {sh['index']}]({sh['frames']['anchor']})", ""]
        for k, lbl in SCENE_FIELDS:
            v = note(sh, k)
            if v:
                md += [f"**{lbl}:** {v}", ""]
    md += ["## Transcrição exata", ""]
    if tr:
        md += [f"`[{ts(s['start'])}]` {s['text']}  " for s in tr["segments"]] or ["_(sem fala)_"]
    else:
        md.append("_Transcrição indisponível._")
    (out / "storyboard.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    # ------------------------------------------------------------------ HTML
    e = html.escape

    # Badge
    is_tipo_b = tipo in ("geracao_unica", "multi_shot_gerado")
    if tipo == "geracao_unica":
        badge_html = '<span class="badge badge-single">GERAÇÃO ÚNICA</span>'
    elif tipo == "multi_ancora":
        badge_html = f'<span class="badge badge-multi">MULTI-ÂNCORA ({len(shots)} âncoras)</span>'
    elif tipo == "multi_shot_gerado":
        badge_html = '<span class="badge badge-gen">MULTI-SHOT GERADO</span>'
    elif tipo == "first_last_frame":
        badge_html = '<span class="badge badge-fl">FIRST+LAST FRAME</span>'
    elif tipo == "real_mais_ia":
        badge_html = '<span class="badge badge-real">REAL + IA</span>'
    else:
        badge_html = f'<span class="badge badge-multi">{e(tipo.upper())}</span>'

    # Strip (thumbnail nav)
    strip = "".join(
        f'<a href="#c{sh["index"]}"><img src="{b64img(out / sh["frames"]["anchor"], 160)}">'
        f'<span>{sh["index"]:02d}</span></a>'
        for sh in shots if sh.get("frames", {}).get("anchor")
    )

    # Context section
    ctx_html = "".join(f"<dt>{lbl}</dt><dd>{e(ctx[k])}</dd>" for k, lbl in LABELS if ctx.get(k))

    # Beats timeline (for tipo B)
    beats_html = ""
    if is_tipo_b and beats:
        beat_items = []
        for b in beats:
            # Find closest keyframe
            t_mid = (float(b.get("inicio", 0)) + float(b.get("fim", 0))) / 2
            kf_img = ""
            # Try to find a keyframe near t_mid from any shot
            for sh in shots:
                for kf in sh.get("keyframes", []):
                    if abs(kf["time"] - t_mid) < 1.5:
                        kf_path = out / kf["file"]
                        if kf_path.exists():
                            kf_img = b64img(kf_path, 200)
                        break
                if kf_img:
                    break
            img_tag = f'<img src="{kf_img}" class="beat-thumb">' if kf_img else ""
            beat_items.append(f"""
<div class="beat">
  {img_tag}
  <div class="beat-body">
    <span class="beat-time">{e(str(b.get('inicio','')))} – {e(str(b.get('fim','')))}</span>
    <strong>{e(b.get('acao',''))}</strong>
    <span class="beat-meta">Câmera: {e(b.get('camera',''))} | Áudio: {e(b.get('audio',''))}</span>
  </div>
</div>""")
        beats_html = f'<section><h2>Beats / Momentos de ação</h2><div class="beats">{"".join(beat_items)}</div></section>'

    # Scene cards (for multi-ancora) or keyframe grid (for tipo B)
    cards_html = ""
    if is_tipo_b:
        # For tipo B: keyframe grid instead of shot cards
        kf_items = []
        for sh in shots:
            for kf in sh.get("keyframes", []):
                kf_path = out / kf["file"]
                if kf_path.exists():
                    kf_items.append(
                        f'<figure><img src="{b64img(kf_path, 240)}" loading="lazy">'
                        f'<figcaption>{kf["time"]:.1f}s</figcaption></figure>'
                    )
        cam_sum = shots[0].get("camera_summary", "") if shots else ""
        motion_peaks = shots[0].get("motion_peaks", []) if shots else []
        peaks_html = ""
        if motion_peaks:
            peaks_html = ("<p><strong>Picos de movimento:</strong> " +
                          ", ".join(f'{p["t"]:.2f}s (score {p["motion"]:.3f})'
                                    for p in motion_peaks) + "</p>")
        cards_html = (f'<section><h2>Keyframes ({len(kf_items)} frames)</h2>'
                      f'<p>Câmera dominante: <strong>{e(cam_sum)}</strong></p>'
                      f'{peaks_html}'
                      f'<div class="kf-grid">{"".join(kf_items)}</div></section>')
    else:
        # Multi-ancora: render shot cards
        raw_cards = []
        for sh in shots:
            if not sh.get("frames", {}).get("anchor"):
                continue
            fr = sh["frames"]
            # Anchor image
            anchor_src = b64img(out / fr["anchor"])
            # Extra frames (mid, end)
            extra = "".join(
                f'<figure><img src="{b64img(out / fr[t], 220)}" loading="lazy">'
                f'<figcaption>{lbl}</figcaption></figure>'
                for t, lbl in (("mid", "meio"), ("end", "fim")) if t in fr
            )
            # Keyframes
            kf_html = ""
            if sh.get("keyframes"):
                kf_items = "".join(
                    f'<figure><img src="{b64img(out / kf["file"], 180)}" loading="lazy">'
                    f'<figcaption>{kf["time"]:.1f}s</figcaption></figure>'
                    for kf in sh["keyframes"]
                    if (out / kf["file"]).exists()
                )
                if kf_items:
                    kf_html = f'<div class="kf-row">{kf_items}</div>'
            # Camera movement
            cam_html = ""
            if sh.get("camera_movement"):
                cam_entries = ", ".join(
                    f'{m["t"]:.1f}s:{m["type"]}'
                    for m in sh["camera_movement"][:6]
                )
                cam_html = f'<p class="cam-info">Câmera: {e(sh.get("camera_summary",""))} ({e(cam_entries)})</p>'
            # Fields
            fields = "".join(render_copy_field(k, lbl, note(sh, k)) for k, lbl in SCENE_FIELDS)
            raw_cards.append((sh["index"], f"""
<article class="card" id="c{sh['index']}">
  <div class="media">
    <img class="anchor" src="{anchor_src}" loading="lazy">
    <div class="extra">{extra}</div>
    {kf_html}
  </div>
  <div class="body">
    <h3><span class="num">{sh['index']:02d}</span> {e(note(sh, 'titulo'))}</h3>
    <p class="time">{ts(sh['start'])} → {ts(sh['end'])} · {sh['duration']:.1f}s · entrada: {e(sh.get('entrada', ''))}</p>
    {cam_html}
    <blockquote>{e(sh.get('speech') or '— sem fala —')}</blockquote>
    <dl>{fields}</dl>
  </div>
</article>"""))
        cards_html = "<h2>Cenas</h2>" + "".join(c for _, c in raw_cards)

    # Transcription
    tr_html = ("".join(
        f'<p><span class="t">{ts(s["start"])}</span> {e(s["text"])}</p>'
        for s in tr["segments"])
        if tr else "<p><em>Transcrição indisponível.</em></p>")

    # Grade verification section
    grade_html = ""
    if grade_files:
        grade_imgs = []
        for i, gp in enumerate(grade_files):
            gpath = out / gp
            if gpath.exists():
                grade_imgs.append(
                    f'<img src="{b64img(gpath, 1200)}" class="grade-img" loading="lazy" '
                    f'title="Grade {i+1}">'
                )
        if grade_imgs:
            grade_html = (
                '<details class="grade-details"><summary>Como a contagem foi verificada '
                f'({len(grade_imgs)} grade(s))</summary>'
                '<p>Cada frame está marcado com seu timestamp. '
                'Zoom/pan/tremida contínuos NÃO contam como corte. '
                'Flash branco/preto no meio NÃO conta como corte (apenas se o conteúdo antes e depois for diferente).</p>'
                '<div class="grade-grid">' + "".join(grade_imgs) + '</div>'
                '</details>'
            )

    # Ficha do personagem (suporta dict ou lista de dicts)
    ficha_html = ""
    if ficha:
        fichas_list = ficha if isinstance(ficha, list) else [ficha]
        inner = ""
        for fp in fichas_list:
            inner += f"""<dl>
  <dt>Nome</dt><dd>{e(fp.get('nome',''))}</dd>
  <dt>Descrição base</dt><dd>{e(fp.get('descricao_base',''))}</dd>
  {prompt_block('Prompt de base (EN)', fp.get('descricao_prompt_en',''))}
</dl>"""
        ficha_html = f'<section class="ficha"><h2>Ficha{"s" if len(fichas_list) > 1 else ""} do Personagem</h2>{inner}</section>'

    # Como modelar
    como_html = ""
    if como_modelar:
        formula = como_modelar.get("formula", [])
        variacoes = como_modelar.get("variacoes", [])
        formula_html = "".join(f"<li>{e(p)}</li>" for p in formula)
        var_html = "".join(f"<li>{e(v)}</li>" for v in variacoes)
        como_html = f"""<section>
<h2>Como Modelar</h2>
{'<ol>' + formula_html + '</ol>' if formula_html else ''}
{'<h3>Variações</h3><ul>' + var_html + '</ul>' if var_html else ''}
</section>"""

    # tipo justificativa
    tipo_just_html = f'<p class="tipo-just">{e(tipo_just)}</p>' if tipo_just else ""

    # Stats line
    stats = f"{a['duration']}s · {len(shots)} imagens âncora · {a['duration'] / max(1, len(shots)):.1f}s por cena"
    if meta.get("view_count") is not None:
        stats += f" · {meta['view_count']:,} views".replace(",", ".")

    _CSS = """\
<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Storyboard TikTok</title>
<style>
:root{--bg:#f6f5f2;--fg:#1b1b1d;--muted:#6b6b72;--card:#fff;--line:#e4e2dc;--acc:#e4405f;--acc2:#4f8ef7}
@media(prefers-color-scheme:dark){:root{--bg:#121214;--fg:#ececef;--muted:#9a9aa3;--card:#1c1c20;--line:#2c2c32;--acc:#ff5c7a;--acc2:#6ea8ff}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.55 system-ui,sans-serif}
main{max-width:1150px;margin:auto;padding:24px 16px 64px}h1{margin:0 0 4px;font-size:26px}
.sub{color:var(--muted);margin:0 0 12px}a{color:var(--acc)}
.badge{display:inline-block;padding:4px 14px;border-radius:20px;font-weight:700;font-size:13px;letter-spacing:.5px;margin-bottom:12px}
.badge-single{background:#e4405f;color:#fff}.badge-multi{background:#4f8ef7;color:#fff}
.badge-gen{background:#9b59b6;color:#fff}.badge-fl{background:#e67e22;color:#fff}.badge-real{background:#27ae60;color:#fff}
.tipo-just{color:var(--muted);font-size:13px;margin-bottom:16px}
.strip{display:flex;gap:8px;overflow-x:auto;padding-bottom:8px;margin-bottom:28px}
.strip a{position:relative;flex:0 0 auto}.strip img{height:150px;border-radius:8px;display:block}
.strip span{position:absolute;left:6px;top:6px;background:#000a;color:#fff;font-weight:700;font-size:12px;padding:1px 6px;border-radius:4px}
section{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:24px}
h2{margin:0 0 12px;font-size:19px}h3{margin:0;font-size:17px}
dt{font-weight:650;margin-top:10px}dd{margin:2px 0 6px;color:var(--fg);white-space:pre-wrap}
.card{display:grid;grid-template-columns:minmax(0,310px) 1fr;gap:20px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin-bottom:16px}
@media(max-width:700px){.card{grid-template-columns:1fr}}
.anchor{width:100%;border-radius:10px;display:block}.extra{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}
.extra figure{margin:0;flex:1 1 80px}.extra img{width:100%;border-radius:6px;opacity:.9}figcaption{font-size:12px;color:var(--muted);text-align:center}
.num{color:var(--acc)}.time{color:var(--muted);margin:2px 0 8px;font-size:13px}
.cam-info{color:var(--muted);font-size:12px;margin:2px 0 8px}
blockquote{margin:0 0 8px;padding:8px 12px;border-left:3px solid var(--acc);background:var(--bg);border-radius:4px;font-style:italic}
.kf-row{display:flex;gap:6px;overflow-x:auto;margin-top:10px;padding-bottom:4px}
.kf-row figure{margin:0;flex:0 0 auto;text-align:center}.kf-row img{height:90px;border-radius:5px}
.kf-row figcaption{font-size:11px;color:var(--muted)}
.kf-grid{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}
.kf-grid figure{margin:0;text-align:center;flex:0 0 auto}.kf-grid img{border-radius:7px;max-height:200px}
.kf-grid figcaption{font-size:12px;color:var(--muted)}
.beats{display:flex;flex-direction:column;gap:14px}.beat{display:flex;align-items:flex-start;gap:14px;padding:10px;background:var(--bg);border-radius:10px}
.beat-thumb{height:100px;border-radius:7px;flex:0 0 auto}.beat-body{display:flex;flex-direction:column;gap:4px}
.beat-time{font-size:12px;color:var(--muted)}.beat-meta{font-size:12px;color:var(--muted)}
pre.prompt{background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:10px 14px;font-size:13px;white-space:pre-wrap;word-break:break-word;margin:4px 0 6px}
.copy-btn{display:inline-block;margin-top:2px;padding:4px 12px;background:var(--acc2);color:#fff;border:none;border-radius:6px;cursor:pointer;font-size:12px}
.copy-btn:hover{opacity:.85}
.grade-details{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin-bottom:24px}
.grade-details summary{cursor:pointer;font-weight:600;font-size:15px}
.grade-grid{display:flex;flex-direction:column;gap:12px;margin-top:12px}
.grade-img{max-width:100%;border-radius:8px;border:1px solid var(--line)}
.ficha{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:24px}
.t{color:var(--muted);margin-right:8px;font-size:12px}.tr p{margin:4px 0}
</style></head><body><main>"""

    html_path = out / "storyboard.html"
    with open(html_path, "w", encoding="utf-8") as _fout:
        _fout.write(_CSS)
        _fout.write(
            f'\n<h1>Storyboard — {e(meta.get("title") or "vídeo")}</h1>'
            f'\n<p class="sub">@{e(str(meta.get("uploader_id") or meta.get("uploader") or "?"))}'
            f' · {e(stats)} · <a href="{e(a["source"])}">abrir original</a></p>'
            f'\n{badge_html}\n{tipo_just_html}'
            f'\n<div class="strip">{strip}</div>'
        )
        del strip
        _desc_html = f'<p>{e(meta["description"])}</p>' if meta.get("description") else ""
        _fout.write(f'\n<section><h2>Contexto</h2>{_desc_html}<dl>{ctx_html}</dl></section>')
        _fout.write(f'\n{beats_html}')
        del beats_html
        _fout.write(f'\n{cards_html}')
        del cards_html
        _fout.write(f'\n{ficha_html}')
        del ficha_html
        _fout.write(f'\n{como_html}')
        del como_html
        _fout.write(f'\n{grade_html}')
        del grade_html
        _fout.write(
            f'\n<section class="tr"><h2>Transcrição exata</h2>{tr_html}</section>'
            '\n</main></body></html>'
        )
        del tr_html
    print(f"ok: {out / 'storyboard.html'}\n    {out / 'storyboard.md'}\n    {out / 'storyboard.jpg'}")


if __name__ == "__main__":
    main()

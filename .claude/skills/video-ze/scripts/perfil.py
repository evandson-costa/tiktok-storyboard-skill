#!/usr/bin/env python3
"""
perfil.py — Lista vídeos de um perfil TikTok, calcula mediana e marca outliers/fracos.

Uso:
  python perfil.py <url_perfil> --out referencias/<usuario> [--n 50] [--papel formato|tema] [--baixar]
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from statistics import median


def run_yt_dlp_playlist(url: str, n: int) -> list[dict]:
    cmd = [
        "yt-dlp",
        "--flat-playlist",
        "-J",
        "--playlist-end", str(n),
        "--no-warnings",
        url,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        print(f"Erro: yt-dlp falhou com código {result.returncode}", file=sys.stderr)
        print(result.stderr[:2000], file=sys.stderr)
        sys.exit(1)
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as e:
        print(f"Erro: saída do yt-dlp não é JSON válido: {e}", file=sys.stderr)
        sys.exit(1)

    entries = data.get("entries") or []
    if not entries:
        print("Erro: yt-dlp não retornou vídeos. Verifique o URL e a conectividade.", file=sys.stderr)
        sys.exit(1)
    return entries


def parse_entry(e: dict) -> dict:
    return {
        "id": e.get("id", ""),
        "title": e.get("title") or e.get("description", "")[:120],
        "url": e.get("url") or e.get("webpage_url", ""),
        "view_count": e.get("view_count"),
        "like_count": e.get("like_count"),
        "comment_count": e.get("comment_count"),
        "repost_count": e.get("repost_count"),
        "duration": e.get("duration"),
        "upload_date": e.get("upload_date"),
        "description": (e.get("description") or "")[:300],
    }


def age_days(upload_date: str | None) -> float | None:
    if not upload_date or len(upload_date) < 8:
        return None
    try:
        dt = datetime.strptime(upload_date[:8], "%Y%m%d").replace(tzinfo=timezone.utc)
        return (datetime.now(tz=timezone.utc) - dt).days
    except ValueError:
        return None


def compute_stats(videos: list[dict]) -> dict:
    # Exclude videos < 3 days old from median calculation
    views = [
        v["view_count"]
        for v in videos
        if v["view_count"] is not None and (age_days(v.get("upload_date")) or 999) >= 3
    ]
    if not views:
        return {"median": None, "outlier_threshold": None, "fraco_threshold": None}
    med = median(views)
    return {
        "median": med,
        "outlier_threshold": med * 2,
        "fraco_threshold": med * 0.5,
    }


def classify(view_count: int | None, stats: dict, upload_date: str | None) -> str:
    if view_count is None:
        return "sem_dados"
    days = age_days(upload_date)
    if days is not None and days < 3:
        return "recente"
    if stats["outlier_threshold"] and view_count >= stats["outlier_threshold"]:
        return "outlier"
    if stats["fraco_threshold"] and view_count <= stats["fraco_threshold"]:
        return "fraco"
    return "normal"


def enrich(videos: list[dict], stats: dict) -> list[dict]:
    for v in videos:
        v["classificacao"] = classify(v["view_count"], stats, v.get("upload_date"))
        med = stats["median"]
        v["x_mediana"] = round(v["view_count"] / med, 1) if (med and v["view_count"] is not None) else None
    return videos


def download_and_analyze(videos: list[dict], out_dir: Path, papel: str, skill_dir: Path):
    outliers = [v for v in videos if v["classificacao"] == "outlier"]
    fracos = [v for v in videos if v["classificacao"] == "fraco"]
    to_download = outliers[:5] + fracos[:3]

    if not to_download:
        print("Nenhum vídeo selecionado para download (sem outliers nem fracos suficientes).")
        return

    storyboards_dir = Path("tiktok_storyboards")
    analyze_script = skill_dir.parent.parent / "tiktok-storyboard" / "scripts" / "analyze.py"
    if not analyze_script.exists():
        # Try global skill path
        analyze_script = Path.home() / ".claude/skills/tiktok-storyboard/scripts/analyze.py"

    for v in to_download:
        vid_id = v["id"]
        url = v["url"] or f"https://www.tiktok.com/@_/video/{vid_id}"
        print(f"\n--- Baixando {vid_id} ({v['classificacao']}, {v['x_mediana']}× mediana) ---")

        analyze_args = [sys.executable, str(analyze_script), url, "--out", str(storyboards_dir)]
        if papel == "tema":
            # Transcription only: use small whisper model, skip shot detection export
            analyze_args += ["--model", "small"]
        else:
            analyze_args += ["--model", "small"]

        result = subprocess.run(analyze_args, text=True, encoding="utf-8")
        if result.returncode != 0:
            print(f"  Aviso: analyze.py falhou para {vid_id} (código {result.returncode})")


def save_perfil_json(out_dir: Path, videos: list[dict], stats: dict, url: str, papel: str):
    out_dir.mkdir(parents=True, exist_ok=True)
    perfil = {
        "url": url,
        "papel": papel,
        "coletado_em": datetime.now(tz=timezone.utc).strftime("%Y-%m-%d"),
        "total_videos": len(videos),
        "mediana_views": stats["median"],
        "outlier_threshold": stats["outlier_threshold"],
        "fraco_threshold": stats["fraco_threshold"],
        "videos": videos,
    }
    path = out_dir / "perfil.json"
    path.write_text(json.dumps(perfil, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Salvo: {path}")


def print_summary(videos: list[dict], stats: dict):
    med = stats["median"]
    outliers = [v for v in videos if v["classificacao"] == "outlier"]
    fracos = [v for v in videos if v["classificacao"] == "fraco"]
    recentes = [v for v in videos if v["classificacao"] == "recente"]

    print(f"\n{'─'*60}")
    print(f"Total analisado : {len(videos)} vídeos")
    print(f"Mediana de views: {int(med):,}" if med else "Mediana         : indisponível")
    print(f"Outliers (≥2×)  : {len(outliers)}")
    print(f"Fracos (≤0.5×)  : {len(fracos)}")
    if recentes:
        print(f"Recentes (<3d)  : {len(recentes)} (excluídos da mediana)")
    print(f"{'─'*60}")

    if outliers:
        print("\nMaiores outliers:")
        for v in sorted(outliers, key=lambda x: -(x["view_count"] or 0))[:10]:
            title = (v["title"] or "")[:60]
            print(f"  {v['id']}  {v['view_count']:>10,}  {v['x_mediana']:>5}×  {title}")

    if fracos:
        print("\nMenores fracos:")
        for v in sorted(fracos, key=lambda x: (x["view_count"] or 0))[:5]:
            title = (v["title"] or "")[:60]
            print(f"  {v['id']}  {v['view_count']:>10,}  {v['x_mediana']:>5}×  {title}")


def main():
    parser = argparse.ArgumentParser(
        description="Lista vídeos de um perfil TikTok e calcula outliers/fracos."
    )
    parser.add_argument("url", help="URL do perfil TikTok (ex: https://www.tiktok.com/@usuario)")
    parser.add_argument("--out", required=True, help="Diretório de saída (ex: referencias/femyai)")
    parser.add_argument("--n", type=int, default=50, help="Número de vídeos a listar (padrão: 50)")
    parser.add_argument(
        "--papel",
        choices=["formato", "tema"],
        default="formato",
        help="Tipo de análise: 'formato' (estrutura/gancho) ou 'tema' (conteúdo). Padrão: formato",
    )
    parser.add_argument(
        "--baixar",
        action="store_true",
        help="Baixa os 5 maiores outliers + 3 menores fracos e roda analyze.py",
    )
    args = parser.parse_args()

    print(f"Listando {args.n} vídeos de: {args.url}")
    entries = run_yt_dlp_playlist(args.url, args.n)
    videos = [parse_entry(e) for e in entries]

    stats = compute_stats(videos)
    if stats["median"] is None:
        print("Erro: não foi possível calcular a mediana (nenhum vídeo com dados de views).", file=sys.stderr)
        sys.exit(1)

    videos = enrich(videos, stats)
    out_dir = Path(args.out)
    save_perfil_json(out_dir, videos, stats, args.url, args.papel)
    print_summary(videos, stats)

    if args.baixar:
        skill_dir = Path(__file__).parent
        download_and_analyze(videos, out_dir, args.papel, skill_dir)

    print("\nPróximo passo: escreva referencias/<usuario>/aprendizados.md (formato) ou temas.md (tema).")


if __name__ == "__main__":
    main()

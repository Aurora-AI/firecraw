#!/usr/bin/env python3
"""
RJ Prospector — Prospecção de órgãos públicos e empresas do Rio de Janeiro
Utiliza o Firecrawl local (localhost:3002) para busca, mapeamento e scraping.

Uso:
    python main.py                        # execução completa
    python main.py --only-search          # apenas pesquisa
    python main.py --max-entities 20      # limitar entidades
    python main.py --sector Saúde         # filtrar setor
    python main.py --resume results.json  # retomar de JSON salvo
"""
import sys
import os
import time
import json
import argparse
from datetime import datetime

# Adiciona o diretório pai ao path para importar modules/
sys.path.insert(0, os.path.dirname(__file__))

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.table import Table
from rich import box

from modules.searcher import search_all_entities
from modules.mapper import map_site
from modules.scraper import scrape_entity_contacts
from modules.validator import validate_emails, filter_high_quality
from modules.exporter import (
    save_json,
    export_csv_full,
    export_csv_by_sector,
    export_txt_report,
    export_csv_emails_only,
)

console = Console()

BANNER = """
╔══════════════════════════════════════════════════════════════════╗
║           RJ PROSPECTOR — Powered by Firecrawl Local            ║
║    Órgãos Públicos & Empresas Estatais — Estado do Rio de Janeiro ║
╚══════════════════════════════════════════════════════════════════╝
"""


def check_firecrawl():
    """Verifica se o Firecrawl está rodando."""
    import requests
    try:
        r = requests.get("http://localhost:3002/health", timeout=5)
        return r.status_code < 500
    except Exception:
        try:
            # Tenta scrape simples como alternativa de health check
            r = requests.post(
                "http://localhost:3002/v1/scrape",
                json={"url": "https://example.com", "formats": ["markdown"]},
                headers={"Authorization": "Bearer self-hosted"},
                timeout=10,
            )
            return True
        except Exception:
            return False


def print_summary_table(records: list[dict]):
    """Exibe tabela resumo no terminal."""
    table = Table(title="📊 Resumo por Setor", box=box.ROUNDED, show_footer=False)
    table.add_column("Setor", style="cyan", min_width=30)
    table.add_column("Entidades", justify="right", style="white")
    table.add_column("E-mails (alto)", justify="right", style="green")
    table.add_column("E-mails (total)", justify="right", style="yellow")
    table.add_column("Telefones", justify="right", style="magenta")

    sector_data: dict[str, dict] = {}
    for rec in records:
        s = rec.get("sector", "Outros")
        if s not in sector_data:
            sector_data[s] = {"entities": 0, "emails_high": 0, "emails_total": 0, "phones": 0}
        d = sector_data[s]
        d["entities"] += 1
        d["phones"] += len(rec.get("phones", []))
        for ev in rec.get("emails_validated", []):
            d["emails_total"] += 1
            if ev.get("quality") == "alto":
                d["emails_high"] += 1

    for sector in sorted(sector_data.keys(), key=lambda s: -sector_data[s]["entities"]):
        d = sector_data[sector]
        table.add_row(
            sector,
            str(d["entities"]),
            str(d["emails_high"]),
            str(d["emails_total"]),
            str(d["phones"]),
        )

    console.print(table)


def run_pipeline(args):
    console.print(BANNER, style="bold cyan")
    start_time = time.time()

    # ── 1. Verificar Firecrawl ──────────────────────────────────────────────
    console.print("\n[bold]① Verificando conexão com Firecrawl...[/bold]")
    if not check_firecrawl():
        console.print(Panel(
            "[red bold]Firecrawl não está acessível em localhost:3002\n\n"
            "Execute primeiro:\n"
            "  cd firecrawl-main\n"
            "  docker compose up[/red bold]",
            title="⚠ Erro de Conexão",
        ))
        sys.exit(1)
    console.print("[green]✓ Firecrawl online![/green]")

    # ── 2. Busca de entidades ───────────────────────────────────────────────
    if args.resume:
        console.print(f"\n[bold]② Carregando resultados de:[/bold] {args.resume}")
        with open(args.resume, "r", encoding="utf-8") as f:
            records = json.load(f)
        console.print(f"[green]✓ {len(records)} registros carregados.[/green]")
        # Pula para export se solicitado
        if args.only_export:
            _finalize(records, start_time)
            return
    else:
        console.print(f"\n[bold]② Pesquisando entidades do Rio de Janeiro...[/bold]")
        entities = search_all_entities()

        if args.max_entities:
            entities = entities[:args.max_entities]
            console.print(f"[dim]  (limitado a {args.max_entities} entidades)[/dim]")

        if not entities:
            console.print("[red]Nenhuma entidade encontrada. Verifique a conexão.[/red]")
            sys.exit(1)

        if args.only_search:
            save_json(entities, "entities")
            console.print("\n[bold]Busca concluída. Use --resume para continuar.[/bold]")
            return

        # ── 3. Mapear + Scrape ──────────────────────────────────────────────
        console.print(f"\n[bold]③ Mapeando e extraindo contatos ({len(entities)} sites)...[/bold]")
        records: list[dict] = []

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("{task.completed}/{task.total}"),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            task = progress.add_task("Processando...", total=len(entities))

            for entity in entities:
                progress.update(task, description=f"[cyan]{entity['title'][:40]}[/cyan]")

                # Mapear site
                urls = map_site(entity["url"])

                # Scrape contatos
                record = scrape_entity_contacts(entity, urls)

                # Validar e-mails
                validated = validate_emails(record.get("emails", []))
                record["emails_validated"] = validated
                record["emails_high_quality"] = [
                    e["email"] for e in validated if e["quality"] == "alto"
                ]

                records.append(record)
                progress.advance(task)

                # Salvar checkpoint a cada 10 registros
                if len(records) % 10 == 0:
                    save_json(records, "checkpoint")

        # Salvar JSON final
        save_json(records, "final")

    _finalize(records, start_time)


def _finalize(records: list[dict], start_time: float):
    """Exibe resumo e exporta arquivos."""
    duration = (time.time() - start_time) / 60
    stats = {"duration_min": duration}

    console.print(f"\n[bold]④ Exportando resultados...[/bold]")
    export_csv_full(records)
    export_csv_by_sector(records)
    export_csv_emails_only(records)
    export_txt_report(records, stats)

    console.print(f"\n[bold]⑤ Resumo Final[/bold]")
    print_summary_table(records)

    # Estatísticas gerais
    total_emails = sum(len(r.get("emails_validated", [])) for r in records)
    total_high = sum(
        sum(1 for e in r.get("emails_validated", []) if e.get("quality") == "alto")
        for r in records
    )
    total_phones = sum(len(r.get("phones", [])) for r in records)

    console.print(Panel(
        f"[green]✓ {len(records)} entidades processadas\n"
        f"✓ {total_emails} e-mails extraídos ({total_high} de alta qualidade)\n"
        f"✓ {total_phones} telefones encontrados\n"
        f"✓ Concluído em {duration:.1f} minutos\n\n"
        f"[bold]Arquivos salvos em:[/bold] ./output/",
        title="🎯 Prospecção Concluída",
        style="green",
    ))


def main():
    parser = argparse.ArgumentParser(
        description="RJ Prospector — Prospecção de órgãos e empresas do RJ",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--only-search", action="store_true",
        help="Apenas busca entidades, sem scraping",
    )
    parser.add_argument(
        "--only-export", action="store_true",
        help="Apenas exporta de um JSON existente (requer --resume)",
    )
    parser.add_argument(
        "--resume", type=str, metavar="JSON",
        help="Retomar de um arquivo JSON de checkpoint",
    )
    parser.add_argument(
        "--max-entities", type=int, metavar="N",
        help="Limitar número de entidades processadas",
    )
    parser.add_argument(
        "--sector", type=str, metavar="SETOR",
        help="Filtrar por setor específico",
    )

    args = parser.parse_args()
    run_pipeline(args)


if __name__ == "__main__":
    main()

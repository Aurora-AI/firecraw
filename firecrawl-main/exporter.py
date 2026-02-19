"""
Módulo de exportação — gera arquivos CSV e TXT dos resultados.
"""
import csv
import json
import os
from datetime import datetime
from rich.console import Console

console = Console()

TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")


def _ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def _filepath(name: str, ext: str) -> str:
    return os.path.join(OUTPUT_DIR, f"{name}_{TIMESTAMP}.{ext}")


# ── JSON (intermediário) ───────────────────────────────────────────────────────

def save_json(data: list[dict], label: str = "results") -> str:
    _ensure_output_dir()
    path = _filepath(label, "json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    console.print(f"[dim]  💾 JSON salvo: {path}[/dim]")
    return path


# ── CSV completo ───────────────────────────────────────────────────────────────

def export_csv_full(records: list[dict], label: str = "completo") -> str:
    """
    Um registro por e-mail encontrado.
    """
    _ensure_output_dir()
    path = _filepath(f"rj_contatos_{label}", "csv")

    fieldnames = [
        "setor", "titulo", "url", "descricao",
        "nome_contato", "email", "qualidade_email",
        "email_generico", "telefones",
        "paginas_analisadas", "query_origem",
    ]

    rows: list[dict] = []
    for rec in records:
        phones_str = " | ".join(rec.get("phones", []))
        names = rec.get("names", [])
        emails_validated = rec.get("emails_validated", [])

        if not emails_validated:
            # Sem e-mail, ainda registra a entidade
            rows.append({
                "setor": rec.get("sector", ""),
                "titulo": rec.get("title", ""),
                "url": rec.get("url", ""),
                "descricao": rec.get("description", "")[:200],
                "nome_contato": " | ".join(names[:3]),
                "email": "",
                "qualidade_email": "",
                "email_generico": "",
                "telefones": phones_str,
                "paginas_analisadas": rec.get("pages_scraped", 0),
                "query_origem": rec.get("query_origin", ""),
            })
        else:
            for ev in emails_validated:
                rows.append({
                    "setor": rec.get("sector", ""),
                    "titulo": rec.get("title", ""),
                    "url": rec.get("url", ""),
                    "descricao": rec.get("description", "")[:200],
                    "nome_contato": " | ".join(names[:3]),
                    "email": ev.get("email", ""),
                    "qualidade_email": ev.get("quality", ""),
                    "email_generico": "sim" if ev.get("generic") else "não",
                    "telefones": phones_str,
                    "paginas_analisadas": rec.get("pages_scraped", 0),
                    "query_origem": rec.get("query_origin", ""),
                })

    with open(path, "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig p/ Excel
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=";")
        writer.writeheader()
        writer.writerows(rows)

    console.print(f"[green]  ✓ CSV completo salvo: {path}  ({len(rows)} linhas)[/green]")
    return path


def export_csv_by_sector(records: list[dict]) -> list[str]:
    """Gera um CSV por setor."""
    _ensure_output_dir()

    sectors: dict[str, list[dict]] = {}
    for rec in records:
        s = rec.get("sector", "Outros")
        sectors.setdefault(s, []).append(rec)

    paths: list[str] = []
    for sector, recs in sectors.items():
        safe_name = sector.lower().replace(" ", "_").replace("&", "e").replace("/", "_")
        path = export_csv_full(recs, label=f"setor_{safe_name}")
        paths.append(path)

    return paths


def export_txt_report(records: list[dict], stats: dict) -> str:
    """Gera relatório textual legível."""
    _ensure_output_dir()
    path = _filepath("relatorio_rj", "txt")

    total_entities = len(records)
    total_emails = sum(len(r.get("emails_validated", [])) for r in records)
    total_high_quality = sum(
        sum(1 for e in r.get("emails_validated", []) if e.get("quality") == "alto")
        for r in records
    )
    total_phones = sum(len(r.get("phones", [])) for r in records)

    # Contagem por setor
    sector_counts: dict[str, int] = {}
    for rec in records:
        s = rec.get("sector", "Outros")
        sector_counts[s] = sector_counts.get(s, 0) + 1

    lines = [
        "=" * 70,
        "  RELATÓRIO DE PROSPECÇÃO — ÓRGÃOS E EMPRESAS RJ",
        f"  Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        "=" * 70,
        "",
        "── RESUMO EXECUTIVO ──────────────────────────────────────────────────",
        f"  Entidades encontradas    : {total_entities}",
        f"  E-mails extraídos        : {total_emails}",
        f"  E-mails qualidade ALTA   : {total_high_quality}",
        f"  Telefones extraídos      : {total_phones}",
        f"  Tempo total              : {stats.get('duration_min', 0):.1f} min",
        "",
        "── DISTRIBUIÇÃO POR SETOR ────────────────────────────────────────────",
    ]

    for sector, count in sorted(sector_counts.items(), key=lambda x: -x[1]):
        bar = "█" * min(count, 40)
        lines.append(f"  {sector:<35} {count:>4}  {bar}")

    lines += [
        "",
        "── CONTATOS DETALHADOS ───────────────────────────────────────────────",
        "",
    ]

    for rec in records:
        emails_val = rec.get("emails_validated", [])
        high = [e for e in emails_val if e.get("quality") == "alto"]
        medium = [e for e in emails_val if e.get("quality") == "médio"]
        best_emails = (high + medium)[:5]

        if not best_emails and not rec.get("phones"):
            continue

        lines += [
            f"  ┌─ {rec.get('title', 'Sem título')[:65]}",
            f"  │  URL    : {rec.get('url', '')}",
            f"  │  Setor  : {rec.get('sector', '')}",
        ]

        for ev in best_emails:
            q_icon = "★" if ev["quality"] == "alto" else "◆"
            lines.append(f"  │  E-mail : {q_icon} {ev['email']}  [{ev['quality']}]")

        for phone in rec.get("phones", [])[:3]:
            lines.append(f"  │  Tel    : {phone}")

        for name in rec.get("names", [])[:2]:
            lines.append(f"  │  Contato: {name}")

        lines.append("  └" + "─" * 65)
        lines.append("")

    lines += [
        "=" * 70,
        "  Legenda qualidade de e-mail:",
        "  ★ ALTO   — e-mail específico, domínio com MX verificado",
        "  ◆ MÉDIO  — genérico mas domínio válido (ex: contato@)",
        "=" * 70,
    ]

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    console.print(f"[green]  ✓ Relatório TXT salvo: {path}[/green]")
    return path


def export_csv_emails_only(records: list[dict]) -> str:
    """CSV enxuto apenas com e-mails de alta qualidade para importação."""
    _ensure_output_dir()
    path = _filepath("emails_alta_qualidade", "csv")

    fieldnames = ["email", "qualidade", "titulo", "setor", "url", "telefone"]
    rows: list[dict] = []

    for rec in records:
        phones = rec.get("phones", [])
        phone = phones[0] if phones else ""
        for ev in rec.get("emails_validated", []):
            if ev.get("quality") in ("alto", "médio"):
                rows.append({
                    "email": ev["email"],
                    "qualidade": ev["quality"],
                    "titulo": rec.get("title", ""),
                    "setor": rec.get("sector", ""),
                    "url": rec.get("url", ""),
                    "telefone": phone,
                })

    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=";")
        writer.writeheader()
        writer.writerows(rows)

    console.print(f"[green]  ✓ CSV e-mails qualificados: {path}  ({len(rows)} e-mails)[/green]")
    return path

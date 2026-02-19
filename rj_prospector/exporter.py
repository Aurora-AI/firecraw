"""
Módulo 6: Exporter - Exporta resultados em 4 formatos
- JSON (final_[timestamp].json para dashboard)
- Excel (.xlsx com abas por setor)
- CSV (simples, uma linha por contato)
- Report (HTML resumido)
"""
import json
import csv
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set, Tuple
import pandas as pd
from config import OUTPUT_DIR

logger = logging.getLogger(__name__)

class Exporter:
    def __init__(self, output_dir: str = OUTPUT_DIR):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def export_all(self, data: Dict) -> Dict[str, Path]:
        """
        Exporta em todos os 4 formatos.
        
        Args:
            data: {
                "entities": {
                    "Secretaria de Educação": {
                        "domain": "https://educacao.rj.gov.br",
                        "sector": "Educação",
                        "confidence": 0.95,
                        "emails": {"email@rj.gov.br": "★ Alto"},
                        "phones": {"(21) 9999-9999"},
                        "gestores": {"João Silva"},
                    }
                }
            }
        
        Returns:
            {format_name: file_path}
        """
        logger.info("📤 Exportando resultados...")
        
        files = {}
        
        files["json"] = self._export_json(data)
        files["excel"] = self._export_excel(data)
        files["csv"] = self._export_csv(data)
        files["html"] = self._export_html_report(data)
        
        logger.info(f"✓ Exportados em 4 formatos:\n")
        for fmt, path in files.items():
            logger.info(f"  {fmt.upper():<6} → {path}")
        
        return files
    
    def _export_json(self, data: Dict) -> Path:
        """Exporta para JSON (para dashboard)."""
        filepath = self.output_dir / f"final_{self.timestamp}.json"
        
        # Converte sets para lists para JSON serialization
        json_data = self._serialize_data(data)
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def _export_excel(self, data: Dict) -> Path:
        """Exporta para Excel com abas por setor."""
        filepath = self.output_dir / f"rj_prospector_{self.timestamp}.xlsx"
        
        # Agrupar por setor
        sectors = {}
        
        entities = data.get("entities", {})
        for entity_name, entity_data in entities.items():
            sector = entity_data.get("sector", "Outros")
            
            if sector not in sectors:
                sectors[sector] = []
            
            sectors[sector].append({
                "Entidade": entity_name,
                "Domínio": entity_data.get("domain", ""),
                "Setor": sector,
                "Confiança": f"{entity_data.get('confidence', 0):.0%}",
                "Emails (★)": ", ".join(
                    [e for e, v in entity_data.get("emails", {}).items() if v == "★ Alto"]
                ),
                "Emails (◆)": ", ".join(
                    [e for e, v in entity_data.get("emails", {}).items() if v == "◆ Médio"]
                ),
                "Telefones": ", ".join(entity_data.get("phones", set())),
                "Gestores": ", ".join(entity_data.get("gestores", set())),
            })
        
        # Criar Excel
        with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
            # Aba Resumo
            summary_data = {
                "Setor": list(sectors.keys()),
                "Total": [len(v) for v in sectors.values()],
            }
            pd.DataFrame(summary_data).to_excel(writer, sheet_name="Resumo", index=False)
            
            # Aba por setor
            for sector, rows in sectors.items():
                df = pd.DataFrame(rows)
                safe_sheet_name = sector[:31]  # Excel tem limite de 31 chars
                df.to_excel(writer, sheet_name=safe_sheet_name, index=False)
        
        return filepath
    
    def _export_csv(self, data: Dict) -> Path:
        """Exporta CSV simples (uma linha por contato)."""
        filepath = self.output_dir / f"rj_prospector_{self.timestamp}.csv"
        
        rows = []
        entities = data.get("entities", {})
        
        for entity_name, entity_data in entities.items():
            # Uma linha por e-mail
            for email, score in entity_data.get("emails", {}).items():
                rows.append({
                    "Entidade": entity_name,
                    "Domínio": entity_data.get("domain", ""),
                    "Setor": entity_data.get("sector", ""),
                    "Tipo_Contato": "Email",
                    "Contato": email,
                    "Score": score,
                    "Confiança Classificação": f"{entity_data.get('confidence', 0):.0%}",
                })
            
            # Uma linha por telefone
            for phone in entity_data.get("phones", set()):
                rows.append({
                    "Entidade": entity_name,
                    "Domínio": entity_data.get("domain", ""),
                    "Setor": entity_data.get("sector", ""),
                    "Tipo_Contato": "Telefone",
                    "Contato": phone,
                    "Score": "N/A",
                    "Confiança Classificação": f"{entity_data.get('confidence', 0):.0%}",
                })
        
        df = pd.DataFrame(rows)
        df.to_csv(filepath, index=False, encoding="utf-8-sig")
        
        return filepath
    
    def _export_html_report(self, data: Dict) -> Path:
        """Exporta relatório HTML resumido."""
        filepath = self.output_dir / f"report_{self.timestamp}.html"
        
        entities = data.get("entities", {})
        
        # Agrupa por setor
        sectors = {}
        for entity_name, entity_data in entities.items():
            sector = entity_data.get("sector", "Outros")
            if sector not in sectors:
                sectors[sector] = []
            sectors[sector].append(entity_name)
        
        # Gera HTML
        html_content = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RJ Prospector - Relatório</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; }}
        h1 {{ color: #333; text-align: center; }}
        .stat-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 20px 0; }}
        .stat-card {{ background: #f9f9f9; padding: 15px; border-left: 4px solid #0066cc; border-radius: 4px; }}
        .stat-card h3 {{ margin: 0; color: #0066cc; }}
        .stat-card .value {{ font-size: 2em; font-weight: bold; color: #333; }}
        .sector {{ margin: 20px 0; padding: 15px; background: #f0f8ff; border-radius: 4px; }}
        .sector h3 {{ color: #0066cc; margin-top: 0; }}
        .sector ul {{ margin: 10px 0; padding-left: 20px; }}
        .sector li {{ margin: 5px 0; }}
        .footer {{ margin-top: 30px; text-align: center; color: #666; font-size: 0.9em; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 RJ Prospector - Relatório de Coleta</h1>
        
        <div class="stat-grid">
            <div class="stat-card">
                <h3>Total de Entidades</h3>
                <div class="value">{len(entities)}</div>
            </div>
            <div class="stat-card">
                <h3>Setores Identificados</h3>
                <div class="value">{len(sectors)}</div>
            </div>
            <div class="stat-card">
                <h3>Total de E-mails</h3>
                <div class="value">{sum(len(e.get('emails', {})) for e in entities.values())}</div>
            </div>
            <div class="stat-card">
                <h3>Total de Telefones</h3>
                <div class="value">{sum(len(e.get('phones', set())) for e in entities.values())}</div>
            </div>
        </div>
        
        <h2>📊 Distribuição por Setor</h2>
        <div>
"""
        
        for sector in sorted(sectors.keys()):
            count = len(sectors[sector])
            html_content += f"""
        <div class="sector">
            <h3>{sector} ({count})</h3>
            <ul>
"""
            for entity in sorted(sectors[sector])[:10]:  # Top 10
                html_content += f"                <li>{entity}</li>\n"
            
            if len(sectors[sector]) > 10:
                html_content += f"                <li><em>... e mais {len(sectors[sector]) - 10}</em></li>\n"
            
            html_content += """
            </ul>
        </div>
"""
        
        html_content += f"""
        </div>
        
        <div class="footer">
            <p>📅 Relatório gerado em {datetime.now().strftime("%d/%m/%Y às %H:%M:%S")}</p>
            <p>Veja os arquivos JSON, Excel e CSV para dados completos.</p>
        </div>
    </div>
</body>
</html>
"""
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        return filepath
    
    def _serialize_data(self, data: Dict) -> Dict:
        """Converte sets para lists para JSON serialization."""
        serialized = {}
        
        entities = data.get("entities", {})
        serialized["entities"] = {}
        
        for entity_name, entity_data in entities.items():
            serialized["entities"][entity_name] = {
                "domain": entity_data.get("domain", ""),
                "sector": entity_data.get("sector", ""),
                "confidence": entity_data.get("confidence", 0),
                "emails": entity_data.get("emails", {}),  # dict é ok
                "phones": list(entity_data.get("phones", set())),
                "gestores": list(entity_data.get("gestores", set())),
            }
        
        return serialized


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Teste
    test_data = {
        "entities": {
            "Secretaria de Educação": {
                "domain": "https://educacao.rj.gov.br",
                "sector": "Educação",
                "confidence": 0.95,
                "emails": {"secretario@educacao.rj.gov.br": "★ Alto", "contato@educacao.rj.gov.br": "◆ Médio"},
                "phones": {"(21) 2999-9999", "(21) 3999-9999"},
                "gestores": {"João Silva", "Maria Santos"},
            }
        }
    }
    
    exporter = Exporter()
    files = exporter.export_all(test_data)

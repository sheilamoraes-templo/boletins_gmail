#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boletins_gmail - Bulletin HTML Renderer
=====================================

Transforms the JSON output from BulletinAgent into a responsive, branded HTML
email (or web page) with minimal inline CSS that works across most email clients.

Usage:
    from utils.bulletin_renderer import render_bulletin_html
    html = render_bulletin_html(bulletin_dict, brand={"logo_url": "...", "primary": "#0F172A"})

`bulletin_dict` is expected to follow the schema returned by BulletinAgent:
{
  "executive_summary": str,
  "segments": {
    <segment_key>: {
      "executive_summary": str,
      "weekly_summary": str,  # Resumo semanal que conecta todas as notícias
      "items": [{"title": str, "insight": str, "why_it_matters": str, "link": Optional[str]}],
      "selected_links": [{"title": str, "url": str}]  # Links das notícias selecionadas
    }, ...
  },
  "highlights": [str, ...]
}
"""

from html import escape
from typing import Any, Dict, List, Optional

DEFAULT_BRAND = {
    "logo_url": None,             # e.g., "https://.../logo.png"
    "primary": "#111827",        # Tailwind gray-900
    "secondary": "#6B7280",      # Tailwind gray-500
    "accent": "#2563EB",         # Tailwind blue-600
    "bg": "#F9FAFB",             # Tailwind gray-50
    "card_bg": "#FFFFFF",
    "border": "#E5E7EB",         # Tailwind gray-200
    "font_family": "-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Helvetica,Arial,sans-serif",
}

SEGMENT_TITLES = {
    "rh_gestao_pessoas": "Recursos Humanos & Gestão de Pessoas",
    "direito_corporativo": "Direito Corporativo",
    "marketing_comunicacao_jornalismo": "Marketing, Comunicação & Jornalismo",
}


def _css(brand: Dict[str, str]) -> str:
    """Gera CSS inline para o boletim."""
    return f"""
      body {{ margin:0; padding:0; background:{brand['bg']}; font-family:{brand['font_family']}; color:{brand['primary']}; }}
      .container {{ max-width: 760px; margin:0 auto; padding: 24px 16px; }}
      .card {{ background:{brand['card_bg']}; border:1px solid {brand['border']}; border-radius: 12px; padding:20px; margin-bottom:16px; }}
      .kicker {{ color:{brand['secondary']}; font-size:12px; letter-spacing: .06em; text-transform: uppercase; margin:0 0 8px; }}
      h1 {{ font-size:22px; line-height:1.3; margin: 12px 0 16px; }}
      h2 {{ font-size:18px; margin: 4px 0 10px; }}
      h3 {{ font-size:16px; margin: 0 0 8px; }}
      p {{ font-size:14px; line-height:1.6; margin: 6px 0; }}
      ul {{ padding-left: 20px; margin: 8px 0; }}
      li {{ margin: 6px 0; }}
      .pill {{ display:inline-block; font-size:11px; padding:4px 8px; border-radius:999px; background:{brand['bg']}; border:1px solid {brand['border']}; color:{brand['secondary']}; }}
      .btn {{ display:inline-block; padding:10px 14px; background:{brand['accent']}; color:#fff !important; text-decoration:none; border-radius:10px; font-size:14px; }}
      .muted {{ color:{brand['secondary']}; }}
      .logo {{ width: 140px; height:auto; display:block; margin: 0 0 16px; }}
      .divider {{ height:1px; background:{brand['border']}; margin: 18px 0; }}
    """


def _header_html(brand: Dict[str, str]) -> str:
    """Gera o cabeçalho do boletim."""
    logo_html = ""
    if brand.get("logo_url"):
        logo_url = escape(brand["logo_url"])
        logo_html = f'<img src="{logo_url}" class="logo" alt="Logo" />'
    return f"""
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-bottom: 12px;">
        <tr>
          <td>{logo_html}</td>
          <td align="right"><span class="pill">Boletim Executivo</span></td>
        </tr>
      </table>
    """


def _exec_summary_html(text: str) -> str:
    """Gera HTML para o sumário executivo."""
    text = escape(text or "")
    # try bullet-ize if lines
    if "\n" in text:
        items = [escape(x.strip()) for x in text.split("\n") if x.strip()]
        lis = "".join(f"<li>{x}</li>" for x in items)
        return f"<div class=card><div class=kicker>Sumário Executivo</div><ul>{lis}</ul></div>"
    return f"<div class=card><div class=kicker>Sumário Executivo</div><p>{text}</p></div>"


def _segment_block_html(key: str, data: Dict[str, Any], brand: Dict[str, str]) -> str:
    """Gera HTML para um bloco de segmento."""
    title = SEGMENT_TITLES.get(key, key.title())
    exec_text = escape(data.get("executive_summary", ""))
    weekly_summary = escape(data.get("weekly_summary", ""))
    items = data.get("items", []) or []
    selected_links = data.get("selected_links", []) or []

    parts = [f"<div class=card><div class=kicker>{escape(title)}</div>"]
    
    # Sumário executivo do segmento
    if exec_text:
        if "\n" in exec_text:
            bullets = [escape(x.strip()) for x in exec_text.split("\n") if x.strip()]
            parts.append("<ul>" + "".join(f"<li>{b}</li>" for b in bullets) + "</ul>")
        else:
            parts.append(f"<p class=muted>{exec_text}</p>")
    
    # Resumo semanal que conecta todas as notícias
    if weekly_summary:
        parts.append("<div class=divider></div>")
        parts.append(f"<h3>📅 Resumo da Semana</h3>")
        parts.append(f"<p>{weekly_summary}</p>")
    
    # Destaques com insights
    if items:
        parts.append("<div class=divider></div>")
        parts.append("<h3>⭐ Destaques da Semana</h3>")
        for item in items:
            t = escape(item.get("title", ""))
            i = escape(item.get("insight", ""))
            w = escape(item.get("why_it_matters", ""))
            link = item.get("link")
            parts.append("<div style='margin:10px 0 14px;'>")
            if link:
                parts.append(f"<h4><a href='{escape(link)}' style='color:inherit;text-decoration:none;'>{t}</a></h4>")
            else:
                parts.append(f"<h4>{t}</h4>")
            parts.append(f"<p><strong>Insight:</strong> {i}</p>")
            parts.append(f"<p class=muted><strong>Por que importa:</strong> {w}</p>")
            if link:
                parts.append(f"<p style='margin-top:8px;'><a class='btn' href='{escape(link)}'>Ler matéria</a></p>")
            parts.append("</div>")
    
    # Links das notícias selecionadas
    if selected_links:
        parts.append("<div class=divider></div>")
        parts.append("<h3>📰 Notícias Selecionadas</h3>")
        parts.append("<ul>")
        for link_item in selected_links:
            link_title = escape(link_item.get("title", ""))
            link_url = escape(link_item.get("url", ""))
            parts.append(f"<li><a href='{link_url}' style='color:{brand['accent']};text-decoration:none;'>{link_title}</a></li>")
        parts.append("</ul>")
    
    parts.append("</div>")
    return "".join(parts)


def _highlights_html(items: List[str]) -> str:
    """Gera HTML para os destaques."""
    if not items:
        return ""
    lis = "".join(f"<li>{escape(x)}</li>" for x in items if x)
    return f"<div class=card><div class=kicker>Destaques</div><ul>{lis}</ul></div>"


def render_bulletin_html(bulletin: Dict[str, Any], brand: Optional[Dict[str, str]] = None) -> str:
    """Renderiza o boletim em HTML."""
    brand = {**DEFAULT_BRAND, **(brand or {})}
    css = _css(brand)
    header = _header_html(brand)

    exec_html = _exec_summary_html(bulletin.get("executive_summary", ""))
    segs = bulletin.get("segments", {}) or {}
    seg_html = "".join(_segment_block_html(k, v, brand) for k, v in segs.items())
    highlights = _highlights_html(bulletin.get("highlights", []) or [])

    return f"""
<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Boletim Executivo</title>
    <style>{css}</style>
  </head>
  <body>
    <div class="container">
      {header}
      {exec_html}
      {seg_html}
      {highlights}
      <div style="text-align:center; color:#9CA3AF; font-size:12px; padding:18px 0 6px;">Enviado por Boletins_gmail • Gerado automaticamente</div>
    </div>
  </body>
</html>
"""


def render_bulletin_text(bulletin: Dict[str, Any]) -> str:
    """Renderiza o boletim em texto simples."""
    lines = []
    
    # Sumário executivo
    exec_summary = bulletin.get("executive_summary", "")
    if exec_summary:
        lines.append("📋 SUMÁRIO EXECUTIVO")
        lines.append("=" * 50)
        lines.append(exec_summary)
        lines.append("")
    
    # Segmentos
    segments = bulletin.get("segments", {})
    for segment_key, segment_data in segments.items():
        title = SEGMENT_TITLES.get(segment_key, segment_key.title())
        lines.append(f"📊 {title.upper()}")
        lines.append("-" * 50)
        
        # Sumário do segmento
        segment_exec = segment_data.get("executive_summary", "")
        if segment_exec:
            lines.append(segment_exec)
            lines.append("")
        
        # Resumo semanal
        weekly_summary = segment_data.get("weekly_summary", "")
        if weekly_summary:
            lines.append("📅 RESUMO DA SEMANA:")
            lines.append(weekly_summary)
            lines.append("")
        
        # Destaques do segmento
        items = segment_data.get("items", [])
        if items:
            lines.append("⭐ DESTAQUES DA SEMANA:")
            for i, item in enumerate(items, 1):
                title = item.get("title", "")
                insight = item.get("insight", "")
                why_matters = item.get("why_it_matters", "")
                link = item.get("link", "")
                
                lines.append(f"{i}. {title}")
                lines.append(f"   Insight: {insight}")
                lines.append(f"   Por que importa: {why_matters}")
                if link:
                    lines.append(f"   Link: {link}")
                lines.append("")
        
        # Links selecionados
        selected_links = segment_data.get("selected_links", [])
        if selected_links:
            lines.append("📰 NOTÍCIAS SELECIONADAS:")
            for i, link_item in enumerate(selected_links, 1):
                title = link_item.get("title", "")
                url = link_item.get("url", "")
                lines.append(f"{i}. {title}")
                lines.append(f"   {url}")
                lines.append("")
    
    # Destaques
    highlights = bulletin.get("highlights", [])
    if highlights:
        lines.append("⭐ DESTAQUES")
        lines.append("=" * 50)
        for highlight in highlights:
            lines.append(f"• {highlight}")
        lines.append("")
    
    lines.append("---")
    lines.append("Enviado por Boletins_gmail • Gerado automaticamente")
    
    return "\n".join(lines)


# ============================================================================
# TESTE DO RENDERER
# ============================================================================

def test_bulletin_renderer():
    """Testa o renderer com dados de exemplo."""
    # Dados de teste
    sample = {
        "executive_summary": "• Mercado de trabalho aquece em tech\n• STF julga tema tributário de alto impacto",
        "segments": {
            "rh_gestao_pessoas": {
                "executive_summary": "Contratações em alta; políticas de home office em revisão",
                "items": [
                    {"title": "Empresa X anuncia 300 vagas", "insight": "Foco em dados e IA", "why_it_matters": "Sinal de reaquecimento do setor", "link": "https://example.com"}
                ]
            }
        },
        "highlights": ["Novas regras de SEO anunciadas pelo Google"],
    }
    
    # Testar renderização HTML
    html = render_bulletin_html(sample)
    print("HTML gerado:")
    print(html)
    
    # Testar renderização texto
    text = render_bulletin_text(sample)
    print("\nTexto gerado:")
    print(text)

if __name__ == "__main__":
    test_bulletin_renderer()

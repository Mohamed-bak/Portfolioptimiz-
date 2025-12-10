"""
PortfoliOptimiz - Module de génération de rapports par onglet
Export TXT, MD, CSV pour chaque section
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Optional, Any
import io


def generate_section_report_txt(section_name: str, data: Dict[str, Any], 
                                author_name: str = "BAK Mohamed") -> str:
    """Génère un rapport TXT pour une section spécifique."""
    
    lines = []
    date_str = datetime.now().strftime("%d/%m/%Y à %H:%M")
    
    lines.append("=" * 70)
    lines.append(f"  RAPPORT - {section_name.upper()}")
    lines.append("=" * 70)
    lines.append(f"  Date: {date_str}")
    lines.append(f"  Généré par: PortfoliOptimiz v1.0")
    lines.append(f"  Auteur: {author_name}")
    lines.append("=" * 70)
    lines.append("")
    
    # Contenu selon la section
    if section_name == "Données & Préparation":
        if 'metadata' in data:
            meta = data['metadata']
            lines.append("  INFORMATIONS SUR LES DONNÉES")
            lines.append("  " + "-" * 40)
            lines.append(f"  Source       : {meta.get('source', 'N/A')}")
            lines.append(f"  Période      : {meta.get('start_date', 'N/A')} - {meta.get('end_date', 'N/A')}")
            lines.append(f"  Actifs       : {meta.get('n_assets', 0)}")
            lines.append(f"  Observations : {meta.get('n_observations', 0)}")
            lines.append("")
        
        if 'estimated_params' in data:
            est = data['estimated_params']
            lines.append("  RENDEMENTS ESPÉRÉS (ANNUALISÉS)")
            lines.append("  " + "-" * 40)
            for asset, ret in est.get('r', {}).items():
                vol = est.get('volatility', {}).get(asset, 0) if isinstance(est.get('volatility'), dict) else 0
                lines.append(f"  {asset:<10} : Rend={ret:>8.2%}  Vol={vol:>8.2%}")
            lines.append("")
    
    elif section_name == "Optimisation":
        if 'optimization_results' in data:
            opt = data['optimization_results']
            lines.append("  RÉSULTATS D'OPTIMISATION")
            lines.append("  " + "-" * 40)
            lines.append(f"  Rendement Espéré : {opt.get('expected_return', 0):.4%}")
            lines.append(f"  Volatilité       : {opt.get('volatility', 0):.4%}")
            lines.append(f"  Ratio de Sharpe  : {opt.get('sharpe_ratio', 0):.4f}")
            lines.append("")
            
            if 'weights' in opt:
                lines.append("  ALLOCATION OPTIMALE")
                lines.append("  " + "-" * 40)
                weights = opt['weights']
                if isinstance(weights, pd.Series):
                    for asset, w in weights.sort_values(ascending=False).items():
                        bar = "█" * int(w * 25)
                        lines.append(f"  {asset:<10} : {w:>7.2%}  {bar}")
            lines.append("")
    
    elif section_name == "Analyse du Risque":
        if 'risk_results' in data:
            risk = data['risk_results']
            lines.append("  MÉTRIQUES DE RISQUE")
            lines.append("  " + "-" * 40)
            
            if 'var_parametric' in risk:
                var_p = risk['var_parametric']
                lines.append(f"  VaR Paramétrique ({var_p.get('confidence', 0.95):.0%}) : {var_p.get('var_pct', 0):.4%}")
            
            if 'var_historical' in risk:
                var_h = risk['var_historical']
                lines.append(f"  VaR Historique   : {var_h.get('var_pct', 0):.4%}")
            
            if 'cvar' in risk:
                cvar = risk['cvar']
                lines.append(f"  CVaR (ES)        : {cvar.get('cvar_pct', 0):.4%}")
            lines.append("")
        
        if 'performance_indicators' in data:
            perf = data['performance_indicators']
            lines.append("  INDICATEURS DE PERFORMANCE")
            lines.append("  " + "-" * 40)
            for indicator, value in perf.items():
                if isinstance(value, float):
                    lines.append(f"  {indicator:<25} : {value:.4f}")
                else:
                    lines.append(f"  {indicator:<25} : {value}")
            lines.append("")
    
    elif section_name == "Backtesting":
        if 'backtest_results' in data:
            bt = data['backtest_results']
            metrics = bt.get('metrics', {})
            
            lines.append("  RÉSULTATS DU BACKTEST")
            lines.append("  " + "-" * 40)
            lines.append(f"  Rendement Total      : {metrics.get('total_return', 0):.2%}")
            lines.append(f"  Rendement Annualisé  : {metrics.get('annualized_return', 0):.2%}")
            lines.append(f"  Volatilité Annualisée: {metrics.get('annualized_volatility', 0):.2%}")
            lines.append(f"  Ratio de Sharpe      : {metrics.get('sharpe_ratio', 0):.3f}")
            
            max_dd = metrics.get('max_drawdown', {})
            if isinstance(max_dd, dict):
                lines.append(f"  Max Drawdown         : {max_dd.get('max_drawdown', 0):.2%}")
            else:
                lines.append(f"  Max Drawdown         : {max_dd:.2%}")
            lines.append("")
    
    # Footer
    lines.append("=" * 70)
    lines.append(f"  PortfoliOptimiz v1.0 | © 2025 - {author_name}")
    lines.append("=" * 70)
    
    return "\n".join(lines)


def generate_section_report_md(section_name: str, data: Dict[str, Any],
                               author_name: str = "BAK Mohamed") -> str:
    """Génère un rapport Markdown pour une section spécifique."""
    
    lines = []
    date_str = datetime.now().strftime("%d/%m/%Y à %H:%M")
    
    lines.append(f"# 📊 Rapport - {section_name}")
    lines.append("")
    lines.append(f"**Date:** {date_str}  ")
    lines.append(f"**Généré par:** PortfoliOptimiz v1.0  ")
    lines.append(f"**Auteur:** {author_name}")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    # Contenu selon la section
    if section_name == "Données & Préparation":
        if 'metadata' in data:
            meta = data['metadata']
            lines.append("## 📁 Informations sur les Données")
            lines.append("")
            lines.append("| Paramètre | Valeur |")
            lines.append("|-----------|--------|")
            lines.append(f"| Source | {meta.get('source', 'N/A')} |")
            lines.append(f"| Période | {meta.get('start_date', 'N/A')} - {meta.get('end_date', 'N/A')} |")
            lines.append(f"| Nombre d'actifs | {meta.get('n_assets', 0)} |")
            lines.append(f"| Observations | {meta.get('n_observations', 0)} |")
            lines.append("")
        
        if 'estimated_params' in data:
            est = data['estimated_params']
            lines.append("## 📈 Rendements Espérés (Annualisés)")
            lines.append("")
            lines.append("| Actif | Rendement | Volatilité |")
            lines.append("|-------|-----------|------------|")
            r = est.get('r', {})
            vol = est.get('volatility', {})
            if isinstance(r, pd.Series):
                for asset in r.index:
                    v = vol[asset] if isinstance(vol, pd.Series) else 0
                    lines.append(f"| {asset} | {r[asset]:.2%} | {v:.2%} |")
            lines.append("")
    
    elif section_name == "Optimisation":
        if 'optimization_results' in data:
            opt = data['optimization_results']
            lines.append("## 📈 Résultats d'Optimisation")
            lines.append("")
            lines.append("| Métrique | Valeur |")
            lines.append("|----------|--------|")
            lines.append(f"| Rendement Espéré | **{opt.get('expected_return', 0):.4%}** |")
            lines.append(f"| Volatilité | **{opt.get('volatility', 0):.4%}** |")
            lines.append(f"| Ratio de Sharpe | **{opt.get('sharpe_ratio', 0):.4f}** |")
            lines.append("")
            
            if 'weights' in opt:
                lines.append("## 📊 Allocation Optimale")
                lines.append("")
                lines.append("| Actif | Poids |")
                lines.append("|-------|-------|")
                weights = opt['weights']
                if isinstance(weights, pd.Series):
                    for asset, w in weights.sort_values(ascending=False).items():
                        lines.append(f"| {asset} | {w:.2%} |")
            lines.append("")
    
    elif section_name == "Analyse du Risque":
        if 'risk_results' in data:
            risk = data['risk_results']
            lines.append("## ⚠️ Métriques de Risque")
            lines.append("")
            lines.append("| Mesure | Valeur |")
            lines.append("|--------|--------|")
            
            if 'var_parametric' in risk:
                var_p = risk['var_parametric']
                lines.append(f"| VaR Paramétrique ({var_p.get('confidence', 0.95):.0%}) | **{var_p.get('var_pct', 0):.4%}** |")
            
            if 'var_historical' in risk:
                var_h = risk['var_historical']
                lines.append(f"| VaR Historique | **{var_h.get('var_pct', 0):.4%}** |")
            
            if 'cvar' in risk:
                cvar = risk['cvar']
                lines.append(f"| CVaR (ES) | **{cvar.get('cvar_pct', 0):.4%}** |")
            lines.append("")
        
        if 'performance_indicators' in data:
            perf = data['performance_indicators']
            lines.append("## 📊 Indicateurs de Performance")
            lines.append("")
            lines.append("| Indicateur | Valeur |")
            lines.append("|------------|--------|")
            for indicator, value in perf.items():
                if isinstance(value, float):
                    lines.append(f"| {indicator} | **{value:.4f}** |")
                else:
                    lines.append(f"| {indicator} | **{value}** |")
            lines.append("")
    
    elif section_name == "Backtesting":
        if 'backtest_results' in data:
            bt = data['backtest_results']
            metrics = bt.get('metrics', {})
            
            lines.append("## 📉 Résultats du Backtest")
            lines.append("")
            lines.append("| Métrique | Valeur |")
            lines.append("|----------|--------|")
            lines.append(f"| Rendement Total | **{metrics.get('total_return', 0):.2%}** |")
            lines.append(f"| Rendement Annualisé | **{metrics.get('annualized_return', 0):.2%}** |")
            lines.append(f"| Volatilité Annualisée | **{metrics.get('annualized_volatility', 0):.2%}** |")
            lines.append(f"| Ratio de Sharpe | **{metrics.get('sharpe_ratio', 0):.3f}** |")
            
            max_dd = metrics.get('max_drawdown', {})
            if isinstance(max_dd, dict):
                lines.append(f"| Max Drawdown | **{max_dd.get('max_drawdown', 0):.2%}** |")
            else:
                lines.append(f"| Max Drawdown | **{max_dd:.2%}** |")
            lines.append("")
    
    # Footer
    lines.append("---")
    lines.append("")
    lines.append(f"*💼 PortfoliOptimiz v1.0 | © 2025 - {author_name}*")
    
    return "\n".join(lines)


def generate_section_csv(section_name: str, data: Dict[str, Any]) -> str:
    """Génère un export CSV pour une section spécifique."""
    
    output = io.StringIO()
    
    if section_name == "Données & Préparation":
        if 'estimated_params' in data:
            est = data['estimated_params']
            r = est.get('r', pd.Series())
            vol = est.get('volatility', pd.Series())
            
            if isinstance(r, pd.Series):
                df = pd.DataFrame({
                    'Actif': r.index,
                    'Rendement': r.values,
                    'Volatilité': vol.values if isinstance(vol, pd.Series) else [0] * len(r)
                })
                df.to_csv(output, index=False)
    
    elif section_name == "Optimisation":
        if 'optimization_results' in data:
            opt = data['optimization_results']
            if 'weights' in opt:
                weights = opt['weights']
                if isinstance(weights, pd.Series):
                    df = pd.DataFrame({
                        'Actif': weights.index,
                        'Poids': weights.values
                    })
                    df.to_csv(output, index=False)
    
    elif section_name == "Analyse du Risque":
        if 'performance_indicators' in data:
            perf = data['performance_indicators']
            df = pd.DataFrame(list(perf.items()), columns=['Indicateur', 'Valeur'])
            df.to_csv(output, index=False)
        elif 'risk_results' in data:
            risk = data['risk_results']
            rows = []
            if 'var_parametric' in risk:
                rows.append(['VaR Paramétrique', risk['var_parametric'].get('var_pct', 0)])
            if 'var_historical' in risk:
                rows.append(['VaR Historique', risk['var_historical'].get('var_pct', 0)])
            if 'cvar' in risk:
                rows.append(['CVaR', risk['cvar'].get('cvar_pct', 0)])
            df = pd.DataFrame(rows, columns=['Métrique', 'Valeur'])
            df.to_csv(output, index=False)
    
    elif section_name == "Backtesting":
        if 'backtest_results' in data:
            bt = data['backtest_results']
            metrics = bt.get('metrics', {})
            rows = []
            for k, v in metrics.items():
                if isinstance(v, dict):
                    for k2, v2 in v.items():
                        rows.append([f"{k}_{k2}", v2])
                else:
                    rows.append([k, v])
            df = pd.DataFrame(rows, columns=['Métrique', 'Valeur'])
            df.to_csv(output, index=False)
    
    return output.getvalue()


def render_download_buttons(section_name: str, data: Dict[str, Any], 
                           author_name: str = "BAK Mohamed"):
    """Affiche les boutons de téléchargement pour une section."""
    import streamlit as st
    
    st.markdown("---")
    st.markdown("### 📥 Exporter les Résultats")
    
    col1, col2, col3 = st.columns(3)
    
    # Nom de fichier basé sur la section
    filename_base = section_name.lower().replace(" ", "_").replace("&", "et")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    
    with col1:
        txt_content = generate_section_report_txt(section_name, data, author_name)
        st.download_button(
            label="📄 Rapport TXT",
            data=txt_content,
            file_name=f"rapport_{filename_base}_{timestamp}.txt",
            mime="text/plain",
            use_container_width=True
        )
    
    with col2:
        md_content = generate_section_report_md(section_name, data, author_name)
        st.download_button(
            label="📝 Rapport MD",
            data=md_content,
            file_name=f"rapport_{filename_base}_{timestamp}.md",
            mime="text/markdown",
            use_container_width=True
        )
    
    with col3:
        csv_content = generate_section_csv(section_name, data)
        st.download_button(
            label="📊 Données CSV",
            data=csv_content,
            file_name=f"donnees_{filename_base}_{timestamp}.csv",
            mime="text/csv",
            use_container_width=True
        )

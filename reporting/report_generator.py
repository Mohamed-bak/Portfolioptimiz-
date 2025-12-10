"""
PortfoliOptimiz - Module de génération de rapports
Export en Markdown, TXT, HTML et PDF
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Optional, List
from pathlib import Path


def generate_markdown_report(
    data_info: Dict,
    statistics: Dict,
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    interpretations: Optional[Dict] = None,
    author: str = "PortfoliOptimiz",
    title: str = "Rapport d'Analyse de Portefeuille"
) -> str:
    """
    Génère un rapport complet au format Markdown.
    """
    report = []
    date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    
    # En-tête
    report.append(f"# {title}")
    report.append(f"\n**Auteur:** {author}")
    report.append(f"\n**Date:** {date_str}")
    report.append("\n---\n")
    
    # Table des matières
    report.append("## Table des Matières")
    report.append("1. [Résumé Exécutif](#résumé-exécutif)")
    report.append("2. [Données et Paramètres](#données-et-paramètres)")
    report.append("3. [Optimisation du Portefeuille](#optimisation-du-portefeuille)")
    report.append("4. [Analyse du Risque](#analyse-du-risque)")
    if backtest_results:
        report.append("5. [Backtest et Performance](#backtest-et-performance)")
    report.append("6. [Conclusions et Recommandations](#conclusions-et-recommandations)")
    report.append("\n---\n")
    
    # 1. Résumé exécutif
    report.append("## Résumé Exécutif")
    report.append("\n### Points Clés")
    
    if 'expected_return' in optimization_results:
        report.append(f"- **Rendement espéré:** {optimization_results['expected_return']:.2%}")
    if 'volatility' in optimization_results:
        report.append(f"- **Volatilité:** {optimization_results['volatility']:.2%}")
    if 'sharpe_ratio' in optimization_results:
        report.append(f"- **Ratio de Sharpe:** {optimization_results['sharpe_ratio']:.3f}")
    
    if interpretations and 'alerts' in interpretations:
        if interpretations['alerts']:
            report.append("\n### ⚠️ Alertes")
            for alert in interpretations['alerts']:
                report.append(f"- {alert}")
    
    report.append("\n---\n")
    
    # 2. Données et paramètres
    report.append("## Données et Paramètres")
    report.append("\n### Source des Données")
    report.append(f"- **Source:** {data_info.get('source', 'N/A')}")
    report.append(f"- **Période:** {data_info.get('start_date', 'N/A')} à {data_info.get('end_date', 'N/A')}")
    report.append(f"- **Nombre d'actifs:** {data_info.get('n_assets', 'N/A')}")
    report.append(f"- **Observations:** {data_info.get('n_observations', 'N/A')}")
    
    # Rendements moyens
    if 'r' in statistics:
        report.append("\n### Rendements Espérés (Annualisés)")
        report.append("| Actif | Rendement |")
        report.append("|-------|-----------|")
        for asset, ret in statistics['r'].items():
            report.append(f"| {asset} | {ret:.2%} |")
    
    report.append("\n---\n")
    
    # 3. Optimisation
    report.append("## Optimisation du Portefeuille")
    
    if 'weights' in optimization_results:
        report.append("\n### Allocation Optimale")
        report.append("| Actif | Poids |")
        report.append("|-------|-------|")
        for asset, weight in optimization_results['weights'].items():
            report.append(f"| {asset} | {weight:.2%} |")
    
    report.append("\n### Caractéristiques du Portefeuille")
    report.append(f"- **Rendement Espéré:** {optimization_results.get('expected_return', 0):.2%}")
    report.append(f"- **Volatilité:** {optimization_results.get('volatility', 0):.2%}")
    report.append(f"- **Ratio de Sharpe:** {optimization_results.get('sharpe_ratio', 0):.3f}")
    
    if 'utility' in optimization_results:
        report.append(f"- **Utilité:** {optimization_results['utility']:.4f}")
    
    report.append("\n---\n")
    
    # 4. Analyse du risque
    report.append("## Analyse du Risque")
    
    if 'var_parametric' in risk_results:
        var_p = risk_results['var_parametric']
        report.append(f"\n### Value-at-Risk (VaR) Paramétrique")
        report.append(f"- **VaR ({var_p.get('confidence', 95):.0f}%):** {var_p.get('var_pct', 0):.2%}")
    
    if 'var_historical' in risk_results:
        var_h = risk_results['var_historical']
        report.append(f"\n### Value-at-Risk (VaR) Historique")
        report.append(f"- **VaR ({var_h.get('confidence', 95):.0f}%):** {var_h.get('var_pct', 0):.2%}")
    
    if 'cvar' in risk_results:
        report.append(f"\n### Conditional VaR (CVaR)")
        report.append(f"- **CVaR:** {risk_results['cvar'].get('cvar_pct', 0):.2%}")
    
    if 'contributions' in risk_results:
        report.append("\n### Contributions au Risque")
        report.append("| Actif | Contribution |")
        report.append("|-------|-------------|")
        for asset, contrib in risk_results['contributions'].items():
            report.append(f"| {asset} | {contrib:.2%} |")
    
    report.append("\n---\n")
    
    # 5. Backtest
    if backtest_results:
        report.append("## Backtest et Performance")
        metrics = backtest_results.get('metrics', {})
        
        report.append("\n### Métriques de Performance")
        report.append(f"- **Rendement Total:** {backtest_results.get('total_return', 0):.2%}")
        report.append(f"- **Rendement Annualisé:** {metrics.get('annualized_return', 0):.2%}")
        report.append(f"- **Volatilité Annualisée:** {metrics.get('annualized_volatility', 0):.2%}")
        report.append(f"- **Ratio de Sharpe:** {metrics.get('sharpe_ratio', 0):.3f}")
        report.append(f"- **Ratio de Sortino:** {metrics.get('sortino_ratio', 0):.3f}")
        report.append(f"- **Ratio de Calmar:** {metrics.get('calmar_ratio', 0):.3f}")
        
        max_dd = metrics.get('max_drawdown', {})
        if isinstance(max_dd, dict):
            report.append(f"- **Max Drawdown:** {max_dd.get('max_drawdown', 0):.2%}")
        else:
            report.append(f"- **Max Drawdown:** {max_dd:.2%}")
        
        report.append(f"- **Hit Ratio:** {metrics.get('hit_ratio', 0):.1f}%")
        report.append(f"- **Valeur Finale:** {backtest_results.get('final_value', 0):,.0f} €")
        
        report.append("\n---\n")
    
    # 6. Conclusions
    report.append("## Conclusions et Recommandations")
    
    if interpretations:
        if interpretations.get('interpretations'):
            report.append("\n### Observations")
            for interp in interpretations['interpretations']:
                report.append(f"- {interp}")
        
        if interpretations.get('recommendations'):
            report.append("\n### Recommandations")
            for rec in interpretations['recommendations']:
                report.append(f"- {rec}")
    
    report.append("\n---\n")
    report.append(f"*Rapport généré automatiquement par PortfoliOptimiz le {date_str}*")
    
    return "\n".join(report)


def generate_txt_report(
    data_info: Dict,
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    title: str = "Rapport de Portefeuille"
) -> str:
    """
    Génère un rapport synthétique au format TXT.
    """
    lines = []
    date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    
    lines.append("=" * 70)
    lines.append(f"{title.upper():^70}")
    lines.append("=" * 70)
    lines.append(f"Date du rapport: {date_str}")
    lines.append("-" * 70)
    
    # Données
    lines.append("\n[DONNÉES]")
    lines.append(f"  Source:       {data_info.get('source', 'N/A')}")
    lines.append(f"  Période:      {data_info.get('start_date', 'N/A')} - {data_info.get('end_date', 'N/A')}")
    lines.append(f"  Actifs:       {data_info.get('n_assets', 'N/A')}")
    lines.append(f"  Observations: {data_info.get('n_observations', 'N/A')}")
    
    # Optimisation
    lines.append("\n[PORTEFEUILLE OPTIMAL]")
    lines.append(f"  Rendement Espéré:  {optimization_results.get('expected_return', 0):>10.2%}")
    lines.append(f"  Volatilité:        {optimization_results.get('volatility', 0):>10.2%}")
    lines.append(f"  Ratio de Sharpe:   {optimization_results.get('sharpe_ratio', 0):>10.3f}")
    
    if 'weights' in optimization_results:
        lines.append("\n  Allocation:")
        for asset, weight in optimization_results['weights'].items():
            lines.append(f"    {asset:<15} {weight:>8.2%}")
    
    # Risque
    lines.append("\n[ANALYSE DU RISQUE]")
    if 'var_parametric' in risk_results:
        lines.append(f"  VaR Paramétrique:  {risk_results['var_parametric'].get('var_pct', 0):>10.2%}")
    if 'var_historical' in risk_results:
        lines.append(f"  VaR Historique:    {risk_results['var_historical'].get('var_pct', 0):>10.2%}")
    if 'cvar' in risk_results:
        lines.append(f"  CVaR (ES):         {risk_results['cvar'].get('cvar_pct', 0):>10.2%}")
    
    # Backtest
    if backtest_results:
        metrics = backtest_results.get('metrics', {})
        lines.append("\n[BACKTEST]")
        lines.append(f"  Rendement Total:      {backtest_results.get('total_return', 0):>10.2%}")
        lines.append(f"  Rendement Annualisé:  {metrics.get('annualized_return', 0):>10.2%}")
        lines.append(f"  Volatilité Ann.:      {metrics.get('annualized_volatility', 0):>10.2%}")
        lines.append(f"  Sharpe:               {metrics.get('sharpe_ratio', 0):>10.3f}")
        lines.append(f"  Sortino:              {metrics.get('sortino_ratio', 0):>10.3f}")
        
        max_dd = metrics.get('max_drawdown', {})
        if isinstance(max_dd, dict):
            lines.append(f"  Max Drawdown:         {max_dd.get('max_drawdown', 0):>10.2%}")
        else:
            lines.append(f"  Max Drawdown:         {max_dd:>10.2%}")
        
        lines.append(f"  Valeur Finale:        {backtest_results.get('final_value', 0):>10,.0f} €")
    
    lines.append("\n" + "=" * 70)
    lines.append("Généré par PortfoliOptimiz")
    lines.append("=" * 70)
    
    return "\n".join(lines)


def generate_pdf_report(
    data_info: Dict,
    statistics: Dict,
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    output_path: str = "rapport_portefeuille.pdf",
    title: str = "Rapport d'Analyse de Portefeuille",
    author_name: str = "BAK Mohamed",
    author_title: str = "Ingénieur en Finance et Ingénierie Décisionnelle"
) -> str:
    """
    Génère un rapport PDF professionnel avec page de garde.
    """
    try:
        from fpdf import FPDF
    except ImportError:
        raise ImportError("fpdf2 est requis. Installer avec: pip install fpdf2")
    
    import os
    from pathlib import Path
    
    class PDFReport(FPDF):
        def __init__(self):
            super().__init__()
            self.set_auto_page_break(auto=True, margin=20)
            self.chapter_num = 0
            
        def header(self):
            # Ne pas mettre de header sur la page de garde
            if self.page_no() > 1:
                self.set_font('Helvetica', 'I', 9)
                self.set_text_color(100, 100, 100)
                self.cell(0, 10, 'PortfoliOptimiz - Rapport d\'Analyse de Portefeuille', align='L')
                self.cell(0, 10, f'Page {self.page_no()}', align='R', ln=True)
                self.set_draw_color(30, 136, 229)
                self.line(10, 18, 200, 18)
                self.ln(5)
        
        def footer(self):
            if self.page_no() > 1:
                self.set_y(-15)
                self.set_font('Helvetica', 'I', 8)
                self.set_text_color(128, 128, 128)
                self.cell(0, 10, 'Document confidentiel - Usage interne uniquement', align='C')
        
        def cover_page(self, title, author_name, author_title, logo_path=None):
            """Crée une page de garde professionnelle."""
            self.add_page()
            
            # Logo en haut si disponible
            if logo_path and os.path.exists(logo_path):
                try:
                    self.image(logo_path, x=55, y=30, w=100)
                    self.ln(60)
                except:
                    self.ln(40)
            else:
                # Logo textuel si pas d'image
                self.ln(30)
                self.set_font('Helvetica', 'B', 28)
                self.set_text_color(30, 136, 229)
                self.cell(0, 15, 'PortfoliOptimiz', align='C', ln=True)
                self.set_font('Helvetica', '', 12)
                self.set_text_color(100, 100, 100)
                self.cell(0, 8, 'Gestion Quantitative de Portefeuille', align='C', ln=True)
                self.ln(20)
            
            # Ligne décorative
            self.set_draw_color(30, 136, 229)
            self.set_line_width(1)
            self.line(40, self.get_y(), 170, self.get_y())
            self.ln(20)
            
            # Titre du rapport
            self.set_font('Helvetica', 'B', 24)
            self.set_text_color(26, 35, 126)
            self.multi_cell(0, 12, title, align='C')
            self.ln(15)
            
            # Ligne décorative
            self.line(40, self.get_y(), 170, self.get_y())
            self.ln(30)
            
            # Informations de l'auteur
            self.set_font('Helvetica', '', 12)
            self.set_text_color(60, 60, 60)
            self.cell(0, 8, 'Rapport prepare par:', align='C', ln=True)
            self.ln(5)
            
            self.set_font('Helvetica', 'B', 16)
            self.set_text_color(26, 35, 126)
            self.cell(0, 10, author_name, align='C', ln=True)
            
            self.set_font('Helvetica', 'I', 11)
            self.set_text_color(80, 80, 80)
            self.cell(0, 8, author_title, align='C', ln=True)
            
            # Date en bas de page
            self.set_y(-50)
            self.set_font('Helvetica', '', 11)
            self.set_text_color(60, 60, 60)
            date_str = datetime.now().strftime('%d/%m/%Y')
            time_str = datetime.now().strftime('%H:%M')
            self.cell(0, 8, f'Date: {date_str}', align='C', ln=True)
            self.cell(0, 8, f'Heure: {time_str}', align='C', ln=True)
            
            # Ligne décorative en bas
            self.ln(5)
            self.set_draw_color(30, 136, 229)
            self.line(60, self.get_y(), 150, self.get_y())
        
        def table_of_contents(self):
            """Crée une page de sommaire."""
            self.add_page()
            
            self.set_font('Helvetica', 'B', 20)
            self.set_text_color(26, 35, 126)
            self.cell(0, 15, 'Sommaire', align='C', ln=True)
            self.ln(10)
            
            # Ligne décorative
            self.set_draw_color(30, 136, 229)
            self.line(30, self.get_y(), 180, self.get_y())
            self.ln(15)
            
            # Éléments du sommaire
            toc_items = [
                ('1. Resume Executif', 3),
                ('2. Donnees et Parametres', 3),
                ('3. Optimisation du Portefeuille', 4),
                ('4. Analyse du Risque', 5),
                ('5. Conclusions et Recommandations', 6)
            ]
            
            self.set_font('Helvetica', '', 12)
            self.set_text_color(40, 40, 40)
            
            for item, page in toc_items:
                # Titre
                self.cell(150, 10, item, align='L')
                # Numéro de page
                self.cell(0, 10, str(page), align='R', ln=True)
                # Ligne pointillée
                y = self.get_y() - 5
                self.set_draw_color(200, 200, 200)
                self.dashed_line(50, y, 180, y, 1, 2)
            
            self.ln(20)
            
            # Note
            self.set_font('Helvetica', 'I', 9)
            self.set_text_color(120, 120, 120)
            self.multi_cell(0, 5, 
                "Note: Ce rapport a ete genere automatiquement par PortfoliOptimiz. "
                "Les resultats presentes sont bases sur des donnees historiques et ne "
                "garantissent pas les performances futures.")
        
        def chapter_title(self, num, title):
            self.chapter_num = num
            self.set_font('Helvetica', 'B', 16)
            self.set_text_color(26, 35, 126)
            self.set_fill_color(240, 245, 255)
            self.cell(0, 12, f'{num}. {title}', ln=True, fill=True)
            self.ln(5)
        
        def section_title(self, title):
            self.set_font('Helvetica', 'B', 12)
            self.set_text_color(30, 136, 229)
            self.cell(0, 10, title, ln=True)
            self.ln(2)
        
        def body_text(self, text):
            self.set_font('Helvetica', '', 10)
            self.set_text_color(40, 40, 40)
            self.multi_cell(0, 6, text)
            self.ln(3)
        
        def add_metric_box(self, label, value, unit=''):
            self.set_font('Helvetica', '', 9)
            self.set_text_color(80, 80, 80)
            self.cell(50, 6, label, align='L')
            self.set_font('Helvetica', 'B', 10)
            self.set_text_color(26, 35, 126)
            self.cell(40, 6, f'{value}{unit}', align='R', ln=True)
        
        def add_table(self, headers, data, col_widths=None):
            if col_widths is None:
                col_widths = [190 // len(headers)] * len(headers)
            
            # En-tête
            self.set_font('Helvetica', 'B', 10)
            self.set_fill_color(30, 136, 229)
            self.set_text_color(255, 255, 255)
            
            for i, header in enumerate(headers):
                self.cell(col_widths[i], 8, header, border=1, fill=True, align='C')
            self.ln()
            
            # Données
            self.set_font('Helvetica', '', 9)
            self.set_text_color(40, 40, 40)
            
            fill = False
            for row in data:
                if fill:
                    self.set_fill_color(245, 249, 255)
                else:
                    self.set_fill_color(255, 255, 255)
                
                for i, cell in enumerate(row):
                    self.cell(col_widths[i], 7, str(cell), border=1, fill=True, align='C')
                self.ln()
                fill = not fill
            
            self.ln(5)
    
    # Créer le PDF
    pdf = PDFReport()
    
    # Chercher le logo
    logo_path = None
    possible_paths = [
        Path(__file__).parent.parent / 'assets' / 'logo.png',
        Path('assets/logo.png'),
        Path('/home/claude/portfolioptimiz/assets/logo.png')
    ]
    for path in possible_paths:
        if path.exists():
            logo_path = str(path)
            break
    
    # Page de garde
    pdf.cover_page(title, author_name, author_title, logo_path)
    
    # Sommaire
    pdf.table_of_contents()
    
    # Chapitre 1: Résumé Exécutif
    pdf.add_page()
    pdf.chapter_title(1, 'Resume Executif')
    
    summary_text = (
        f"Ce rapport presente l'analyse complete d'un portefeuille compose de "
        f"{data_info.get('n_assets', 'N/A')} actifs sur la periode du "
        f"{data_info.get('start_date', 'N/A')} au {data_info.get('end_date', 'N/A')}. "
        f"L'analyse inclut l'optimisation selon la theorie de Markowitz, "
        f"l'evaluation des risques (VaR, CVaR) et les metriques de performance."
    )
    pdf.body_text(summary_text)
    
    pdf.section_title('Metriques Cles')
    pdf.add_metric_box('Rendement Espere', f"{optimization_results.get('expected_return', 0)*100:.2f}", '%')
    pdf.add_metric_box('Volatilite', f"{optimization_results.get('volatility', 0)*100:.2f}", '%')
    pdf.add_metric_box('Ratio de Sharpe', f"{optimization_results.get('sharpe_ratio', 0):.3f}", '')
    
    if 'var_historical' in risk_results:
        pdf.add_metric_box('VaR (95%)', f"{risk_results['var_historical'].get('var_pct', 0)*100:.2f}", '%')
    
    # Chapitre 2: Données et Paramètres
    pdf.add_page()
    pdf.chapter_title(2, 'Donnees et Parametres')
    
    pdf.section_title('Source des Donnees')
    pdf.add_metric_box('Source', data_info.get('source', 'N/A'))
    pdf.add_metric_box('Periode', f"{data_info.get('start_date', 'N/A')} - {data_info.get('end_date', 'N/A')}")
    pdf.add_metric_box('Nombre d\'actifs', str(data_info.get('n_assets', 'N/A')))
    pdf.add_metric_box('Observations', str(data_info.get('n_observations', 'N/A')))
    
    if 'r' in statistics and isinstance(statistics['r'], (dict, pd.Series)):
        pdf.ln(5)
        pdf.section_title('Rendements Esperes Annualises')
        
        headers = ['Actif', 'Rendement']
        if isinstance(statistics['r'], pd.Series):
            data = [[asset, f"{ret*100:.2f}%"] for asset, ret in statistics['r'].items()]
        else:
            data = [[asset, f"{ret*100:.2f}%"] for asset, ret in statistics['r'].items()]
        
        pdf.add_table(headers, data, [100, 90])
    
    # Chapitre 3: Optimisation
    pdf.add_page()
    pdf.chapter_title(3, 'Optimisation du Portefeuille')
    
    pdf.section_title('Allocation Optimale')
    if 'weights' in optimization_results:
        headers = ['Actif', 'Poids']
        if isinstance(optimization_results['weights'], pd.Series):
            data = [[asset, f"{weight*100:.2f}%"] for asset, weight in optimization_results['weights'].items()]
        else:
            data = [[asset, f"{weight*100:.2f}%"] for asset, weight in optimization_results['weights'].items()]
        
        pdf.add_table(headers, data, [100, 90])
    
    pdf.section_title('Caracteristiques du Portefeuille')
    pdf.add_metric_box('Rendement Espere', f"{optimization_results.get('expected_return', 0)*100:.2f}", '%')
    pdf.add_metric_box('Volatilite', f"{optimization_results.get('volatility', 0)*100:.2f}", '%')
    pdf.add_metric_box('Ratio de Sharpe', f"{optimization_results.get('sharpe_ratio', 0):.3f}", '')
    
    if 'utility' in optimization_results:
        pdf.add_metric_box('Utilite', f"{optimization_results['utility']:.4f}", '')
    
    # Chapitre 4: Analyse du Risque
    pdf.add_page()
    pdf.chapter_title(4, 'Analyse du Risque')
    
    pdf.section_title('Value-at-Risk (VaR)')
    if 'var_parametric' in risk_results:
        pdf.add_metric_box('VaR Parametrique (95%)', 
                          f"{risk_results['var_parametric'].get('var_pct', 0)*100:.2f}", '%')
    if 'var_historical' in risk_results:
        pdf.add_metric_box('VaR Historique (95%)', 
                          f"{risk_results['var_historical'].get('var_pct', 0)*100:.2f}", '%')
    if 'cvar' in risk_results:
        pdf.add_metric_box('CVaR (Expected Shortfall)', 
                          f"{risk_results['cvar'].get('cvar_pct', 0)*100:.2f}", '%')
    
    if 'contributions' in risk_results:
        pdf.ln(5)
        pdf.section_title('Contributions au Risque')
        headers = ['Actif', 'Contribution']
        if isinstance(risk_results['contributions'], pd.Series):
            data = [[asset, f"{contrib*100:.2f}%"] for asset, contrib in risk_results['contributions'].items()]
        else:
            data = [[asset, f"{contrib*100:.2f}%"] for asset, contrib in risk_results['contributions'].items()]
        pdf.add_table(headers, data, [100, 90])
    
    # Chapitre 5: Backtest (si disponible)
    if backtest_results:
        pdf.add_page()
        pdf.chapter_title(5, 'Backtest et Performance')
        
        metrics = backtest_results.get('metrics', {})
        
        pdf.section_title('Metriques de Performance')
        pdf.add_metric_box('Rendement Total', f"{backtest_results.get('total_return', 0)*100:.2f}", '%')
        pdf.add_metric_box('Rendement Annualise', f"{metrics.get('annualized_return', 0)*100:.2f}", '%')
        pdf.add_metric_box('Volatilite Annualisee', f"{metrics.get('annualized_volatility', 0)*100:.2f}", '%')
        pdf.add_metric_box('Ratio de Sharpe', f"{metrics.get('sharpe_ratio', 0):.3f}", '')
        pdf.add_metric_box('Ratio de Sortino', f"{metrics.get('sortino_ratio', 0):.3f}", '')
        
        max_dd = metrics.get('max_drawdown', {})
        if isinstance(max_dd, dict):
            pdf.add_metric_box('Max Drawdown', f"{max_dd.get('max_drawdown', 0)*100:.2f}", '%')
        else:
            pdf.add_metric_box('Max Drawdown', f"{max_dd*100:.2f}", '%')
        
        pdf.add_metric_box('Valeur Finale', f"{backtest_results.get('final_value', 0):,.0f}", ' EUR')
    
    # Chapitre final: Conclusions
    pdf.add_page()
    pdf.chapter_title(6 if backtest_results else 5, 'Conclusions et Recommandations')
    
    sharpe = optimization_results.get('sharpe_ratio', 0)
    vol = optimization_results.get('volatility', 0)
    
    if sharpe > 1 and vol < 0.20:
        conclusion = (
            "Le portefeuille presente un excellent profil risque/rendement avec un ratio de Sharpe "
            f"de {sharpe:.3f}. La volatilite de {vol*100:.1f}% reste maitrisee. "
            "Recommandation: Maintenir l'allocation actuelle et surveiller les conditions de marche."
        )
    elif sharpe > 0.5:
        conclusion = (
            f"Le portefeuille affiche une performance correcte avec un Sharpe de {sharpe:.3f}. "
            "Des ajustements mineurs pourraient ameliorer le rapport rendement/risque. "
            "Recommandation: Envisager un reequilibrage pour optimiser l'allocation."
        )
    else:
        conclusion = (
            f"Le profil risque/rendement actuel (Sharpe: {sharpe:.3f}) suggere une revision "
            "de la strategie d'allocation. "
            "Recommandation: Reconsiderer la selection des actifs et les poids du portefeuille."
        )
    
    pdf.body_text(conclusion)
    
    # Avertissement
    pdf.ln(10)
    pdf.set_font('Helvetica', 'I', 8)
    pdf.set_text_color(120, 120, 120)
    pdf.multi_cell(0, 4, 
        "AVERTISSEMENT: Ce rapport est fourni a titre informatif uniquement. "
        "Les performances passees ne prejugent pas des performances futures. "
        "Les investissements comportent des risques de perte en capital.")
    
    # Sauvegarder
    pdf.output(output_path)
    
    return output_path


def generate_executive_summary(
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None
) -> str:
    """
    Génère un résumé exécutif concis.
    """
    summary = []
    date_str = datetime.now().strftime("%d/%m/%Y")
    
    summary.append("# RÉSUMÉ EXÉCUTIF")
    summary.append(f"*Date: {date_str}*\n")
    
    # Métriques clés
    summary.append("## Métriques Clés\n")
    summary.append("| Indicateur | Valeur | Statut |")
    summary.append("|------------|--------|--------|")
    
    # Rendement
    exp_ret = optimization_results.get('expected_return', 0)
    ret_status = "Bon" if exp_ret > 0.08 else "Modere" if exp_ret > 0.04 else "Faible"
    summary.append(f"| Rendement Espéré | {exp_ret:.2%} | {ret_status} |")
    
    # Volatilité
    vol = optimization_results.get('volatility', 0)
    vol_status = "Faible" if vol < 0.15 else "Moderee" if vol < 0.25 else "Elevee"
    summary.append(f"| Volatilité | {vol:.2%} | {vol_status} |")
    
    # Sharpe
    sharpe = optimization_results.get('sharpe_ratio', 0)
    sharpe_status = "Excellent" if sharpe > 1 else "Correct" if sharpe > 0.5 else "Insuffisant"
    summary.append(f"| Ratio de Sharpe | {sharpe:.3f} | {sharpe_status} |")
    
    summary.append("\n")
    
    # Recommandation principale
    summary.append("## Recommandation\n")
    
    if sharpe > 1 and vol < 0.20:
        summary.append("**Le portefeuille présente un excellent profil risque/rendement.** "
                      "Maintenir l'allocation actuelle et surveiller les conditions de marché.")
    elif sharpe > 0.5:
        summary.append("**Performance correcte.** Envisager une optimisation des poids "
                      "pour améliorer le ratio de Sharpe.")
    else:
        summary.append("**Révision recommandée.** Le profil risque/rendement actuel est sous-optimal. "
                      "Considérer une réallocation vers des actifs plus efficients.")
    
    return "\n".join(summary)


def generate_html_report(
    data_info: Dict,
    statistics: Dict,
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    title: str = "Rapport d'Analyse de Portefeuille"
) -> str:
    """
    Génère un rapport au format HTML avec styles intégrés.
    """
    date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    
    # Construction du HTML
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, sans-serif;
            line-height: 1.6;
            max-width: 1000px;
            margin: 0 auto;
            padding: 20px;
            background: linear-gradient(135deg, #F5F9FF 0%, #E3F2FD 100%);
        }}
        h1 {{
            color: #1A237E;
            border-bottom: 3px solid #1E88E5;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #1E88E5;
            margin-top: 30px;
        }}
        .card {{
            background: white;
            border-radius: 10px;
            padding: 20px;
            margin: 15px 0;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .metric {{
            display: inline-block;
            text-align: center;
            padding: 15px 25px;
            margin: 5px;
            background: linear-gradient(135deg, #1E88E5, #42A5F5);
            color: white;
            border-radius: 8px;
        }}
        .metric-value {{
            font-size: 24px;
            font-weight: bold;
        }}
        .metric-label {{
            font-size: 12px;
            opacity: 0.9;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }}
        th {{
            background: #1E88E5;
            color: white;
            padding: 12px;
            text-align: left;
        }}
        td {{
            padding: 10px;
            border-bottom: 1px solid #E3F2FD;
        }}
        tr:hover {{
            background: #F5F9FF;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #E3F2FD;
            color: #666;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <p><em>Généré le {date_str}</em></p>
    
    <div class="card">
        <h2>Métriques Clés</h2>
        <div class="metric">
            <div class="metric-value">{optimization_results.get('expected_return', 0):.2%}</div>
            <div class="metric-label">Rendement Espéré</div>
        </div>
        <div class="metric">
            <div class="metric-value">{optimization_results.get('volatility', 0):.2%}</div>
            <div class="metric-label">Volatilité</div>
        </div>
        <div class="metric">
            <div class="metric-value">{optimization_results.get('sharpe_ratio', 0):.3f}</div>
            <div class="metric-label">Ratio de Sharpe</div>
        </div>
    </div>
    
    <div class="card">
        <h2>Données</h2>
        <table>
            <tr><td><strong>Source</strong></td><td>{data_info.get('source', 'N/A')}</td></tr>
            <tr><td><strong>Période</strong></td><td>{data_info.get('start_date', 'N/A')} - {data_info.get('end_date', 'N/A')}</td></tr>
            <tr><td><strong>Actifs</strong></td><td>{data_info.get('n_assets', 'N/A')}</td></tr>
            <tr><td><strong>Observations</strong></td><td>{data_info.get('n_observations', 'N/A')}</td></tr>
        </table>
    </div>
    
    <div class="card">
        <h2>Allocation Optimale</h2>
        <table>
            <thead><tr><th>Actif</th><th>Poids</th></tr></thead>
            <tbody>
    """
    
    if 'weights' in optimization_results:
        for asset, weight in optimization_results['weights'].items():
            html += f"<tr><td>{asset}</td><td>{weight:.2%}</td></tr>"
    
    html += """
            </tbody>
        </table>
    </div>
    
    <div class="card">
        <h2>Analyse du Risque</h2>
        <table>
    """
    
    if 'var_parametric' in risk_results:
        html += f"<tr><td>VaR Paramétrique (95%)</td><td>{risk_results['var_parametric'].get('var_pct', 0):.2%}</td></tr>"
    if 'var_historical' in risk_results:
        html += f"<tr><td>VaR Historique (95%)</td><td>{risk_results['var_historical'].get('var_pct', 0):.2%}</td></tr>"
    if 'cvar' in risk_results:
        html += f"<tr><td>CVaR (Expected Shortfall)</td><td>{risk_results['cvar'].get('cvar_pct', 0):.2%}</td></tr>"
    
    html += """
        </table>
    </div>
    """
    
    # Backtest si disponible
    if backtest_results:
        metrics = backtest_results.get('metrics', {})
        max_dd = metrics.get('max_drawdown', {})
        if isinstance(max_dd, dict):
            max_dd_val = max_dd.get('max_drawdown', 0)
        else:
            max_dd_val = max_dd
        
        html += f"""
    <div class="card">
        <h2>Backtest</h2>
        <div class="metric">
            <div class="metric-value">{backtest_results.get('total_return', 0):.2%}</div>
            <div class="metric-label">Rendement Total</div>
        </div>
        <div class="metric">
            <div class="metric-value">{metrics.get('sharpe_ratio', 0):.3f}</div>
            <div class="metric-label">Sharpe Réalisé</div>
        </div>
        <div class="metric">
            <div class="metric-value">{max_dd_val:.2%}</div>
            <div class="metric-label">Max Drawdown</div>
        </div>
        <div class="metric">
            <div class="metric-value">{backtest_results.get('final_value', 0):,.0f} EUR</div>
            <div class="metric-label">Valeur Finale</div>
        </div>
    </div>
        """
    
    html += f"""
    <div class="footer">
        <p>Rapport généré automatiquement par <strong>PortfoliOptimiz</strong></p>
        <p>{date_str}</p>
    </div>
</body>
</html>
    """
    
    return html


def save_report(
    content: str,
    output_path: str,
    format: str = 'md'
) -> str:
    """
    Sauvegarde le rapport dans un fichier.
    """
    path = Path(output_path)
    
    if format == 'md':
        if not path.suffix:
            path = path.with_suffix('.md')
    elif format == 'txt':
        if not path.suffix:
            path = path.with_suffix('.txt')
    elif format == 'html':
        if not path.suffix:
            path = path.with_suffix('.html')
    
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return str(path)


def export_data_to_csv(
    data: pd.DataFrame,
    output_path: str,
    description: str = ""
) -> str:
    """
    Exporte un DataFrame vers CSV.
    """
    path = Path(output_path)
    if not path.suffix:
        path = path.with_suffix('.csv')
    
    data.to_csv(path)
    return str(path)


def create_report_bundle(
    data_info: Dict,
    statistics: Dict,
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    output_dir: str = ".",
    base_name: str = "rapport_portefeuille"
) -> Dict[str, str]:
    """
    Crée un ensemble complet de rapports dans différents formats.
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    files = {}
    
    # Markdown
    md_content = generate_markdown_report(
        data_info, statistics, optimization_results,
        risk_results, backtest_results
    )
    files['markdown'] = save_report(md_content, str(output_path / f"{base_name}.md"), 'md')
    
    # TXT
    txt_content = generate_txt_report(
        data_info, optimization_results, risk_results, backtest_results
    )
    files['txt'] = save_report(txt_content, str(output_path / f"{base_name}.txt"), 'txt')
    
    # HTML
    html_content = generate_html_report(
        data_info, statistics, optimization_results,
        risk_results, backtest_results
    )
    files['html'] = save_report(html_content, str(output_path / f"{base_name}.html"), 'html')
    
    # PDF (si fpdf2 est disponible)
    try:
        files['pdf'] = generate_pdf_report(
            data_info, statistics, optimization_results,
            risk_results, backtest_results,
            str(output_path / f"{base_name}.pdf")
        )
    except ImportError:
        pass
    
    # CSV des poids
    if 'weights' in optimization_results:
        weights_df = pd.DataFrame({
            'Actif': optimization_results['weights'].index,
            'Poids': optimization_results['weights'].values
        })
        files['weights_csv'] = export_data_to_csv(
            weights_df, str(output_path / "allocation.csv")
        )
    
    return files

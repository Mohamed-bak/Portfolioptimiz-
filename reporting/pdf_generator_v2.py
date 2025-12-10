"""
PortfoliOptimiz - Générateur de rapports PDF amélioré
Versions Complète et Exécutive avec design professionnel
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Optional, List
from pathlib import Path

try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False


def _get_sharpe_evaluation(sharpe: float) -> tuple:
    """Retourne l'évaluation du ratio de Sharpe."""
    if sharpe > 1.5:
        return ("Excellent", "***")
    elif sharpe > 1.0:
        return ("Tres bon", "**")
    elif sharpe > 0.5:
        return ("Bon", "*")
    elif sharpe > 0:
        return ("Modere", "")
    else:
        return ("Insuffisant", "!")


def _generate_interpretations(opt_results: Dict, risk_results: Dict, 
                              backtest_results: Optional[Dict] = None) -> Dict:
    """Génère les interprétations automatiques."""
    interpretations = []
    recommendations = []
    alerts = []
    
    sharpe = opt_results.get('sharpe_ratio', 0)
    eval_text, _ = _get_sharpe_evaluation(sharpe)
    
    if sharpe > 1.0:
        interpretations.append(f"Le ratio de Sharpe de {sharpe:.3f} indique une excellente performance ajustee au risque.")
    elif sharpe > 0.5:
        interpretations.append(f"Le ratio de Sharpe de {sharpe:.3f} est satisfaisant.")
    elif sharpe > 0:
        interpretations.append(f"Le ratio de Sharpe de {sharpe:.3f} est modere.")
        recommendations.append("Envisager une reallocation vers des actifs plus efficients.")
    else:
        alerts.append(f"Ratio de Sharpe negatif ({sharpe:.3f})")
        recommendations.append("Revoir la strategie d'allocation.")
    
    if 'weights' in opt_results:
        weights = opt_results['weights']
        if isinstance(weights, pd.Series):
            max_weight = weights.max()
            max_asset = weights.idxmax()
            if max_weight > 0.5:
                alerts.append(f"Concentration elevee: {max_asset} = {max_weight:.1%}")
                recommendations.append("Diversifier avec des contraintes de poids.")
    
    var_pct = 0
    if 'var_parametric' in risk_results:
        var_pct = risk_results['var_parametric'].get('var_pct', 0)
        if var_pct > 0.04:
            recommendations.append("Considerer des strategies de couverture.")
    
    if backtest_results:
        metrics = backtest_results.get('metrics', {})
        max_dd = metrics.get('max_drawdown', {})
        if isinstance(max_dd, dict):
            max_dd = max_dd.get('max_drawdown', 0)
        if abs(max_dd) > 0.25:
            alerts.append(f"Drawdown important: {max_dd:.1%}")
            recommendations.append("Implementer des stop-loss.")
    
    return {
        'interpretations': interpretations,
        'recommendations': recommendations,
        'alerts': alerts
    }


class PDFReport(FPDF):
    """Classe PDF pour rapports PortfoliOptimiz."""
    
    def __init__(self, version="complete", author_name="BAK Mohamed",
                 author_title="Ingenieur en Finance et Ingenierie Decisionnelle"):
        super().__init__()
        self.version = version
        self.author_name = author_name
        self.author_title = author_title
        self.chapter_num = 0
        self.is_cover = True
        
    def header(self):
        if not self.is_cover and self.page_no() > 1:
            self.set_font('Helvetica', 'I', 9)
            self.set_text_color(100, 100, 100)
            v = "Executif" if self.version == "executive" else "Complet"
            self.cell(0, 10, f'PortfoliOptimiz - Rapport {v}', 0, 0, 'L')
            self.cell(0, 10, f'Page {self.page_no()}', 0, 1, 'R')
            self.set_draw_color(30, 136, 229)
            self.line(10, 18, 200, 18)
            self.ln(5)
    
    def footer(self):
        if not self.is_cover:
            self.set_y(-15)
            self.set_font('Helvetica', 'I', 8)
            self.set_text_color(128, 128, 128)
            self.cell(0, 10, f'2025 - {self.author_name}', 0, 0, 'C')
    
    def cover_page(self, title="Rapport d'Analyse de Portefeuille"):
        self.is_cover = True
        self.add_page()
        
        # Logo FinBAK en haut (si disponible)
        logo_path = Path(__file__).parent.parent / "assets" / "logo.png"
        if logo_path.exists():
            try:
                self.image(str(logo_path), x=80, y=10, w=50)
                self.ln(45)
            except:
                self.ln(10)
        else:
            self.ln(10)
        
        # Fond bleu
        self.set_fill_color(30, 136, 229)
        self.rect(0, 60, 210, 80, 'F')
        
        # Titre
        self.set_y(75)
        self.set_font('Helvetica', 'B', 32)
        self.set_text_color(255, 255, 255)
        self.cell(0, 15, 'PortfoliOptimiz', 0, 1, 'C')
        
        self.set_font('Helvetica', '', 14)
        self.set_text_color(200, 230, 255)
        self.cell(0, 10, 'Gestion Quantitative de Portefeuille', 0, 1, 'C')
        
        self.set_font('Helvetica', '', 11)
        self.set_text_color(200, 230, 255)
        self.cell(0, 8, 'Version 2.0', 0, 1, 'C')
        
        # Version du rapport
        self.set_y(155)
        v = "RAPPORT EXECUTIF" if self.version == "executive" else "RAPPORT COMPLET"
        self.set_font('Helvetica', 'B', 20)
        self.set_text_color(30, 136, 229)
        self.cell(0, 15, v, 0, 1, 'C')
        
        self.set_font('Helvetica', '', 14)
        self.set_text_color(50, 50, 50)
        self.cell(0, 10, title, 0, 1, 'C')
        
        # Auteur
        self.set_y(200)
        self.set_font('Helvetica', 'B', 14)
        self.set_text_color(26, 35, 126)
        self.cell(0, 10, self.author_name, 0, 1, 'C')
        
        self.set_font('Helvetica', 'I', 11)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, self.author_title, 0, 1, 'C')
        
        # Date
        self.ln(5)
        d = datetime.now().strftime("%d/%m/%Y a %H:%M")
        self.set_font('Helvetica', '', 12)
        self.cell(0, 8, f'Date: {d}', 0, 1, 'C')
        
        # Footer avec FinBAK
        self.set_y(270)
        self.set_font('Helvetica', 'I', 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 5, 'FinBAK Applications - Suite d\'applications quantitatives', 0, 1, 'C')
        
        self.is_cover = False
    
    def chapter_title(self, title, num=None):
        if num:
            self.chapter_num = num
        else:
            self.chapter_num += 1
        
        self.set_font('Helvetica', 'B', 14)
        self.set_fill_color(30, 136, 229)
        self.set_text_color(255, 255, 255)
        self.cell(0, 10, f' {self.chapter_num}. {title}', 0, 1, 'L', True)
        self.ln(3)
    
    def section_title(self, title):
        self.set_font('Helvetica', 'B', 12)
        self.set_text_color(21, 101, 192)
        self.cell(0, 8, title, 0, 1, 'L')
        self.ln(2)
    
    def add_text(self, text):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(50, 50, 50)
        self.multi_cell(0, 5, text)
        self.ln(2)
    
    def add_metric_box(self, label, value, eval_text=""):
        self.set_fill_color(243, 249, 255)
        self.set_draw_color(30, 136, 229)
        self.rect(self.get_x(), self.get_y(), 60, 18, 'DF')
        
        self.set_font('Helvetica', '', 8)
        self.set_text_color(100, 100, 100)
        self.cell(60, 6, label, 0, 2, 'C')
        
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(30, 136, 229)
        display = f"{value} {eval_text}" if eval_text else str(value)
        self.cell(60, 10, display, 0, 0, 'C')
        self.ln(15)
    
    def add_table(self, headers, rows, col_widths=None):
        if col_widths is None:
            col_widths = [190 / len(headers)] * len(headers)
        
        # Header
        self.set_font('Helvetica', 'B', 10)
        self.set_fill_color(30, 136, 229)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 8, str(h), 1, 0, 'C', True)
        self.ln()
        
        # Rows
        self.set_font('Helvetica', '', 9)
        self.set_text_color(50, 50, 50)
        for j, row in enumerate(rows):
            if j % 2 == 0:
                self.set_fill_color(245, 249, 255)
            else:
                self.set_fill_color(255, 255, 255)
            for i, cell in enumerate(row):
                self.cell(col_widths[i], 7, str(cell), 1, 0, 'C', True)
            self.ln()
        self.ln(3)
    
    def add_alert_box(self, alerts, title="Alertes"):
        if not alerts:
            return
        self.set_fill_color(255, 243, 224)
        self.set_draw_color(255, 152, 0)
        y = self.get_y()
        h = 8 + len(alerts) * 6
        self.rect(10, y, 190, h, 'DF')
        
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(230, 81, 0)
        self.cell(0, 6, f'  {title}', 0, 1)
        
        self.set_font('Helvetica', '', 9)
        for a in alerts:
            self.cell(0, 5, f'    - {a}', 0, 1)
        self.ln(3)
    
    def add_recommendation_box(self, recs, title="Recommandations"):
        if not recs:
            return
        self.set_fill_color(232, 245, 233)
        self.set_draw_color(76, 175, 80)
        y = self.get_y()
        h = 8 + len(recs) * 6
        self.rect(10, y, 190, h, 'DF')
        
        self.set_font('Helvetica', 'B', 10)
        self.set_text_color(46, 125, 50)
        self.cell(0, 6, f'  {title}', 0, 1)
        
        self.set_font('Helvetica', '', 9)
        for r in recs:
            self.cell(0, 5, f'    - {r}', 0, 1)
        self.ln(3)


def generate_executive_pdf(
    data_info: Dict,
    statistics: Dict,
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    output_path: str = "rapport_executif.pdf",
    author_name: str = "BAK Mohamed",
    author_title: str = "Ingenieur en Finance et Ingenierie Decisionnelle"
) -> str:
    """Génère le PDF version exécutive."""
    
    if not FPDF_AVAILABLE:
        raise ImportError("FPDF non disponible")
    
    interp = _generate_interpretations(optimization_results, risk_results, backtest_results)
    
    pdf = PDFReport("executive", author_name, author_title)
    pdf.set_auto_page_break(auto=True, margin=20)
    
    # Page de garde
    pdf.cover_page("Analyse de Portefeuille")
    
    # Contenu
    pdf.add_page()
    
    # Métriques clés
    pdf.chapter_title("Metriques Cles", 1)
    
    ret = optimization_results.get('expected_return', 0)
    vol = optimization_results.get('volatility', 0)
    sharpe = optimization_results.get('sharpe_ratio', 0)
    eval_text, eval_icon = _get_sharpe_evaluation(sharpe)
    
    headers = ["Metrique", "Valeur", "Evaluation"]
    rows = [
        ["Rendement Espere", f"{ret:.2%}", "-"],
        ["Volatilite", f"{vol:.2%}", "-"],
        ["Ratio de Sharpe", f"{sharpe:.3f}", eval_text]
    ]
    
    if 'var_parametric' in risk_results:
        var_pct = risk_results['var_parametric'].get('var_pct', 0)
        rows.append(["VaR (95%)", f"{var_pct:.2%}", "-"])
    
    if 'cvar' in risk_results:
        cvar_pct = risk_results['cvar'].get('cvar_pct', 0)
        rows.append(["CVaR", f"{cvar_pct:.2%}", "-"])
    
    if backtest_results:
        metrics = backtest_results.get('metrics', {})
        total_ret = metrics.get('total_return', 0)
        rows.append(["Rendement Historique", f"{total_ret:.2%}", "-"])
    
    pdf.add_table(headers, rows, [70, 60, 60])
    
    # Allocation
    pdf.chapter_title("Allocation Optimale", 2)
    
    if 'weights' in optimization_results:
        weights = optimization_results['weights']
        if isinstance(weights, pd.Series):
            headers = ["Actif", "Poids"]
            rows = []
            for asset, w in weights.sort_values(ascending=False).items():
                if w > 0.01:
                    rows.append([asset, f"{w:.1%}"])
            pdf.add_table(headers, rows, [95, 95])
    
    # Alertes et recommandations
    pdf.chapter_title("Alertes et Recommandations", 3)
    pdf.add_alert_box(interp['alerts'][:3])
    pdf.add_recommendation_box(interp['recommendations'][:3])
    
    # Conclusion
    pdf.add_text("Ce rapport executif presente une synthese des resultats. "
                 "Pour une analyse detaillee, consulter le rapport complet.")
    
    # Sauvegarder
    pdf.output(output_path)
    return output_path


def generate_complete_pdf(
    data_info: Dict,
    statistics: Dict,
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    output_path: str = "rapport_complet.pdf",
    author_name: str = "BAK Mohamed",
    author_title: str = "Ingenieur en Finance et Ingenierie Decisionnelle"
) -> str:
    """Génère le PDF version complète."""
    
    if not FPDF_AVAILABLE:
        raise ImportError("FPDF non disponible")
    
    interp = _generate_interpretations(optimization_results, risk_results, backtest_results)
    
    pdf = PDFReport("complete", author_name, author_title)
    pdf.set_auto_page_break(auto=True, margin=20)
    
    # Page de garde
    pdf.cover_page("Analyse de Portefeuille")
    
    # Table des matières
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 16)
    pdf.set_text_color(26, 35, 126)
    pdf.cell(0, 10, 'Table des Matieres', 0, 1, 'C')
    pdf.ln(5)
    
    toc = [
        "1. Resume Executif",
        "2. Donnees et Parametres",
        "3. Statistiques Descriptives",
        "4. Optimisation du Portefeuille",
        "5. Analyse du Risque"
    ]
    if backtest_results:
        toc.extend([
            "6. Backtest et Performance",
            "7. Interpretations et Recommandations",
            "8. Conclusions"
        ])
    else:
        toc.extend([
            "6. Interpretations et Recommandations",
            "7. Conclusions"
        ])
    
    pdf.set_font('Helvetica', '', 11)
    pdf.set_text_color(50, 50, 50)
    for item in toc:
        pdf.cell(0, 7, f'    {item}', 0, 1)
    
    # 1. Résumé exécutif
    pdf.add_page()
    pdf.chapter_title("Resume Executif", 1)
    
    ret = optimization_results.get('expected_return', 0)
    vol = optimization_results.get('volatility', 0)
    sharpe = optimization_results.get('sharpe_ratio', 0)
    eval_text, _ = _get_sharpe_evaluation(sharpe)
    
    pdf.add_text(f"Ce rapport presente l'analyse complete d'un portefeuille optimise "
                 f"selon la theorie moderne du portefeuille de Markowitz.")
    pdf.ln(3)
    
    headers = ["Indicateur", "Valeur", "Evaluation"]
    rows = [
        ["Rendement Espere", f"{ret:.2%}", "-"],
        ["Volatilite", f"{vol:.2%}", "-"],
        ["Ratio de Sharpe", f"{sharpe:.3f}", eval_text]
    ]
    
    if 'var_parametric' in risk_results:
        var_pct = risk_results['var_parametric'].get('var_pct', 0)
        rows.append(["VaR (95%)", f"{var_pct:.2%}", "-"])
    
    pdf.add_table(headers, rows, [70, 60, 60])
    
    # 2. Données
    pdf.chapter_title("Donnees et Parametres", 2)
    
    pdf.section_title("Source des Donnees")
    info_rows = [
        ["Source", data_info.get('source', 'N/A')],
        ["Periode", f"{data_info.get('start_date', 'N/A')} - {data_info.get('end_date', 'N/A')}"],
        ["Observations", str(data_info.get('n_observations', 'N/A'))],
        ["Actifs", str(data_info.get('n_assets', 'N/A'))]
    ]
    pdf.add_table(["Parametre", "Valeur"], info_rows, [95, 95])
    
    # 3. Statistiques
    pdf.chapter_title("Statistiques Descriptives", 3)
    
    if 'r' in statistics:
        pdf.section_title("Rendements Esperes (Annualises)")
        rows = [[asset, f"{r:.2%}"] for asset, r in statistics['r'].items()]
        pdf.add_table(["Actif", "Rendement"], rows, [95, 95])
    
    # 4. Optimisation
    pdf.add_page()
    pdf.chapter_title("Optimisation du Portefeuille", 4)
    
    pdf.section_title("Allocation Optimale")
    if 'weights' in optimization_results:
        weights = optimization_results['weights']
        if isinstance(weights, pd.Series):
            rows = []
            for asset, w in weights.sort_values(ascending=False).items():
                bar = "*" * int(w * 20)
                rows.append([asset, f"{w:.2%}", bar])
            pdf.add_table(["Actif", "Poids", "Visualisation"], rows, [50, 40, 100])
    
    pdf.section_title("Caracteristiques")
    char_rows = [
        ["Rendement Espere", f"{ret:.4%}"],
        ["Volatilite", f"{vol:.4%}"],
        ["Ratio de Sharpe", f"{sharpe:.4f}"]
    ]
    if 'utility' in optimization_results:
        char_rows.append(["Utilite", f"{optimization_results['utility']:.4f}"])
    pdf.add_table(["Metrique", "Valeur"], char_rows, [95, 95])
    
    # 5. Risque
    pdf.chapter_title("Analyse du Risque", 5)
    
    pdf.section_title("Value at Risk")
    var_rows = []
    if 'var_parametric' in risk_results:
        vd = risk_results['var_parametric']
        var_rows.append(["VaR Parametrique", f"{vd.get('var_pct', 0):.4%}"])
    if 'var_historical' in risk_results:
        vd = risk_results['var_historical']
        var_rows.append(["VaR Historique", f"{vd.get('var_pct', 0):.4%}"])
    if 'cvar' in risk_results:
        cd = risk_results['cvar']
        var_rows.append(["CVaR", f"{cd.get('cvar_pct', 0):.4%}"])
    
    if var_rows:
        pdf.add_table(["Mesure", "Valeur"], var_rows, [95, 95])
    
    # 6. Backtest (si disponible)
    chapter = 6
    if backtest_results:
        pdf.add_page()
        pdf.chapter_title("Backtest et Performance", chapter)
        
        metrics = backtest_results.get('metrics', {})
        
        pdf.section_title("Metriques de Performance")
        perf_rows = [
            ["Rendement Total", f"{metrics.get('total_return', 0):.2%}"],
            ["Rendement Annualise", f"{metrics.get('annualized_return', 0):.2%}"],
            ["Volatilite Annualisee", f"{metrics.get('annualized_volatility', 0):.2%}"],
            ["Ratio de Sharpe", f"{metrics.get('sharpe_ratio', 0):.3f}"]
        ]
        pdf.add_table(["Metrique", "Valeur"], perf_rows, [95, 95])
        
        pdf.section_title("Drawdown")
        max_dd = metrics.get('max_drawdown', {})
        if isinstance(max_dd, dict):
            dd_val = max_dd.get('max_drawdown', 0)
        else:
            dd_val = max_dd
        pdf.add_text(f"Maximum Drawdown: {dd_val:.2%}")
        
        chapter = 7
    
    # Interprétations
    pdf.add_page()
    pdf.chapter_title("Interpretations et Recommandations", chapter)
    
    pdf.section_title("Observations")
    for i, obs in enumerate(interp['interpretations'], 1):
        pdf.add_text(f"{i}. {obs}")
    
    pdf.add_alert_box(interp['alerts'])
    pdf.add_recommendation_box(interp['recommendations'])
    
    # Conclusions
    chapter += 1
    pdf.chapter_title("Conclusions", chapter)
    
    if sharpe > 1.0:
        pdf.add_text("Le portefeuille presente un excellent profil rendement/risque.")
    elif sharpe > 0.5:
        pdf.add_text("Le portefeuille offre un profil rendement/risque satisfaisant.")
    else:
        pdf.add_text("Le profil rendement/risque necessite une optimisation.")
    
    pdf.ln(5)
    pdf.add_text("AVERTISSEMENT: Ce rapport est fourni a titre informatif uniquement. "
                 "Il ne constitue pas un conseil en investissement.")
    
    # Sauvegarder
    pdf.output(output_path)
    return output_path


def generate_pdf_report(
    data_info: Dict,
    statistics: Dict,
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    output_path: str = "rapport.pdf",
    version: str = "complete",
    author_name: str = "BAK Mohamed",
    author_title: str = "Ingenieur en Finance et Ingenierie Decisionnelle"
) -> str:
    """
    Génère un rapport PDF.
    
    Parameters
    ----------
    version : str
        "complete" ou "executive"
    """
    if version == "executive":
        return generate_executive_pdf(
            data_info, statistics, optimization_results, risk_results,
            backtest_results, output_path, author_name, author_title
        )
    else:
        return generate_complete_pdf(
            data_info, statistics, optimization_results, risk_results,
            backtest_results, output_path, author_name, author_title
        )

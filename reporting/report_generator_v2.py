"""
PortfoliOptimiz - Module de génération de rapports amélioré
Export en TXT, Markdown et PDF avec versions Complète et Exécutive
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Optional, List
from pathlib import Path


# ═══════════════════════════════════════════════════════════════════════════════
# FONCTIONS UTILITAIRES
# ═══════════════════════════════════════════════════════════════════════════════

def _format_number(value, format_type: str = "percent") -> str:
    """Formate un nombre selon le type spécifié."""
    if value is None:
        return "N/A"
    try:
        if format_type == "percent":
            return f"{float(value):.2%}"
        elif format_type == "decimal":
            return f"{float(value):.4f}"
        elif format_type == "currency":
            return f"€{float(value):,.2f}"
        elif format_type == "integer":
            return f"{int(value):,}"
        else:
            return str(value)
    except:
        return str(value)


def _get_sharpe_evaluation(sharpe: float) -> tuple:
    """Retourne l'évaluation du ratio de Sharpe."""
    if sharpe > 1.5:
        return ("Excellent", "🌟")
    elif sharpe > 1.0:
        return ("Très bon", "✅")
    elif sharpe > 0.5:
        return ("Bon", "👍")
    elif sharpe > 0:
        return ("Modéré", "📊")
    else:
        return ("Insuffisant", "⚠️")


def _get_risk_evaluation(var_pct: float, cvar_pct: float, max_dd: float) -> tuple:
    """Retourne l'évaluation du niveau de risque."""
    risk_score = 0
    
    if var_pct > 0.05:
        risk_score += 2
    elif var_pct > 0.03:
        risk_score += 1
    
    if cvar_pct > 0.07:
        risk_score += 2
    elif cvar_pct > 0.04:
        risk_score += 1
    
    if abs(max_dd) > 0.25:
        risk_score += 2
    elif abs(max_dd) > 0.15:
        risk_score += 1
    
    if risk_score >= 4:
        return ("Élevé", "🔴")
    elif risk_score >= 2:
        return ("Modéré", "🟠")
    else:
        return ("Faible", "🟢")


def _generate_interpretations(opt_results: Dict, risk_results: Dict, 
                              backtest_results: Optional[Dict] = None) -> Dict:
    """Génère les interprétations automatiques basées sur les résultats."""
    interpretations = []
    recommendations = []
    alerts = []
    
    # Analyse du Sharpe
    sharpe = opt_results.get('sharpe_ratio', 0)
    eval_text, eval_icon = _get_sharpe_evaluation(sharpe)
    
    if sharpe > 1.0:
        interpretations.append(f"{eval_icon} Le ratio de Sharpe de {sharpe:.3f} indique une excellente performance ajustée au risque.")
    elif sharpe > 0.5:
        interpretations.append(f"{eval_icon} Le ratio de Sharpe de {sharpe:.3f} est satisfaisant.")
    elif sharpe > 0:
        interpretations.append(f"{eval_icon} Le ratio de Sharpe de {sharpe:.3f} est modéré.")
        recommendations.append("Envisager une réallocation vers des actifs plus efficients.")
    else:
        alerts.append(f"Ratio de Sharpe négatif ({sharpe:.3f}) - le rendement ne compense pas le risque.")
        recommendations.append("Revoir la stratégie d'allocation ou réduire l'exposition.")
    
    # Analyse de la concentration
    if 'weights' in opt_results:
        weights = opt_results['weights']
        if isinstance(weights, pd.Series):
            max_weight = weights.max()
            max_asset = weights.idxmax()
            
            if max_weight > 0.5:
                alerts.append(f"Concentration élevée: {max_asset} représente {max_weight:.1%} du portefeuille.")
                recommendations.append("Diversifier en imposant des contraintes de poids maximum.")
            elif max_weight > 0.3:
                interpretations.append(f"Le portefeuille est modérément concentré sur {max_asset} ({max_weight:.1%}).")
    
    # Analyse du risque
    var_pct = 0
    cvar_pct = 0
    
    if 'var_parametric' in risk_results:
        var_pct = risk_results['var_parametric'].get('var_pct', 0)
    
    if 'cvar' in risk_results:
        cvar_pct = risk_results['cvar'].get('cvar_pct', 0)
    
    if var_pct > 0.04:
        interpretations.append(f"⚠️ VaR élevée ({var_pct:.2%}): risque de perte significatif.")
        recommendations.append("Considérer des stratégies de couverture ou réduire l'exposition.")
    
    if cvar_pct > var_pct * 1.5 and var_pct > 0:
        alerts.append(f"CVaR ({cvar_pct:.2%}) significativement supérieure à la VaR ({var_pct:.2%}).")
        recommendations.append("Risque de pertes extrêmes important - mettre en place des stop-loss.")
    
    # Analyse du backtest
    if backtest_results:
        metrics = backtest_results.get('metrics', {})
        max_dd = metrics.get('max_drawdown', {})
        if isinstance(max_dd, dict):
            max_dd = max_dd.get('max_drawdown', 0)
        
        if abs(max_dd) > 0.25:
            alerts.append(f"Drawdown historique important ({max_dd:.1%}).")
            recommendations.append("Implémenter des règles de gestion du risque (stop-loss, trailing stop).")
        elif abs(max_dd) > 0.15:
            interpretations.append(f"Drawdown modéré ({max_dd:.1%}) - acceptable pour un portefeuille diversifié.")
        
        total_return = metrics.get('total_return', 0)
        if total_return > 0.20:
            interpretations.append(f"✅ Performance historique solide avec un rendement de {total_return:.1%}.")
        elif total_return < 0:
            alerts.append(f"Le backtest montre une perte de {total_return:.1%}.")
            recommendations.append("Réévaluer la stratégie sur une période différente.")
    
    return {
        'interpretations': interpretations,
        'recommendations': recommendations,
        'alerts': alerts
    }


# ═══════════════════════════════════════════════════════════════════════════════
# VERSION EXÉCUTIVE (Résumé)
# ═══════════════════════════════════════════════════════════════════════════════

def generate_executive_report_txt(
    data_info: Dict,
    statistics: Dict,
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    author_name: str = "BAK Mohamed",
    author_title: str = "Ingénieur en Finance et Ingénierie Décisionnelle"
) -> str:
    """Génère la version exécutive (résumé) au format TXT."""
    
    date_str = datetime.now().strftime("%d/%m/%Y à %H:%M")
    interpretations = _generate_interpretations(optimization_results, risk_results, backtest_results)
    
    lines = []
    lines.append("=" * 70)
    lines.append("         RAPPORT EXÉCUTIF - ANALYSE DE PORTEFEUILLE")
    lines.append("                     Version Résumé")
    lines.append("=" * 70)
    lines.append("")
    lines.append(f"  Auteur    : {author_name}")
    lines.append(f"  Titre     : {author_title}")
    lines.append(f"  Date      : {date_str}")
    lines.append("")
    lines.append("=" * 70)
    
    # Section 1: Métriques Clés
    lines.append("")
    lines.append("┌" + "─" * 68 + "┐")
    lines.append("│" + " MÉTRIQUES CLÉS ".center(68) + "│")
    lines.append("└" + "─" * 68 + "┘")
    lines.append("")
    
    ret = optimization_results.get('expected_return', 0)
    vol = optimization_results.get('volatility', 0)
    sharpe = optimization_results.get('sharpe_ratio', 0)
    
    sharpe_eval, sharpe_icon = _get_sharpe_evaluation(sharpe)
    
    lines.append(f"  Rendement Espéré     : {ret:>10.2%}")
    lines.append(f"  Volatilité           : {vol:>10.2%}")
    lines.append(f"  Ratio de Sharpe      : {sharpe:>10.3f}  {sharpe_icon} {sharpe_eval}")
    
    # VaR et CVaR
    if 'var_parametric' in risk_results:
        var_pct = risk_results['var_parametric'].get('var_pct', 0)
        conf = risk_results['var_parametric'].get('confidence', 0.95)
        lines.append(f"  VaR ({conf:.0%})            : {var_pct:>10.2%}")
    
    if 'cvar' in risk_results:
        cvar_pct = risk_results['cvar'].get('cvar_pct', 0)
        lines.append(f"  CVaR (Expected Shortfall): {cvar_pct:>7.2%}")
    
    # Backtest
    if backtest_results:
        metrics = backtest_results.get('metrics', {})
        total_ret = metrics.get('total_return', 0)
        max_dd = metrics.get('max_drawdown', {})
        if isinstance(max_dd, dict):
            max_dd = max_dd.get('max_drawdown', 0)
        
        lines.append("")
        lines.append("  --- Performance Historique ---")
        lines.append(f"  Rendement Total      : {total_ret:>10.2%}")
        lines.append(f"  Drawdown Maximum     : {max_dd:>10.2%}")
    
    # Section 2: Allocation
    lines.append("")
    lines.append("┌" + "─" * 68 + "┐")
    lines.append("│" + " ALLOCATION OPTIMALE ".center(68) + "│")
    lines.append("└" + "─" * 68 + "┘")
    lines.append("")
    
    if 'weights' in optimization_results:
        weights = optimization_results['weights']
        if isinstance(weights, pd.Series):
            weights_sorted = weights.sort_values(ascending=False)
            for asset, weight in weights_sorted.items():
                if weight > 0.01:
                    bar = "█" * int(weight * 30)
                    lines.append(f"  {asset:<10} : {weight:>6.1%}  {bar}")
    
    # Section 3: Alertes et Recommandations
    lines.append("")
    lines.append("┌" + "─" * 68 + "┐")
    lines.append("│" + " ALERTES & RECOMMANDATIONS ".center(68) + "│")
    lines.append("└" + "─" * 68 + "┘")
    lines.append("")
    
    if interpretations['alerts']:
        lines.append("  ⚠️  ALERTES:")
        for alert in interpretations['alerts'][:3]:
            lines.append(f"      • {alert}")
        lines.append("")
    
    if interpretations['recommendations']:
        lines.append("  💡 RECOMMANDATIONS:")
        for rec in interpretations['recommendations'][:3]:
            lines.append(f"      • {rec}")
    
    # Conclusion
    lines.append("")
    lines.append("=" * 70)
    lines.append("")
    lines.append("  Ce rapport exécutif présente une synthèse des résultats.")
    lines.append("  Pour une analyse détaillée, consulter le rapport complet.")
    lines.append("")
    lines.append("─" * 70)
    lines.append(f"  💼 PortfoliOptimiz v1.0 | © 2025 - Développé par {author_name}")
    lines.append("=" * 70)
    
    return "\n".join(lines)


def generate_executive_report_md(
    data_info: Dict,
    statistics: Dict,
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    author_name: str = "BAK Mohamed",
    author_title: str = "Ingénieur en Finance et Ingénierie Décisionnelle"
) -> str:
    """Génère la version exécutive (résumé) au format Markdown."""
    
    date_str = datetime.now().strftime("%d/%m/%Y à %H:%M")
    interpretations = _generate_interpretations(optimization_results, risk_results, backtest_results)
    
    lines = []
    
    # En-tête
    lines.append("# 📊 Rapport Exécutif - Analyse de Portefeuille")
    lines.append("")
    lines.append("> **Version Résumé**")
    lines.append("")
    lines.append(f"**Auteur:** {author_name}  ")
    lines.append(f"**Titre:** {author_title}  ")
    lines.append(f"**Date:** {date_str}")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    # Métriques clés
    lines.append("## 📈 Métriques Clés")
    lines.append("")
    
    ret = optimization_results.get('expected_return', 0)
    vol = optimization_results.get('volatility', 0)
    sharpe = optimization_results.get('sharpe_ratio', 0)
    sharpe_eval, sharpe_icon = _get_sharpe_evaluation(sharpe)
    
    lines.append("| Métrique | Valeur | Évaluation |")
    lines.append("|----------|--------|------------|")
    lines.append(f"| Rendement Espéré | **{ret:.2%}** | - |")
    lines.append(f"| Volatilité | **{vol:.2%}** | - |")
    lines.append(f"| Ratio de Sharpe | **{sharpe:.3f}** | {sharpe_icon} {sharpe_eval} |")
    
    if 'var_parametric' in risk_results:
        var_pct = risk_results['var_parametric'].get('var_pct', 0)
        lines.append(f"| VaR (95%) | **{var_pct:.2%}** | - |")
    
    if 'cvar' in risk_results:
        cvar_pct = risk_results['cvar'].get('cvar_pct', 0)
        lines.append(f"| CVaR | **{cvar_pct:.2%}** | - |")
    
    if backtest_results:
        metrics = backtest_results.get('metrics', {})
        total_ret = metrics.get('total_return', 0)
        max_dd = metrics.get('max_drawdown', {})
        if isinstance(max_dd, dict):
            max_dd = max_dd.get('max_drawdown', 0)
        lines.append(f"| Rendement Historique | **{total_ret:.2%}** | - |")
        lines.append(f"| Max Drawdown | **{max_dd:.2%}** | - |")
    
    lines.append("")
    
    # Allocation
    lines.append("## 📊 Allocation Optimale")
    lines.append("")
    
    if 'weights' in optimization_results:
        weights = optimization_results['weights']
        if isinstance(weights, pd.Series):
            lines.append("| Actif | Poids |")
            lines.append("|-------|-------|")
            weights_sorted = weights.sort_values(ascending=False)
            for asset, weight in weights_sorted.items():
                if weight > 0.01:
                    lines.append(f"| {asset} | **{weight:.1%}** |")
    
    lines.append("")
    
    # Alertes
    if interpretations['alerts']:
        lines.append("## ⚠️ Alertes")
        lines.append("")
        for alert in interpretations['alerts'][:3]:
            lines.append(f"- {alert}")
        lines.append("")
    
    # Recommandations
    if interpretations['recommendations']:
        lines.append("## 💡 Recommandations")
        lines.append("")
        for rec in interpretations['recommendations'][:3]:
            lines.append(f"- {rec}")
        lines.append("")
    
    # Footer
    lines.append("---")
    lines.append("")
    lines.append("*Ce rapport exécutif présente une synthèse des résultats. Pour une analyse détaillée, consulter le rapport complet.*")
    lines.append("")
    lines.append(f"**💼 PortfoliOptimiz v1.0** | © 2025 - Développé par {author_name}")
    
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════════
# VERSION COMPLÈTE (Détaillée)
# ═══════════════════════════════════════════════════════════════════════════════

def generate_complete_report_txt(
    data_info: Dict,
    statistics: Dict,
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    author_name: str = "BAK Mohamed",
    author_title: str = "Ingénieur en Finance et Ingénierie Décisionnelle"
) -> str:
    """Génère la version complète (détaillée) au format TXT."""
    
    date_str = datetime.now().strftime("%d/%m/%Y à %H:%M")
    interpretations = _generate_interpretations(optimization_results, risk_results, backtest_results)
    
    lines = []
    
    # En-tête
    lines.append("=" * 80)
    lines.append("")
    lines.append("              RAPPORT COMPLET D'ANALYSE DE PORTEFEUILLE")
    lines.append("                         Version Détaillée")
    lines.append("")
    lines.append("=" * 80)
    lines.append("")
    lines.append(f"  Auteur       : {author_name}")
    lines.append(f"  Titre        : {author_title}")
    lines.append(f"  Date         : {date_str}")
    lines.append(f"  Application  : PortfoliOptimiz v1.0")
    lines.append("")
    lines.append("=" * 80)
    lines.append("")
    
    # Table des matières
    lines.append("  TABLE DES MATIÈRES")
    lines.append("  " + "─" * 40)
    lines.append("  1. Résumé Exécutif")
    lines.append("  2. Données et Paramètres")
    lines.append("  3. Statistiques Descriptives")
    lines.append("  4. Optimisation du Portefeuille")
    lines.append("  5. Analyse du Risque")
    if backtest_results:
        lines.append("  6. Backtest et Performance Historique")
        lines.append("  7. Interprétations et Recommandations")
        lines.append("  8. Conclusions")
    else:
        lines.append("  6. Interprétations et Recommandations")
        lines.append("  7. Conclusions")
    lines.append("")
    lines.append("=" * 80)
    
    # Chapitre 1: Résumé Exécutif
    lines.append("")
    lines.append("┏" + "━" * 78 + "┓")
    lines.append("┃" + " 1. RÉSUMÉ EXÉCUTIF ".center(78) + "┃")
    lines.append("┗" + "━" * 78 + "┛")
    lines.append("")
    
    ret = optimization_results.get('expected_return', 0)
    vol = optimization_results.get('volatility', 0)
    sharpe = optimization_results.get('sharpe_ratio', 0)
    sharpe_eval, sharpe_icon = _get_sharpe_evaluation(sharpe)
    
    lines.append("  Ce rapport présente l'analyse complète d'un portefeuille optimisé selon")
    lines.append("  la théorie moderne du portefeuille de Markowitz.")
    lines.append("")
    lines.append("  ┌─────────────────────────────────────────────────────────────────────┐")
    lines.append("  │                      INDICATEURS PRINCIPAUX                         │")
    lines.append("  ├─────────────────────────────────────────────────────────────────────┤")
    lines.append(f"  │  Rendement Espéré     :  {ret:>8.2%}                                   │")
    lines.append(f"  │  Volatilité           :  {vol:>8.2%}                                   │")
    lines.append(f"  │  Ratio de Sharpe      :  {sharpe:>8.3f}   {sharpe_icon} {sharpe_eval:<15}           │")
    
    if 'var_parametric' in risk_results:
        var_pct = risk_results['var_parametric'].get('var_pct', 0)
        lines.append(f"  │  VaR (95%)            :  {var_pct:>8.2%}                                   │")
    
    if 'cvar' in risk_results:
        cvar_pct = risk_results['cvar'].get('cvar_pct', 0)
        lines.append(f"  │  CVaR (ES)            :  {cvar_pct:>8.2%}                                   │")
    
    lines.append("  └─────────────────────────────────────────────────────────────────────┘")
    lines.append("")
    
    # Chapitre 2: Données et Paramètres
    lines.append("")
    lines.append("┏" + "━" * 78 + "┓")
    lines.append("┃" + " 2. DONNÉES ET PARAMÈTRES ".center(78) + "┃")
    lines.append("┗" + "━" * 78 + "┛")
    lines.append("")
    
    lines.append("  2.1 Source des Données")
    lines.append("  " + "─" * 30)
    lines.append(f"      Source       : {data_info.get('source', 'N/A')}")
    lines.append(f"      Période      : {data_info.get('start_date', 'N/A')} - {data_info.get('end_date', 'N/A')}")
    lines.append(f"      Observations : {data_info.get('n_observations', 'N/A')}")
    lines.append(f"      Actifs       : {data_info.get('n_assets', 'N/A')}")
    lines.append("")
    
    lines.append("  2.2 Liste des Actifs")
    lines.append("  " + "─" * 30)
    if 'assets' in data_info:
        for i, asset in enumerate(data_info['assets'], 1):
            lines.append(f"      {i}. {asset}")
    lines.append("")
    
    # Chapitre 3: Statistiques Descriptives
    lines.append("")
    lines.append("┏" + "━" * 78 + "┓")
    lines.append("┃" + " 3. STATISTIQUES DESCRIPTIVES ".center(78) + "┃")
    lines.append("┗" + "━" * 78 + "┛")
    lines.append("")
    
    lines.append("  3.1 Rendements Espérés (Annualisés)")
    lines.append("  " + "─" * 40)
    
    if 'r' in statistics:
        lines.append("      " + "─" * 35)
        lines.append(f"      {'Actif':<15} {'Rendement':>15}")
        lines.append("      " + "─" * 35)
        for asset, ret_val in statistics['r'].items():
            lines.append(f"      {asset:<15} {ret_val:>14.2%}")
        lines.append("      " + "─" * 35)
    lines.append("")
    
    lines.append("  3.2 Volatilités (Annualisées)")
    lines.append("  " + "─" * 40)
    
    if 'sigma' in statistics:
        cov = statistics['sigma']
        if isinstance(cov, pd.DataFrame):
            lines.append("      " + "─" * 35)
            lines.append(f"      {'Actif':<15} {'Volatilité':>15}")
            lines.append("      " + "─" * 35)
            for asset in cov.index:
                vol_asset = np.sqrt(cov.loc[asset, asset])
                lines.append(f"      {asset:<15} {vol_asset:>14.2%}")
            lines.append("      " + "─" * 35)
    lines.append("")
    
    # Chapitre 4: Optimisation
    lines.append("")
    lines.append("┏" + "━" * 78 + "┓")
    lines.append("┃" + " 4. OPTIMISATION DU PORTEFEUILLE ".center(78) + "┃")
    lines.append("┗" + "━" * 78 + "┛")
    lines.append("")
    
    lines.append("  4.1 Stratégie d'Optimisation")
    lines.append("  " + "─" * 40)
    lines.append(f"      Méthode : {optimization_results.get('strategy', 'Markowitz Mean-Variance')}")
    lines.append("")
    
    lines.append("  4.2 Allocation Optimale")
    lines.append("  " + "─" * 40)
    
    if 'weights' in optimization_results:
        weights = optimization_results['weights']
        if isinstance(weights, pd.Series):
            lines.append("      " + "─" * 50)
            lines.append(f"      {'Actif':<12} {'Poids':>10} {'Visualisation':<25}")
            lines.append("      " + "─" * 50)
            weights_sorted = weights.sort_values(ascending=False)
            for asset, weight in weights_sorted.items():
                bar = "█" * int(weight * 25) if weight > 0 else ""
                lines.append(f"      {asset:<12} {weight:>9.2%}  {bar}")
            lines.append("      " + "─" * 50)
            lines.append(f"      {'TOTAL':<12} {weights.sum():>9.2%}")
    lines.append("")
    
    lines.append("  4.3 Caractéristiques du Portefeuille Optimal")
    lines.append("  " + "─" * 40)
    lines.append(f"      Rendement Espéré  : {optimization_results.get('expected_return', 0):.4%}")
    lines.append(f"      Volatilité        : {optimization_results.get('volatility', 0):.4%}")
    lines.append(f"      Ratio de Sharpe   : {optimization_results.get('sharpe_ratio', 0):.4f}")
    if 'utility' in optimization_results:
        lines.append(f"      Utilité           : {optimization_results.get('utility', 0):.4f}")
    lines.append("")
    
    # Chapitre 5: Analyse du Risque
    lines.append("")
    lines.append("┏" + "━" * 78 + "┓")
    lines.append("┃" + " 5. ANALYSE DU RISQUE ".center(78) + "┃")
    lines.append("┗" + "━" * 78 + "┛")
    lines.append("")
    
    lines.append("  5.1 Value at Risk (VaR)")
    lines.append("  " + "─" * 40)
    
    if 'var_parametric' in risk_results:
        var_data = risk_results['var_parametric']
        lines.append("      VaR Paramétrique (Gaussienne)")
        lines.append(f"        • Niveau de confiance : {var_data.get('confidence', 0.95):.0%}")
        lines.append(f"        • Horizon            : {var_data.get('horizon', 1)} jour(s)")
        lines.append(f"        • VaR (%)            : {var_data.get('var_pct', 0):.4%}")
        lines.append(f"        • VaR (€)            : {var_data.get('var_amount', 0):,.2f}")
        lines.append("")
    
    if 'var_historical' in risk_results:
        var_data = risk_results['var_historical']
        lines.append("      VaR Historique")
        lines.append(f"        • VaR (%)            : {var_data.get('var_pct', 0):.4%}")
        lines.append(f"        • VaR (€)            : {var_data.get('var_amount', 0):,.2f}")
        lines.append("")
    
    lines.append("  5.2 Conditional VaR (CVaR / Expected Shortfall)")
    lines.append("  " + "─" * 40)
    
    if 'cvar' in risk_results:
        cvar_data = risk_results['cvar']
        lines.append(f"      • CVaR (%)  : {cvar_data.get('cvar_pct', 0):.4%}")
        lines.append(f"      • CVaR (€)  : {cvar_data.get('cvar_amount', 0):,.2f}")
        lines.append("")
        lines.append("      La CVaR représente la perte moyenne attendue au-delà de la VaR.")
    lines.append("")
    
    lines.append("  5.3 Contributions au Risque")
    lines.append("  " + "─" * 40)
    
    if 'risk_contributions' in risk_results:
        contrib = risk_results['risk_contributions']
        if 'relative_contribution' in contrib:
            rel_contrib = contrib['relative_contribution']
            lines.append("      " + "─" * 45)
            lines.append(f"      {'Actif':<12} {'Contribution':>15} {'Marginal':>12}")
            lines.append("      " + "─" * 45)
            for asset in rel_contrib.index:
                rc = rel_contrib[asset]
                mc = contrib.get('marginal_contribution', {}).get(asset, 0) if isinstance(contrib.get('marginal_contribution'), dict) else 0
                lines.append(f"      {asset:<12} {rc:>14.2%} {mc:>11.4f}")
            lines.append("      " + "─" * 45)
    lines.append("")
    
    # Chapitre 6: Backtest (si disponible)
    chapter_num = 6
    if backtest_results:
        lines.append("")
        lines.append("┏" + "━" * 78 + "┓")
        lines.append("┃" + " 6. BACKTEST ET PERFORMANCE HISTORIQUE ".center(78) + "┃")
        lines.append("┗" + "━" * 78 + "┛")
        lines.append("")
        
        metrics = backtest_results.get('metrics', {})
        
        lines.append("  6.1 Métriques de Performance")
        lines.append("  " + "─" * 40)
        
        lines.append("      ┌─────────────────────────────────────────────────┐")
        lines.append("      │              PERFORMANCE HISTORIQUE             │")
        lines.append("      ├─────────────────────────────────────────────────┤")
        
        total_ret = metrics.get('total_return', 0)
        ann_ret = metrics.get('annualized_return', 0)
        ann_vol = metrics.get('annualized_volatility', 0)
        sharpe_bt = metrics.get('sharpe_ratio', 0)
        
        lines.append(f"      │  Rendement Total      :  {total_ret:>10.2%}            │")
        lines.append(f"      │  Rendement Annualisé  :  {ann_ret:>10.2%}            │")
        lines.append(f"      │  Volatilité Annualisée:  {ann_vol:>10.2%}            │")
        lines.append(f"      │  Ratio de Sharpe      :  {sharpe_bt:>10.3f}            │")
        lines.append("      └─────────────────────────────────────────────────┘")
        lines.append("")
        
        lines.append("  6.2 Analyse des Drawdowns")
        lines.append("  " + "─" * 40)
        
        max_dd = metrics.get('max_drawdown', {})
        if isinstance(max_dd, dict):
            lines.append(f"      Maximum Drawdown  : {max_dd.get('max_drawdown', 0):.2%}")
            if 'start_date' in max_dd:
                lines.append(f"      Début             : {max_dd.get('start_date', 'N/A')}")
            if 'end_date' in max_dd:
                lines.append(f"      Fin               : {max_dd.get('end_date', 'N/A')}")
            if 'duration_days' in max_dd:
                lines.append(f"      Durée             : {max_dd.get('duration_days', 0)} jours")
        else:
            lines.append(f"      Maximum Drawdown  : {max_dd:.2%}")
        lines.append("")
        
        lines.append("  6.3 Statistiques de Trading")
        lines.append("  " + "─" * 40)
        
        best_day = metrics.get('best_day', 0)
        worst_day = metrics.get('worst_day', 0)
        win_rate = metrics.get('win_rate', 0)
        
        lines.append(f"      Meilleur jour     : {best_day:>+8.2%}")
        lines.append(f"      Pire jour         : {worst_day:>+8.2%}")
        lines.append(f"      Taux de réussite  : {win_rate:>8.1%}")
        lines.append("")
        
        chapter_num = 7
    
    # Chapitre: Interprétations
    lines.append("")
    lines.append("┏" + "━" * 78 + "┓")
    lines.append("┃" + f" {chapter_num}. INTERPRÉTATIONS ET RECOMMANDATIONS ".center(78) + "┃")
    lines.append("┗" + "━" * 78 + "┛")
    lines.append("")
    
    lines.append(f"  {chapter_num}.1 Observations Clés")
    lines.append("  " + "─" * 40)
    
    for i, interp in enumerate(interpretations['interpretations'], 1):
        lines.append(f"      {i}. {interp}")
    lines.append("")
    
    if interpretations['alerts']:
        lines.append(f"  {chapter_num}.2 Alertes")
        lines.append("  " + "─" * 40)
        for alert in interpretations['alerts']:
            lines.append(f"      ⚠️  {alert}")
        lines.append("")
    
    lines.append(f"  {chapter_num}.3 Recommandations")
    lines.append("  " + "─" * 40)
    
    for i, rec in enumerate(interpretations['recommendations'], 1):
        lines.append(f"      {i}. {rec}")
    lines.append("")
    
    # Chapitre: Conclusions
    chapter_num += 1
    lines.append("")
    lines.append("┏" + "━" * 78 + "┓")
    lines.append("┃" + f" {chapter_num}. CONCLUSIONS ".center(78) + "┃")
    lines.append("┗" + "━" * 78 + "┛")
    lines.append("")
    
    lines.append("  L'analyse quantitative de ce portefeuille permet de conclure que:")
    lines.append("")
    
    # Conclusion dynamique basée sur les résultats
    sharpe = optimization_results.get('sharpe_ratio', 0)
    if sharpe > 1.0:
        lines.append("  ✅ Le portefeuille présente un excellent profil rendement/risque.")
    elif sharpe > 0.5:
        lines.append("  👍 Le portefeuille offre un profil rendement/risque satisfaisant.")
    else:
        lines.append("  ⚠️  Le profil rendement/risque nécessite une optimisation.")
    
    if interpretations['alerts']:
        lines.append("")
        lines.append(f"  ⚠️  {len(interpretations['alerts'])} point(s) d'attention identifié(s).")
    
    lines.append("")
    lines.append("  Pour toute question ou analyse complémentaire, veuillez contacter")
    lines.append(f"  l'auteur: {author_name}.")
    lines.append("")
    
    # Footer
    lines.append("=" * 80)
    lines.append("")
    lines.append("                         --- FIN DU RAPPORT ---")
    lines.append("")
    lines.append(f"  💼 PortfoliOptimiz v1.0 | © 2025 - Développé par {author_name}")
    lines.append("")
    lines.append("  AVERTISSEMENT: Ce rapport est fourni à titre informatif uniquement.")
    lines.append("  Il ne constitue pas un conseil en investissement.")
    lines.append("")
    lines.append("=" * 80)
    
    return "\n".join(lines)


def generate_complete_report_md(
    data_info: Dict,
    statistics: Dict,
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    author_name: str = "BAK Mohamed",
    author_title: str = "Ingénieur en Finance et Ingénierie Décisionnelle"
) -> str:
    """Génère la version complète (détaillée) au format Markdown."""
    
    date_str = datetime.now().strftime("%d/%m/%Y à %H:%M")
    interpretations = _generate_interpretations(optimization_results, risk_results, backtest_results)
    
    lines = []
    
    # En-tête
    lines.append("# 📊 Rapport Complet d'Analyse de Portefeuille")
    lines.append("")
    lines.append("> **Version Détaillée**")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"**Auteur:** {author_name}  ")
    lines.append(f"**Titre:** {author_title}  ")
    lines.append(f"**Date:** {date_str}  ")
    lines.append("**Application:** PortfoliOptimiz v1.0")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    # Table des matières
    lines.append("## 📋 Table des Matières")
    lines.append("")
    lines.append("1. [Résumé Exécutif](#1-résumé-exécutif)")
    lines.append("2. [Données et Paramètres](#2-données-et-paramètres)")
    lines.append("3. [Statistiques Descriptives](#3-statistiques-descriptives)")
    lines.append("4. [Optimisation du Portefeuille](#4-optimisation-du-portefeuille)")
    lines.append("5. [Analyse du Risque](#5-analyse-du-risque)")
    if backtest_results:
        lines.append("6. [Backtest et Performance](#6-backtest-et-performance-historique)")
        lines.append("7. [Interprétations et Recommandations](#7-interprétations-et-recommandations)")
        lines.append("8. [Conclusions](#8-conclusions)")
    else:
        lines.append("6. [Interprétations et Recommandations](#6-interprétations-et-recommandations)")
        lines.append("7. [Conclusions](#7-conclusions)")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    # 1. Résumé Exécutif
    lines.append("## 1. Résumé Exécutif")
    lines.append("")
    
    ret = optimization_results.get('expected_return', 0)
    vol = optimization_results.get('volatility', 0)
    sharpe = optimization_results.get('sharpe_ratio', 0)
    sharpe_eval, sharpe_icon = _get_sharpe_evaluation(sharpe)
    
    lines.append("### 📈 Indicateurs Principaux")
    lines.append("")
    lines.append("| Métrique | Valeur | Évaluation |")
    lines.append("|----------|--------|------------|")
    lines.append(f"| Rendement Espéré | **{ret:.2%}** | - |")
    lines.append(f"| Volatilité | **{vol:.2%}** | - |")
    lines.append(f"| Ratio de Sharpe | **{sharpe:.3f}** | {sharpe_icon} {sharpe_eval} |")
    
    if 'var_parametric' in risk_results:
        var_pct = risk_results['var_parametric'].get('var_pct', 0)
        lines.append(f"| VaR (95%) | **{var_pct:.2%}** | - |")
    
    if 'cvar' in risk_results:
        cvar_pct = risk_results['cvar'].get('cvar_pct', 0)
        lines.append(f"| CVaR | **{cvar_pct:.2%}** | - |")
    
    lines.append("")
    
    # 2. Données et Paramètres
    lines.append("---")
    lines.append("")
    lines.append("## 2. Données et Paramètres")
    lines.append("")
    lines.append("### 2.1 Source des Données")
    lines.append("")
    lines.append(f"- **Source:** {data_info.get('source', 'N/A')}")
    lines.append(f"- **Période:** {data_info.get('start_date', 'N/A')} - {data_info.get('end_date', 'N/A')}")
    lines.append(f"- **Observations:** {data_info.get('n_observations', 'N/A')}")
    lines.append(f"- **Nombre d'actifs:** {data_info.get('n_assets', 'N/A')}")
    lines.append("")
    
    if 'assets' in data_info:
        lines.append("### 2.2 Liste des Actifs")
        lines.append("")
        for i, asset in enumerate(data_info['assets'], 1):
            lines.append(f"{i}. {asset}")
        lines.append("")
    
    # 3. Statistiques Descriptives
    lines.append("---")
    lines.append("")
    lines.append("## 3. Statistiques Descriptives")
    lines.append("")
    
    if 'r' in statistics:
        lines.append("### 3.1 Rendements Espérés (Annualisés)")
        lines.append("")
        lines.append("| Actif | Rendement |")
        lines.append("|-------|-----------|")
        for asset, ret_val in statistics['r'].items():
            lines.append(f"| {asset} | {ret_val:.2%} |")
        lines.append("")
    
    if 'sigma' in statistics:
        cov = statistics['sigma']
        if isinstance(cov, pd.DataFrame):
            lines.append("### 3.2 Volatilités (Annualisées)")
            lines.append("")
            lines.append("| Actif | Volatilité |")
            lines.append("|-------|------------|")
            for asset in cov.index:
                vol_asset = np.sqrt(cov.loc[asset, asset])
                lines.append(f"| {asset} | {vol_asset:.2%} |")
            lines.append("")
    
    # 4. Optimisation
    lines.append("---")
    lines.append("")
    lines.append("## 4. Optimisation du Portefeuille")
    lines.append("")
    
    lines.append(f"**Stratégie:** {optimization_results.get('strategy', 'Markowitz Mean-Variance')}")
    lines.append("")
    
    if 'weights' in optimization_results:
        lines.append("### 4.1 Allocation Optimale")
        lines.append("")
        lines.append("| Actif | Poids | Visualisation |")
        lines.append("|-------|-------|---------------|")
        weights = optimization_results['weights']
        if isinstance(weights, pd.Series):
            weights_sorted = weights.sort_values(ascending=False)
            for asset, weight in weights_sorted.items():
                bar = "█" * int(weight * 20) if weight > 0 else ""
                lines.append(f"| {asset} | {weight:.2%} | {bar} |")
        lines.append("")
    
    lines.append("### 4.2 Caractéristiques du Portefeuille")
    lines.append("")
    lines.append(f"- **Rendement Espéré:** {optimization_results.get('expected_return', 0):.4%}")
    lines.append(f"- **Volatilité:** {optimization_results.get('volatility', 0):.4%}")
    lines.append(f"- **Ratio de Sharpe:** {optimization_results.get('sharpe_ratio', 0):.4f}")
    if 'utility' in optimization_results:
        lines.append(f"- **Utilité:** {optimization_results.get('utility', 0):.4f}")
    lines.append("")
    
    # 5. Analyse du Risque
    lines.append("---")
    lines.append("")
    lines.append("## 5. Analyse du Risque")
    lines.append("")
    
    lines.append("### 5.1 Value at Risk (VaR)")
    lines.append("")
    
    if 'var_parametric' in risk_results:
        var_data = risk_results['var_parametric']
        lines.append("**VaR Paramétrique (Gaussienne)**")
        lines.append("")
        lines.append(f"- Niveau de confiance: {var_data.get('confidence', 0.95):.0%}")
        lines.append(f"- Horizon: {var_data.get('horizon', 1)} jour(s)")
        lines.append(f"- VaR (%): **{var_data.get('var_pct', 0):.4%}**")
        lines.append(f"- VaR (€): **{var_data.get('var_amount', 0):,.2f}**")
        lines.append("")
    
    if 'var_historical' in risk_results:
        var_data = risk_results['var_historical']
        lines.append("**VaR Historique**")
        lines.append("")
        lines.append(f"- VaR (%): **{var_data.get('var_pct', 0):.4%}**")
        lines.append(f"- VaR (€): **{var_data.get('var_amount', 0):,.2f}**")
        lines.append("")
    
    lines.append("### 5.2 CVaR (Expected Shortfall)")
    lines.append("")
    
    if 'cvar' in risk_results:
        cvar_data = risk_results['cvar']
        lines.append(f"- CVaR (%): **{cvar_data.get('cvar_pct', 0):.4%}**")
        lines.append(f"- CVaR (€): **{cvar_data.get('cvar_amount', 0):,.2f}**")
        lines.append("")
        lines.append("> La CVaR représente la perte moyenne attendue au-delà de la VaR.")
    lines.append("")
    
    lines.append("### 5.3 Contributions au Risque")
    lines.append("")
    
    if 'risk_contributions' in risk_results:
        contrib = risk_results['risk_contributions']
        if 'relative_contribution' in contrib:
            rel_contrib = contrib['relative_contribution']
            lines.append("| Actif | Contribution Relative |")
            lines.append("|-------|----------------------|")
            for asset in rel_contrib.index:
                lines.append(f"| {asset} | {rel_contrib[asset]:.2%} |")
    lines.append("")
    
    # 6. Backtest (si disponible)
    chapter_num = 6
    if backtest_results:
        lines.append("---")
        lines.append("")
        lines.append("## 6. Backtest et Performance Historique")
        lines.append("")
        
        metrics = backtest_results.get('metrics', {})
        
        lines.append("### 6.1 Métriques de Performance")
        lines.append("")
        lines.append("| Métrique | Valeur |")
        lines.append("|----------|--------|")
        lines.append(f"| Rendement Total | **{metrics.get('total_return', 0):.2%}** |")
        lines.append(f"| Rendement Annualisé | **{metrics.get('annualized_return', 0):.2%}** |")
        lines.append(f"| Volatilité Annualisée | **{metrics.get('annualized_volatility', 0):.2%}** |")
        lines.append(f"| Ratio de Sharpe | **{metrics.get('sharpe_ratio', 0):.3f}** |")
        lines.append("")
        
        lines.append("### 6.2 Analyse des Drawdowns")
        lines.append("")
        
        max_dd = metrics.get('max_drawdown', {})
        if isinstance(max_dd, dict):
            lines.append(f"- **Maximum Drawdown:** {max_dd.get('max_drawdown', 0):.2%}")
            if 'duration_days' in max_dd:
                lines.append(f"- **Durée:** {max_dd.get('duration_days', 0)} jours")
        else:
            lines.append(f"- **Maximum Drawdown:** {max_dd:.2%}")
        lines.append("")
        
        lines.append("### 6.3 Statistiques de Trading")
        lines.append("")
        lines.append(f"- Meilleur jour: **{metrics.get('best_day', 0):+.2%}**")
        lines.append(f"- Pire jour: **{metrics.get('worst_day', 0):+.2%}**")
        lines.append(f"- Taux de réussite: **{metrics.get('win_rate', 0):.1%}**")
        lines.append("")
        
        chapter_num = 7
    
    # Interprétations
    lines.append("---")
    lines.append("")
    lines.append(f"## {chapter_num}. Interprétations et Recommandations")
    lines.append("")
    
    lines.append(f"### {chapter_num}.1 Observations Clés")
    lines.append("")
    for interp in interpretations['interpretations']:
        lines.append(f"- {interp}")
    lines.append("")
    
    if interpretations['alerts']:
        lines.append(f"### {chapter_num}.2 ⚠️ Alertes")
        lines.append("")
        for alert in interpretations['alerts']:
            lines.append(f"- ⚠️ {alert}")
        lines.append("")
    
    lines.append(f"### {chapter_num}.3 💡 Recommandations")
    lines.append("")
    for i, rec in enumerate(interpretations['recommendations'], 1):
        lines.append(f"{i}. {rec}")
    lines.append("")
    
    # Conclusions
    chapter_num += 1
    lines.append("---")
    lines.append("")
    lines.append(f"## {chapter_num}. Conclusions")
    lines.append("")
    
    sharpe = optimization_results.get('sharpe_ratio', 0)
    if sharpe > 1.0:
        lines.append("✅ **Le portefeuille présente un excellent profil rendement/risque.**")
    elif sharpe > 0.5:
        lines.append("👍 **Le portefeuille offre un profil rendement/risque satisfaisant.**")
    else:
        lines.append("⚠️ **Le profil rendement/risque nécessite une optimisation.**")
    
    if interpretations['alerts']:
        lines.append("")
        lines.append(f"⚠️ {len(interpretations['alerts'])} point(s) d'attention ont été identifiés et méritent une attention particulière.")
    
    lines.append("")
    lines.append(f"Pour toute question ou analyse complémentaire, veuillez contacter l'auteur: **{author_name}**.")
    lines.append("")
    
    # Footer
    lines.append("---")
    lines.append("")
    lines.append("**--- FIN DU RAPPORT ---**")
    lines.append("")
    lines.append(f"💼 **PortfoliOptimiz v1.0** | © 2025 - Développé par {author_name}")
    lines.append("")
    lines.append("*AVERTISSEMENT: Ce rapport est fourni à titre informatif uniquement. Il ne constitue pas un conseil en investissement.*")
    
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════════
# FONCTIONS D'EXPORT PRINCIPALES
# ═══════════════════════════════════════════════════════════════════════════════

def generate_report(
    data_info: Dict,
    statistics: Dict,
    optimization_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    version: str = "complete",
    format: str = "md",
    author_name: str = "BAK Mohamed",
    author_title: str = "Ingénieur en Finance et Ingénierie Décisionnelle"
) -> str:
    """
    Génère un rapport dans le format et la version spécifiés.
    
    Parameters
    ----------
    version : str
        "complete" pour version détaillée, "executive" pour résumé
    format : str
        "txt" ou "md"
    """
    if version == "executive":
        if format == "txt":
            return generate_executive_report_txt(
                data_info, statistics, optimization_results, risk_results,
                backtest_results, author_name, author_title
            )
        else:
            return generate_executive_report_md(
                data_info, statistics, optimization_results, risk_results,
                backtest_results, author_name, author_title
            )
    else:
        if format == "txt":
            return generate_complete_report_txt(
                data_info, statistics, optimization_results, risk_results,
                backtest_results, author_name, author_title
            )
        else:
            return generate_complete_report_md(
                data_info, statistics, optimization_results, risk_results,
                backtest_results, author_name, author_title
            )

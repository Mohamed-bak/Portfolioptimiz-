"""
PortfoliOptimiz - Module d'interprétation et recommandations
Génération automatique d'analyses et conseils
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional


def interpret_normality_test(jb_results: pd.DataFrame) -> Dict[str, List[str]]:
    """
    Interprète les résultats du test de Jarque-Bera.
    
    Parameters
    ----------
    jb_results : pd.DataFrame
        Résultats du test JB avec colonnes p-value, Skewness, Kurtosis
    
    Returns
    -------
    dict
        Messages d'interprétation et recommandations
    """
    interpretations = []
    recommendations = []
    alerts = []
    
    normal_count = (jb_results['p-value'] >= 0.05).sum()
    total = len(jb_results)
    
    if normal_count == total:
        interpretations.append(
            "✅ Tous les actifs présentent une distribution compatible avec la normalité."
        )
        recommendations.append(
            "La VaR paramétrique et le ratio de Sharpe standard sont pertinents."
        )
    elif normal_count == 0:
        interpretations.append(
            "⚠️ Aucun actif ne suit une distribution normale."
        )
        recommendations.append(
            "Privilégier la VaR historique ou Monte Carlo pour l'analyse du risque."
        )
        alerts.append("Non-normalité généralisée détectée")
    else:
        interpretations.append(
            f"📊 {normal_count}/{total} actifs suivent une distribution normale."
        )
    
    # Analyse de l'asymétrie
    high_skew = jb_results[abs(jb_results['Skewness']) > 1]
    if len(high_skew) > 0:
        assets = ', '.join(high_skew['Actif'].tolist())
        interpretations.append(
            f"📉 Asymétrie significative détectée pour: {assets}"
        )
        
        neg_skew = high_skew[high_skew['Skewness'] < -1]
        if len(neg_skew) > 0:
            recommendations.append(
                "Skewness négatif: risque de pertes extrêmes plus fréquentes que prévu."
            )
    
    # Analyse du kurtosis
    high_kurt = jb_results[jb_results['Kurtosis'] > 3]
    if len(high_kurt) > 0:
        assets = ', '.join(high_kurt['Actif'].tolist())
        interpretations.append(
            f"📈 Queues épaisses (leptokurtique) détectées pour: {assets}"
        )
        recommendations.append(
            "Kurtosis élevé: utiliser la CVaR pour capturer le risque de queue."
        )
        alerts.append("Risque de queues épaisses")
    
    return {
        'interpretations': interpretations,
        'recommendations': recommendations,
        'alerts': alerts,
        'normal_ratio': normal_count / total
    }


def interpret_portfolio_optimization(
    portfolio: Dict,
    phi: Optional[float] = None,
    rf: float = 0.0
) -> Dict[str, List[str]]:
    """
    Interprète les résultats d'optimisation de portefeuille.
    
    Parameters
    ----------
    portfolio : dict
        Résultat de l'optimisation avec weights, expected_return, volatility
    phi : float, optional
        Coefficient d'aversion au risque
    rf : float
        Taux sans risque
    
    Returns
    -------
    dict
        Messages d'interprétation
    """
    interpretations = []
    recommendations = []
    alerts = []
    
    weights = portfolio['weights']
    exp_return = portfolio.get('expected_return', 0)
    volatility = portfolio.get('volatility', 0)
    sharpe = portfolio.get('sharpe_ratio', (exp_return - rf) / volatility if volatility > 0 else 0)
    
    # Analyse de la concentration
    max_weight = weights.max()
    max_asset = weights.idxmax()
    
    if max_weight > 0.4:
        alerts.append(f"Concentration élevée: {max_asset} représente {max_weight:.1%}")
        recommendations.append(
            "Envisager des contraintes de poids maximum pour diversifier."
        )
    
    # Nombre d'actifs significatifs
    significant_assets = (weights > 0.05).sum()
    total_assets = len(weights)
    
    if significant_assets < total_assets * 0.3:
        interpretations.append(
            f"📊 Le portefeuille est concentré sur {significant_assets} actifs principaux."
        )
    
    # Analyse du profil de risque
    if phi is not None:
        if phi >= 5:
            interpretations.append(
                "🛡️ Profil prudent: le portefeuille minimise le risque."
            )
        elif phi <= 1:
            interpretations.append(
                "🚀 Profil agressif: exposition maximale aux rendements."
            )
            alerts.append("Volatilité élevée attendue")
        else:
            interpretations.append(
                f"⚖️ Profil équilibré (φ = {phi}): compromis risque-rendement."
            )
    
    # Analyse du Sharpe
    if sharpe > 1.0:
        interpretations.append(
            f"✅ Excellent ratio de Sharpe ({sharpe:.2f}): rendement ajusté au risque attractif."
        )
    elif sharpe > 0.5:
        interpretations.append(
            f"👍 Bon ratio de Sharpe ({sharpe:.2f}): performance correcte."
        )
    elif sharpe > 0:
        interpretations.append(
            f"📊 Ratio de Sharpe modeste ({sharpe:.2f})."
        )
        recommendations.append(
            "Considérer une réallocation vers des actifs plus efficients."
        )
    else:
        alerts.append(f"Ratio de Sharpe négatif ({sharpe:.2f})")
        recommendations.append(
            "Le rendement ne compense pas le risque pris."
        )
    
    return {
        'interpretations': interpretations,
        'recommendations': recommendations,
        'alerts': alerts
    }


def interpret_risk_analysis(risk_metrics: Dict) -> Dict[str, List[str]]:
    """
    Interprète les métriques de risque.
    
    Parameters
    ----------
    risk_metrics : dict
        Métriques de risque (VaR, CVaR, contributions, etc.)
    
    Returns
    -------
    dict
        Messages d'interprétation
    """
    interpretations = []
    recommendations = []
    alerts = []
    
    # Comparaison VaR paramétrique vs historique
    if 'var_parametric' in risk_metrics and 'var_historical' in risk_metrics:
        var_param = risk_metrics['var_parametric']['var_pct']
        var_hist = risk_metrics['var_historical']['var_pct']
        
        diff_pct = (var_hist - var_param) / var_param * 100 if var_param > 0 else 0
        
        if var_hist > var_param * 1.2:
            interpretations.append(
                f"⚠️ VaR historique ({var_hist:.2%}) > VaR paramétrique ({var_param:.2%})."
            )
            recommendations.append(
                "Distribution non normale avec queues épaisses. Utiliser VaR historique ou CVaR."
            )
            alerts.append("Sous-estimation du risque par le modèle gaussien")
        elif var_hist < var_param * 0.8:
            interpretations.append(
                f"📊 VaR historique ({var_hist:.2%}) < VaR paramétrique ({var_param:.2%})."
            )
            interpretations.append(
                "Le modèle gaussien surestime le risque sur données historiques."
            )
    
    # Analyse CVaR
    if 'cvar' in risk_metrics:
        cvar = risk_metrics['cvar']['cvar_pct']
        var = risk_metrics['cvar']['var_pct']
        
        cvar_var_ratio = cvar / var if var > 0 else 1
        
        interpretations.append(
            f"📉 En cas de dépassement de la VaR, la perte moyenne serait de {cvar:.2%} (CVaR)."
        )
        
        if cvar_var_ratio > 1.5:
            alerts.append("CVaR significativement supérieur à la VaR")
            recommendations.append(
                "Risque de pertes extrêmes élevé. Considérer des stratégies de couverture."
            )
    
    # Contributions au risque
    if 'risk_contributions' in risk_metrics:
        contrib = risk_metrics['risk_contributions']['relative_contribution']
        max_contrib = contrib.max()
        max_asset = contrib.idxmax()
        
        if max_contrib > 0.25:
            alerts.append(f"{max_asset} contribue à {max_contrib:.1%} du risque total")
            recommendations.append(
                f"Réduire l'exposition à {max_asset} pour diversifier le risque."
            )
    
    return {
        'interpretations': interpretations,
        'recommendations': recommendations,
        'alerts': alerts
    }


def interpret_capm_results(capm_results: Dict) -> Dict[str, List[str]]:
    """
    Interprète les résultats du CAPM.
    
    Parameters
    ----------
    capm_results : dict
        Résultats CAPM (alpha, beta, R², etc.)
    
    Returns
    -------
    dict
        Messages d'interprétation
    """
    interpretations = []
    recommendations = []
    alerts = []
    
    alpha = capm_results.get('alpha', 0)
    beta = capm_results.get('beta', 1)
    r_squared = capm_results.get('r_squared', 0)
    
    # Interprétation du Beta
    if beta > 1.2:
        interpretations.append(
            f"📈 Portefeuille agressif (β = {beta:.2f}): amplifie les mouvements du marché."
        )
        alerts.append("Sensibilité élevée au marché")
    elif beta < 0.8:
        interpretations.append(
            f"🛡️ Portefeuille défensif (β = {beta:.2f}): résiste aux baisses du marché."
        )
    else:
        interpretations.append(
            f"⚖️ Portefeuille neutre (β = {beta:.2f}): suit le marché."
        )
    
    # Interprétation de l'Alpha
    if alpha > 0.02:
        interpretations.append(
            f"✅ Alpha positif significatif ({alpha:.2%}): surperformance par rapport au CAPM."
        )
    elif alpha < -0.02:
        alerts.append(f"Alpha négatif ({alpha:.2%})")
        recommendations.append(
            "Le portefeuille sous-performe compte tenu de son niveau de risque."
        )
    else:
        interpretations.append(
            f"📊 Alpha proche de zéro ({alpha:.2%}): performance conforme au risque pris."
        )
    
    # Interprétation du R²
    if r_squared > 0.8:
        interpretations.append(
            f"📊 R² élevé ({r_squared:.1%}): le risque est principalement systématique."
        )
    elif r_squared < 0.5:
        interpretations.append(
            f"📊 R² faible ({r_squared:.1%}): risque spécifique important."
        )
        recommendations.append(
            "Possibilité de diversification supplémentaire pour réduire le risque spécifique."
        )
    
    return {
        'interpretations': interpretations,
        'recommendations': recommendations,
        'alerts': alerts
    }


def interpret_backtest_results(backtest_metrics: Dict) -> Dict[str, List[str]]:
    """
    Interprète les résultats du backtest.
    
    Parameters
    ----------
    backtest_metrics : dict
        Métriques de performance du backtest
    
    Returns
    -------
    dict
        Messages d'interprétation
    """
    interpretations = []
    recommendations = []
    alerts = []
    
    sharpe = backtest_metrics.get('sharpe_ratio', 0)
    sortino = backtest_metrics.get('sortino_ratio', 0)
    max_dd = backtest_metrics.get('max_drawdown', {}).get('max_drawdown', 0)
    ann_return = backtest_metrics.get('annualized_return', 0)
    ann_vol = backtest_metrics.get('annualized_volatility', 0)
    
    # Performance globale
    if ann_return > 0.10:
        interpretations.append(
            f"✅ Rendement annualisé attractif: {ann_return:.1%}"
        )
    elif ann_return > 0:
        interpretations.append(
            f"📊 Rendement annualisé positif: {ann_return:.1%}"
        )
    else:
        alerts.append(f"Rendement négatif: {ann_return:.1%}")
    
    # Ratio de Sharpe
    if sharpe > 1.5:
        interpretations.append(
            f"🏆 Excellent Sharpe ({sharpe:.2f}): stratégie très efficiente."
        )
    elif sharpe > 1.0:
        interpretations.append(
            f"✅ Bon Sharpe ({sharpe:.2f}): performance ajustée au risque satisfaisante."
        )
    elif sharpe > 0.5:
        interpretations.append(
            f"📊 Sharpe acceptable ({sharpe:.2f})."
        )
    else:
        recommendations.append(
            f"Sharpe faible ({sharpe:.2f}): revoir la stratégie ou les paramètres."
        )
    
    # Drawdown
    if abs(max_dd) > 0.30:
        alerts.append(f"Drawdown maximum important: {max_dd:.1%}")
        recommendations.append(
            "Envisager des stop-loss ou une réduction du risque."
        )
    elif abs(max_dd) > 0.20:
        interpretations.append(
            f"⚠️ Drawdown significatif: {max_dd:.1%}"
        )
    else:
        interpretations.append(
            f"✅ Drawdown maîtrisé: {max_dd:.1%}"
        )
    
    # Sortino vs Sharpe
    if sortino > sharpe * 1.3:
        interpretations.append(
            "📈 Sortino > Sharpe: la volatilité à la hausse est plus importante qu'à la baisse."
        )
    
    return {
        'interpretations': interpretations,
        'recommendations': recommendations,
        'alerts': alerts
    }


def generate_final_synthesis(
    portfolio_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    normality_results: Optional[Dict] = None
) -> str:
    """
    Génère une synthèse finale du rapport.
    
    Parameters
    ----------
    portfolio_results : dict
        Résultats d'optimisation
    risk_results : dict
        Résultats d'analyse du risque
    backtest_results : dict, optional
        Résultats de backtest
    normality_results : dict, optional
        Résultats des tests de normalité
    
    Returns
    -------
    str
        Texte de synthèse
    """
    synthesis_parts = []
    
    # Introduction
    exp_ret = portfolio_results.get('expected_return', 0)
    vol = portfolio_results.get('volatility', 0)
    phi = portfolio_results.get('phi', 'N/A')
    
    synthesis_parts.append(
        f"Sur la base des données analysées, le portefeuille optimal "
        f"(φ = {phi}) présente une espérance de rendement annuelle de {exp_ret:.1%} "
        f"pour un risque (volatilité) de {vol:.1%}."
    )
    
    # Sharpe
    sharpe = portfolio_results.get('sharpe_ratio', 0)
    if sharpe > 0:
        synthesis_parts.append(
            f"Le ratio de Sharpe de {sharpe:.2f} indique une efficacité "
            f"{'excellente' if sharpe > 1 else 'correcte' if sharpe > 0.5 else 'modeste'}."
        )
    
    # Normalité et risque
    if normality_results is not None and isinstance(normality_results, dict):
        if normality_results.get('normal_ratio', 1) < 0.5:
            synthesis_parts.append(
                "La distribution non normale des rendements (test de Jarque-Bera) "
                "suggère d'utiliser des mesures robustes telles que la CVaR "
                "pour les analyses de stress tests futurs."
            )
    
    # Backtest
    if backtest_results:
        bt_sharpe = backtest_results.get('sharpe_ratio', 0)
        max_dd = backtest_results.get('max_drawdown', {}).get('max_drawdown', 0)
        synthesis_parts.append(
            f"Le backtest historique confirme ces résultats avec un Sharpe de {bt_sharpe:.2f} "
            f"et un drawdown maximum de {max_dd:.1%}."
        )
    
    return " ".join(synthesis_parts)


def get_profile_description(phi: float) -> str:
    """
    Retourne la description du profil d'investisseur.
    
    Parameters
    ----------
    phi : float
        Coefficient d'aversion au risque
    
    Returns
    -------
    str
        Description du profil
    """
    if phi >= 6:
        return "🛡️ Très Prudent - Priorité absolue à la préservation du capital"
    elif phi >= 4:
        return "🔵 Prudent - Préférence pour la stabilité avec rendement modéré"
    elif phi >= 2:
        return "⚖️ Équilibré - Compromis entre risque et rendement"
    elif phi >= 1:
        return "🟠 Dynamique - Acceptation d'une volatilité accrue pour plus de rendement"
    else:
        return "🔴 Agressif - Recherche de rendement maximal, tolérance élevée au risque"


def interpret_diversification(
    weights: pd.Series,
    correlation_matrix: pd.DataFrame
) -> Dict[str, List[str]]:
    """
    Interprète le niveau de diversification du portefeuille.
    
    Parameters
    ----------
    weights : pd.Series
        Poids des actifs
    correlation_matrix : pd.DataFrame
        Matrice de corrélation
    
    Returns
    -------
    dict
        Messages d'interprétation
    """
    interpretations = []
    recommendations = []
    alerts = []
    
    # Concentration (Herfindahl-Hirschman Index)
    hhi = (weights ** 2).sum()
    effective_n = 1 / hhi if hhi > 0 else 0
    
    if hhi > 0.25:
        interpretations.append(
            f"⚠️ Portefeuille concentré (HHI = {hhi:.2%}). "
            f"Nombre effectif d'actifs: {effective_n:.1f}"
        )
        recommendations.append(
            "Envisager une meilleure répartition pour réduire le risque spécifique."
        )
        alerts.append("Concentration élevée")
    else:
        interpretations.append(
            f"✅ Bonne diversification (HHI = {hhi:.2%}). "
            f"Nombre effectif d'actifs: {effective_n:.1f}"
        )
    
    # Corrélations moyennes pondérées
    active_assets = weights[weights > 0.01].index
    if len(active_assets) > 1:
        sub_corr = correlation_matrix.loc[active_assets, active_assets]
        avg_corr = sub_corr.values[np.triu_indices(len(active_assets), 1)].mean()
        
        if avg_corr > 0.7:
            interpretations.append(
                f"📊 Corrélation moyenne élevée ({avg_corr:.2f}) entre les actifs."
            )
            recommendations.append(
                "Les actifs sont fortement corrélés, ce qui limite les bénéfices de diversification."
            )
        elif avg_corr < 0.3:
            interpretations.append(
                f"✅ Faible corrélation moyenne ({avg_corr:.2f}): excellente diversification."
            )
    
    return {
        'interpretations': interpretations,
        'recommendations': recommendations,
        'alerts': alerts,
        'hhi': hhi,
        'effective_n': effective_n
    }


def interpret_market_conditions(
    returns: pd.Series,
    volatility_threshold: float = 0.20
) -> Dict[str, List[str]]:
    """
    Interprète les conditions actuelles du marché.
    
    Parameters
    ----------
    returns : pd.Series
        Rendements récents
    volatility_threshold : float
        Seuil de volatilité élevée
    
    Returns
    -------
    dict
        Messages d'interprétation
    """
    interpretations = []
    recommendations = []
    alerts = []
    
    # Volatilité récente
    recent_vol = returns.tail(21).std() * np.sqrt(252)
    long_vol = returns.std() * np.sqrt(252)
    
    vol_ratio = recent_vol / long_vol if long_vol > 0 else 1
    
    if vol_ratio > 1.5:
        interpretations.append(
            f"🔴 Volatilité récente élevée ({recent_vol:.1%} vs {long_vol:.1%} historique)."
        )
        alerts.append("Régime de haute volatilité")
        recommendations.append(
            "Considérer une réduction de l'exposition ou une augmentation de la couverture."
        )
    elif vol_ratio < 0.7:
        interpretations.append(
            f"🟢 Volatilité récente faible ({recent_vol:.1%} vs {long_vol:.1%} historique)."
        )
        recommendations.append(
            "Conditions calmes favorables à une prise de risque modérée."
        )
    else:
        interpretations.append(
            f"⚖️ Volatilité stable ({recent_vol:.1%})."
        )
    
    # Tendance récente
    recent_return = returns.tail(21).sum()
    
    if recent_return > 0.05:
        interpretations.append(
            f"📈 Tendance haussière récente (+{recent_return:.1%} sur 1 mois)."
        )
    elif recent_return < -0.05:
        interpretations.append(
            f"📉 Tendance baissière récente ({recent_return:.1%} sur 1 mois)."
        )
        alerts.append("Tendance baissière")
    
    return {
        'interpretations': interpretations,
        'recommendations': recommendations,
        'alerts': alerts,
        'volatility_regime': 'high' if vol_ratio > 1.5 else 'low' if vol_ratio < 0.7 else 'normal'
    }


def interpret_var_comparison(
    var_parametric: float,
    var_historical: float,
    cvar: float
) -> Dict[str, List[str]]:
    """
    Interprète la comparaison des différentes mesures de VaR.
    
    Parameters
    ----------
    var_parametric : float
        VaR paramétrique
    var_historical : float
        VaR historique
    cvar : float
        CVaR (Expected Shortfall)
    
    Returns
    -------
    dict
        Messages d'interprétation
    """
    interpretations = []
    recommendations = []
    
    # Comparaison VaR param vs historique
    ratio = var_historical / var_parametric if var_parametric > 0 else 1
    
    if ratio > 1.2:
        interpretations.append(
            f"⚠️ La VaR historique ({var_historical:.2%}) dépasse la VaR paramétrique "
            f"({var_parametric:.2%}) de {(ratio-1)*100:.0f}%."
        )
        recommendations.append(
            "Distribution à queues épaisses: le modèle gaussien sous-estime le risque."
        )
    elif ratio < 0.8:
        interpretations.append(
            f"📊 La VaR paramétrique ({var_parametric:.2%}) surestime le risque "
            f"par rapport à l'historique ({var_historical:.2%})."
        )
    else:
        interpretations.append(
            "✅ VaR paramétrique et historique cohérentes."
        )
    
    # Ratio CVaR/VaR
    cvar_var_ratio = cvar / var_historical if var_historical > 0 else 1
    
    if cvar_var_ratio > 1.5:
        interpretations.append(
            f"🔴 CVaR significativement supérieure à la VaR (ratio: {cvar_var_ratio:.2f})."
        )
        recommendations.append(
            "Risque de pertes extrêmes important. Considérer des stratégies de protection."
        )
    
    return {
        'interpretations': interpretations,
        'recommendations': recommendations,
        'var_ratio': ratio,
        'cvar_var_ratio': cvar_var_ratio
    }


def interpret_performance_attribution(
    alpha: float,
    beta: float,
    r_squared: float,
    market_return: float,
    portfolio_return: float
) -> Dict[str, List[str]]:
    """
    Interprète l'attribution de performance selon le CAPM.
    
    Parameters
    ----------
    alpha : float
        Alpha de Jensen
    beta : float
        Coefficient beta
    r_squared : float
        R² de la régression
    market_return : float
        Rendement du marché
    portfolio_return : float
        Rendement du portefeuille
    
    Returns
    -------
    dict
        Messages d'interprétation
    """
    interpretations = []
    recommendations = []
    alerts = []
    
    # Attribution de la performance
    market_contrib = beta * market_return
    alpha_contrib = alpha
    
    interpretations.append(
        f"📊 Décomposition de la performance ({portfolio_return:.2%}):\n"
        f"   • Contribution du marché: {market_contrib:.2%}\n"
        f"   • Alpha (gestion active): {alpha_contrib:.2%}"
    )
    
    # Qualité de la gestion
    if alpha > 0.02:
        interpretations.append(
            f"✅ Alpha positif significatif: la gestion active ajoute de la valeur."
        )
    elif alpha < -0.02:
        alerts.append("Alpha négatif significatif")
        recommendations.append(
            "La gestion active détruit de la valeur. Considérer une stratégie passive."
        )
    
    # Exposition au marché
    if beta > 1.3:
        recommendations.append(
            f"Le portefeuille amplifie les mouvements du marché (β = {beta:.2f}). "
            f"Réduire le beta en période d'incertitude."
        )
    elif beta < 0.7:
        interpretations.append(
            f"Portefeuille défensif (β = {beta:.2f}): bonne protection en cas de baisse."
        )
    
    # R²
    if r_squared < 0.5:
        interpretations.append(
            f"📊 R² faible ({r_squared:.1%}): le risque spécifique domine."
        )
        recommendations.append(
            "Possibilité de diversification supplémentaire pour réduire le risque non-systématique."
        )
    
    return {
        'interpretations': interpretations,
        'recommendations': recommendations,
        'alerts': alerts,
        'market_contribution': market_contrib,
        'alpha_contribution': alpha_contrib
    }


def generate_action_plan(
    portfolio_results: Dict,
    risk_results: Dict,
    backtest_results: Optional[Dict] = None,
    market_conditions: Optional[Dict] = None
) -> List[Dict]:
    """
    Génère un plan d'action basé sur l'analyse complète.
    
    Parameters
    ----------
    portfolio_results : dict
        Résultats d'optimisation
    risk_results : dict
        Résultats d'analyse du risque
    backtest_results : dict, optional
        Résultats de backtest
    market_conditions : dict, optional
        Conditions de marché
    
    Returns
    -------
    list of dict
        Actions recommandées avec priorité
    """
    actions = []
    
    # Concentration
    if 'weights' in portfolio_results:
        max_weight = portfolio_results['weights'].max()
        if max_weight > 0.4:
            actions.append({
                'priority': 'HIGH',
                'category': 'Allocation',
                'action': f"Réduire la concentration: actif principal à {max_weight:.1%}",
                'justification': "Risque spécifique élevé"
            })
    
    # VaR
    if 'var_historical' in risk_results and 'var_parametric' in risk_results:
        var_h = risk_results['var_historical']['var_pct']
        var_p = risk_results['var_parametric']['var_pct']
        
        if var_h > var_p * 1.3:
            actions.append({
                'priority': 'MEDIUM',
                'category': 'Risque',
                'action': "Utiliser la VaR historique comme mesure principale",
                'justification': "Distribution non-gaussienne détectée"
            })
    
    # Drawdown
    if backtest_results and 'max_drawdown' in backtest_results.get('metrics', {}):
        max_dd = backtest_results['metrics']['max_drawdown']
        if isinstance(max_dd, dict):
            max_dd = max_dd['max_drawdown']
        
        if abs(max_dd) > 0.25:
            actions.append({
                'priority': 'HIGH',
                'category': 'Protection',
                'action': "Implémenter des stop-loss ou réduire l'exposition",
                'justification': f"Drawdown historique important ({max_dd:.1%})"
            })
    
    # Sharpe
    sharpe = portfolio_results.get('sharpe_ratio', 0)
    if sharpe < 0.5:
        actions.append({
            'priority': 'MEDIUM',
            'category': 'Performance',
            'action': "Revoir la stratégie d'allocation",
            'justification': f"Sharpe faible ({sharpe:.2f})"
        })
    
    # Conditions de marché
    if market_conditions:
        if market_conditions.get('volatility_regime') == 'high':
            actions.append({
                'priority': 'HIGH',
                'category': 'Timing',
                'action': "Réduire l'exposition ou augmenter la couverture",
                'justification': "Régime de haute volatilité détecté"
            })
    
    # Trier par priorité
    priority_order = {'HIGH': 0, 'MEDIUM': 1, 'LOW': 2}
    actions.sort(key=lambda x: priority_order.get(x['priority'], 2))
    
    return actions


def format_interpretation_report(
    interpretations: Dict[str, List[str]],
    title: str = "Interprétation de l'Analyse"
) -> str:
    """
    Formate les interprétations en texte structuré.
    
    Parameters
    ----------
    interpretations : dict
        Dictionnaire d'interprétations
    title : str
        Titre du rapport
    
    Returns
    -------
    str
        Rapport formaté
    """
    report = [f"## {title}\n"]
    
    if interpretations.get('alerts'):
        report.append("### ⚠️ Alertes")
        for alert in interpretations['alerts']:
            report.append(f"- {alert}")
        report.append("")
    
    if interpretations.get('interpretations'):
        report.append("### 📊 Observations")
        for interp in interpretations['interpretations']:
            report.append(f"- {interp}")
        report.append("")
    
    if interpretations.get('recommendations'):
        report.append("### 💡 Recommandations")
        for rec in interpretations['recommendations']:
            report.append(f"- {rec}")
        report.append("")
    
    return "\n".join(report)

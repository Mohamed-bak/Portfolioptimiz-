"""
PortfoliOptimiz - Module de performance
Ratios et métriques de performance de portefeuille
"""

import numpy as np
import pandas as pd
from typing import Dict, Optional


def calculate_sharpe_ratio(
    returns: pd.Series,
    rf: float = 0.0,
    periods_per_year: int = 252
) -> float:
    """
    Calcule le ratio de Sharpe.
    
    Sharpe = (R_P - r_f) / σ_P
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    rf : float
        Taux sans risque (annualisé)
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    float
        Ratio de Sharpe annualisé
    """
    excess_return = returns.mean() * periods_per_year - rf
    volatility = returns.std() * np.sqrt(periods_per_year)
    
    return excess_return / volatility if volatility > 0 else 0


def calculate_sortino_ratio(
    returns: pd.Series,
    rf: float = 0.0,
    periods_per_year: int = 252,
    target_return: float = 0.0
) -> float:
    """
    Calcule le ratio de Sortino.
    
    Sortino = (R_P - r_f) / σ_downside
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    rf : float
        Taux sans risque (annualisé)
    periods_per_year : int
        Nombre de périodes par an
    target_return : float
        Rendement cible pour le downside
    
    Returns
    -------
    float
        Ratio de Sortino
    """
    excess_return = returns.mean() * periods_per_year - rf
    
    # Downside deviation
    downside_returns = returns[returns < target_return / periods_per_year]
    downside_std = np.sqrt((downside_returns ** 2).mean()) * np.sqrt(periods_per_year)
    
    return excess_return / downside_std if downside_std > 0 else 0


def calculate_calmar_ratio(
    returns: pd.Series,
    periods_per_year: int = 252
) -> float:
    """
    Calcule le ratio de Calmar.
    
    Calmar = Rendement annualisé / |Max Drawdown|
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    float
        Ratio de Calmar
    """
    annualized_return = (1 + returns.mean()) ** periods_per_year - 1
    
    # Max drawdown
    cumulative = (1 + returns).cumprod()
    running_max = cumulative.cummax()
    drawdown = (cumulative - running_max) / running_max
    max_dd = abs(drawdown.min())
    
    return annualized_return / max_dd if max_dd > 0 else 0


def calculate_information_ratio(
    returns: pd.Series,
    benchmark_returns: pd.Series,
    periods_per_year: int = 252
) -> float:
    """
    Calcule le ratio d'information.
    
    IR = (R_P - R_B) / TE
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    benchmark_returns : pd.Series
        Rendements du benchmark
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    float
        Ratio d'information
    """
    # Aligner les séries
    aligned = pd.concat([returns, benchmark_returns], axis=1).dropna()
    
    excess_returns = aligned.iloc[:, 0] - aligned.iloc[:, 1]
    tracking_error = excess_returns.std() * np.sqrt(periods_per_year)
    mean_excess = excess_returns.mean() * periods_per_year
    
    return mean_excess / tracking_error if tracking_error > 0 else 0


def calculate_tracking_error(
    returns: pd.Series,
    benchmark_returns: pd.Series,
    periods_per_year: int = 252
) -> float:
    """
    Calcule le tracking error.
    
    TE = σ(R_P - R_B)
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    benchmark_returns : pd.Series
        Rendements du benchmark
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    float
        Tracking error annualisé
    """
    aligned = pd.concat([returns, benchmark_returns], axis=1).dropna()
    excess_returns = aligned.iloc[:, 0] - aligned.iloc[:, 1]
    
    return excess_returns.std() * np.sqrt(periods_per_year)


def calculate_omega_ratio(
    returns: pd.Series,
    threshold: float = 0.0
) -> float:
    """
    Calcule le ratio Omega.
    
    Omega = Σ max(R_i - threshold, 0) / Σ max(threshold - R_i, 0)
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    threshold : float
        Seuil de rendement
    
    Returns
    -------
    float
        Ratio Omega
    """
    gains = returns[returns > threshold] - threshold
    losses = threshold - returns[returns <= threshold]
    
    return gains.sum() / losses.sum() if losses.sum() > 0 else np.inf


def calculate_gain_loss_ratio(returns: pd.Series) -> float:
    """
    Calcule le ratio gains/pertes.
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    
    Returns
    -------
    float
        Ratio gains/pertes
    """
    gains = returns[returns > 0]
    losses = returns[returns < 0]
    
    if len(losses) == 0:
        return np.inf
    
    avg_gain = gains.mean() if len(gains) > 0 else 0
    avg_loss = abs(losses.mean())
    
    return avg_gain / avg_loss if avg_loss > 0 else np.inf


def calculate_hit_ratio(returns: pd.Series) -> float:
    """
    Calcule le hit ratio (% de périodes positives).
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    
    Returns
    -------
    float
        Pourcentage de périodes positives
    """
    return (returns > 0).sum() / len(returns) * 100


def calculate_max_drawdown(returns: pd.Series) -> Dict:
    """
    Calcule le drawdown maximum et ses caractéristiques.
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    
    Returns
    -------
    dict
        Max drawdown, dates, durée
    """
    cumulative = (1 + returns).cumprod()
    running_max = cumulative.cummax()
    drawdown = (cumulative - running_max) / running_max
    
    max_dd = drawdown.min()
    max_dd_end = drawdown.idxmin()
    
    # Trouver le début du drawdown
    peak_date = cumulative[:max_dd_end].idxmax()
    
    # Durée
    if hasattr(drawdown.index, 'to_pydatetime'):
        duration = (max_dd_end - peak_date).days
    else:
        duration = len(drawdown[peak_date:max_dd_end])
    
    return {
        'max_drawdown': max_dd,
        'peak_date': peak_date,
        'trough_date': max_dd_end,
        'duration': duration,
        'recovery_date': None  # À calculer si récupération complète
    }


def calculate_upside_capture(
    returns: pd.Series,
    benchmark_returns: pd.Series
) -> float:
    """
    Calcule le ratio de capture à la hausse.
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    benchmark_returns : pd.Series
        Rendements du benchmark
    
    Returns
    -------
    float
        Upside capture ratio
    """
    aligned = pd.concat([returns, benchmark_returns], axis=1).dropna()
    up_market = aligned[aligned.iloc[:, 1] > 0]
    
    if len(up_market) == 0:
        return 0
    
    return (up_market.iloc[:, 0].mean() / up_market.iloc[:, 1].mean()) * 100


def calculate_downside_capture(
    returns: pd.Series,
    benchmark_returns: pd.Series
) -> float:
    """
    Calcule le ratio de capture à la baisse.
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    benchmark_returns : pd.Series
        Rendements du benchmark
    
    Returns
    -------
    float
        Downside capture ratio
    """
    aligned = pd.concat([returns, benchmark_returns], axis=1).dropna()
    down_market = aligned[aligned.iloc[:, 1] < 0]
    
    if len(down_market) == 0:
        return 0
    
    return (down_market.iloc[:, 0].mean() / down_market.iloc[:, 1].mean()) * 100


def calculate_annualized_return(
    returns: pd.Series,
    periods_per_year: int = 252
) -> float:
    """
    Calcule le rendement annualisé.
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    float
        Rendement annualisé
    """
    total_return = (1 + returns).prod()
    n_years = len(returns) / periods_per_year
    
    return total_return ** (1 / n_years) - 1 if n_years > 0 else 0


def calculate_annualized_volatility(
    returns: pd.Series,
    periods_per_year: int = 252
) -> float:
    """
    Calcule la volatilité annualisée.
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    float
        Volatilité annualisée
    """
    return returns.std() * np.sqrt(periods_per_year)


def calculate_all_performance_metrics(
    returns: pd.Series,
    benchmark_returns: Optional[pd.Series] = None,
    rf: float = 0.0,
    periods_per_year: int = 252
) -> Dict:
    """
    Calcule toutes les métriques de performance.
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    benchmark_returns : pd.Series, optional
        Rendements du benchmark
    rf : float
        Taux sans risque
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    dict
        Dictionnaire de toutes les métriques
    """
    metrics = {
        'annualized_return': calculate_annualized_return(returns, periods_per_year),
        'annualized_volatility': calculate_annualized_volatility(returns, periods_per_year),
        'sharpe_ratio': calculate_sharpe_ratio(returns, rf, periods_per_year),
        'sortino_ratio': calculate_sortino_ratio(returns, rf, periods_per_year),
        'calmar_ratio': calculate_calmar_ratio(returns, periods_per_year),
        'omega_ratio': calculate_omega_ratio(returns),
        'gain_loss_ratio': calculate_gain_loss_ratio(returns),
        'hit_ratio': calculate_hit_ratio(returns),
        'max_drawdown': calculate_max_drawdown(returns),
        'total_return': (1 + returns).prod() - 1,
        'n_observations': len(returns)
    }
    
    if benchmark_returns is not None:
        metrics.update({
            'information_ratio': calculate_information_ratio(returns, benchmark_returns, periods_per_year),
            'tracking_error': calculate_tracking_error(returns, benchmark_returns, periods_per_year),
            'upside_capture': calculate_upside_capture(returns, benchmark_returns),
            'downside_capture': calculate_downside_capture(returns, benchmark_returns)
        })
    
    return metrics


def format_performance_table(metrics: Dict) -> pd.DataFrame:
    """
    Formate les métriques en tableau lisible.
    
    Parameters
    ----------
    metrics : dict
        Dictionnaire des métriques
    
    Returns
    -------
    pd.DataFrame
        Tableau formaté
    """
    formatted = []
    
    labels = {
        'annualized_return': ('Rendement Annualisé', '{:.2%}'),
        'annualized_volatility': ('Volatilité Annualisée', '{:.2%}'),
        'sharpe_ratio': ('Ratio de Sharpe', '{:.3f}'),
        'sortino_ratio': ('Ratio de Sortino', '{:.3f}'),
        'calmar_ratio': ('Ratio de Calmar', '{:.3f}'),
        'information_ratio': ('Ratio d\'Information', '{:.3f}'),
        'tracking_error': ('Tracking Error', '{:.2%}'),
        'omega_ratio': ('Ratio Omega', '{:.3f}'),
        'gain_loss_ratio': ('Ratio Gains/Pertes', '{:.2f}'),
        'hit_ratio': ('Hit Ratio', '{:.1f}%'),
        'upside_capture': ('Capture Hausse', '{:.1f}%'),
        'downside_capture': ('Capture Baisse', '{:.1f}%'),
        'total_return': ('Rendement Total', '{:.2%}')
    }
    
    for key, (label, fmt) in labels.items():
        if key in metrics and metrics[key] is not None:
            value = metrics[key]
            if isinstance(value, dict):
                continue
            try:
                formatted.append({
                    'Métrique': label,
                    'Valeur': fmt.format(value)
                })
            except (ValueError, TypeError):
                formatted.append({
                    'Métrique': label,
                    'Valeur': str(value)
                })
    
    # Max Drawdown
    if 'max_drawdown' in metrics:
        md = metrics['max_drawdown']
        if isinstance(md, dict):
            formatted.append({
                'Métrique': 'Max Drawdown',
                'Valeur': '{:.2%}'.format(md['max_drawdown'])
            })
    
    return pd.DataFrame(formatted)

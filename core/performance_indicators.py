"""
PortfoliOptimiz - Module des indicateurs de performance avancés
Calcul des ratios et métriques de performance
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple
from scipy import stats


def calculate_beta(portfolio_returns: pd.Series, benchmark_returns: pd.Series) -> float:
    """Calcule le beta du portefeuille vs le benchmark."""
    if len(portfolio_returns) < 2 or len(benchmark_returns) < 2:
        return np.nan
    
    # Aligner les séries
    aligned = pd.concat([portfolio_returns, benchmark_returns], axis=1, join='inner')
    if len(aligned) < 2:
        return np.nan
    
    aligned.columns = ['portfolio', 'benchmark']
    
    covariance = aligned['portfolio'].cov(aligned['benchmark'])
    variance_benchmark = aligned['benchmark'].var()
    
    if variance_benchmark == 0:
        return np.nan
    
    return covariance / variance_benchmark


def calculate_alpha_jensen(portfolio_returns: pd.Series, benchmark_returns: pd.Series,
                          rf: float = 0.0) -> float:
    """Calcule l'alpha de Jensen."""
    # Aligner
    aligned = pd.concat([portfolio_returns, benchmark_returns], axis=1, join='inner')
    if len(aligned) < 2:
        return np.nan
    
    aligned.columns = ['portfolio', 'benchmark']
    
    beta = calculate_beta(aligned['portfolio'], aligned['benchmark'])
    if np.isnan(beta):
        return np.nan
    
    # Rendements moyens annualisés
    n_periods = len(aligned)
    periods_per_year = 252  # Approximation
    
    r_portfolio = aligned['portfolio'].mean() * periods_per_year
    r_benchmark = aligned['benchmark'].mean() * periods_per_year
    
    # Alpha = Rp - [Rf + Beta * (Rm - Rf)]
    alpha = r_portfolio - (rf + beta * (r_benchmark - rf))
    
    return alpha


def calculate_sharpe_ratio(returns: pd.Series, rf: float = 0.0, 
                          periods_per_year: int = 252) -> float:
    """Calcule le ratio de Sharpe."""
    if len(returns) < 2:
        return np.nan
    
    excess_return = returns.mean() * periods_per_year - rf
    volatility = returns.std() * np.sqrt(periods_per_year)
    
    if volatility == 0:
        return np.nan
    
    return excess_return / volatility


def calculate_treynor_ratio(portfolio_returns: pd.Series, benchmark_returns: pd.Series,
                           rf: float = 0.0, periods_per_year: int = 252) -> float:
    """Calcule le ratio de Treynor."""
    beta = calculate_beta(portfolio_returns, benchmark_returns)
    if np.isnan(beta) or beta == 0:
        return np.nan
    
    excess_return = portfolio_returns.mean() * periods_per_year - rf
    
    return excess_return / beta


def calculate_tracking_error(portfolio_returns: pd.Series, 
                            benchmark_returns: pd.Series,
                            periods_per_year: int = 252) -> float:
    """Calcule le Tracking Error."""
    aligned = pd.concat([portfolio_returns, benchmark_returns], axis=1, join='inner')
    if len(aligned) < 2:
        return np.nan
    
    aligned.columns = ['portfolio', 'benchmark']
    
    diff = aligned['portfolio'] - aligned['benchmark']
    te = diff.std() * np.sqrt(periods_per_year)
    
    return te


def calculate_information_ratio(portfolio_returns: pd.Series,
                               benchmark_returns: pd.Series,
                               periods_per_year: int = 252) -> float:
    """Calcule le ratio d'Information."""
    aligned = pd.concat([portfolio_returns, benchmark_returns], axis=1, join='inner')
    if len(aligned) < 2:
        return np.nan
    
    aligned.columns = ['portfolio', 'benchmark']
    
    excess_return = (aligned['portfolio'].mean() - aligned['benchmark'].mean()) * periods_per_year
    te = calculate_tracking_error(portfolio_returns, benchmark_returns, periods_per_year)
    
    if te == 0 or np.isnan(te):
        return np.nan
    
    return excess_return / te


def calculate_calmar_ratio(returns: pd.Series, periods_per_year: int = 252) -> float:
    """Calcule le ratio de Calmar (rendement annualisé / max drawdown)."""
    if len(returns) < 2:
        return np.nan
    
    # Rendement annualisé
    ann_return = returns.mean() * periods_per_year
    
    # Max drawdown
    cumulative = (1 + returns).cumprod()
    running_max = cumulative.expanding().max()
    drawdowns = (cumulative - running_max) / running_max
    max_dd = abs(drawdowns.min())
    
    if max_dd == 0:
        return np.nan
    
    return ann_return / max_dd


def calculate_omega_ratio(returns: pd.Series, threshold: float = 0.0) -> float:
    """Calcule le ratio d'Omega."""
    if len(returns) < 2:
        return np.nan
    
    excess = returns - threshold
    gains = excess[excess > 0].sum()
    losses = abs(excess[excess < 0].sum())
    
    if losses == 0:
        return np.inf
    
    return gains / losses


def calculate_max_drawdown(returns: pd.Series) -> Dict:
    """Calcule le maximum drawdown avec détails."""
    if len(returns) < 2:
        return {'max_drawdown': np.nan, 'start_date': None, 'end_date': None, 'duration_days': 0}
    
    cumulative = (1 + returns).cumprod()
    running_max = cumulative.expanding().max()
    drawdowns = (cumulative - running_max) / running_max
    
    max_dd = drawdowns.min()
    end_idx = drawdowns.idxmin()
    
    # Trouver le début
    peak_idx = cumulative.loc[:end_idx].idxmax()
    
    # Durée
    try:
        duration = (end_idx - peak_idx).days
    except:
        duration = len(drawdowns.loc[peak_idx:end_idx])
    
    return {
        'max_drawdown': max_dd,
        'start_date': peak_idx,
        'end_date': end_idx,
        'duration_days': duration
    }


def calculate_hit_ratio(returns: pd.Series) -> float:
    """Calcule le hit ratio (% de périodes positives)."""
    if len(returns) < 1:
        return np.nan
    
    positive = (returns > 0).sum()
    total = len(returns)
    
    return positive / total


def calculate_hit_ratio_vs_benchmark(portfolio_returns: pd.Series,
                                    benchmark_returns: pd.Series) -> float:
    """Calcule le hit ratio vs benchmark (% d'outperformance)."""
    aligned = pd.concat([portfolio_returns, benchmark_returns], axis=1, join='inner')
    if len(aligned) < 1:
        return np.nan
    
    aligned.columns = ['portfolio', 'benchmark']
    
    outperform = (aligned['portfolio'] > aligned['benchmark']).sum()
    total = len(aligned)
    
    return outperform / total


def calculate_all_performance_indicators(
    portfolio_returns: pd.Series,
    benchmark_returns: Optional[pd.Series] = None,
    rf: float = 0.0,
    periods_per_year: int = 252
) -> Dict[str, float]:
    """
    Calcule tous les indicateurs de performance.
    
    Parameters
    ----------
    portfolio_returns : pd.Series
        Rendements du portefeuille
    benchmark_returns : pd.Series, optional
        Rendements du benchmark
    rf : float
        Taux sans risque annualisé
    periods_per_year : int
        Nombre de périodes par an
        
    Returns
    -------
    Dict[str, float]
        Dictionnaire des indicateurs
    """
    indicators = {}
    
    # Ratio de Sharpe
    indicators['Ratio de Sharpe'] = calculate_sharpe_ratio(portfolio_returns, rf, periods_per_year)
    
    # Max Drawdown
    dd_info = calculate_max_drawdown(portfolio_returns)
    indicators['Max Drawdown (MDD)'] = dd_info['max_drawdown']
    
    # Ratio de Calmar
    indicators['Ratio de Calmar'] = calculate_calmar_ratio(portfolio_returns, periods_per_year)
    
    # Ratio d'Omega
    indicators['Ratio d\'Omega'] = calculate_omega_ratio(portfolio_returns, 0)
    
    # Hit Ratio
    indicators['Hit Ratio (périodes +)'] = calculate_hit_ratio(portfolio_returns)
    
    # Si benchmark disponible
    if benchmark_returns is not None and len(benchmark_returns) > 0:
        # Beta
        indicators['Bêta vs Marché'] = calculate_beta(portfolio_returns, benchmark_returns)
        
        # Alpha de Jensen
        indicators['Alpha de Jensen'] = calculate_alpha_jensen(portfolio_returns, benchmark_returns, rf)
        
        # Ratio de Treynor
        indicators['Ratio de Treynor'] = calculate_treynor_ratio(portfolio_returns, benchmark_returns, rf, periods_per_year)
        
        # Tracking Error
        indicators['Tracking Error (TE)'] = calculate_tracking_error(portfolio_returns, benchmark_returns, periods_per_year)
        
        # Ratio d'Information
        indicators['Ratio d\'Information (IR)'] = calculate_information_ratio(portfolio_returns, benchmark_returns, periods_per_year)
        
        # Hit Ratio vs Benchmark
        indicators['Hit Ratio (Outperf.)'] = calculate_hit_ratio_vs_benchmark(portfolio_returns, benchmark_returns)
    
    return indicators


def format_indicators_dataframe(indicators: Dict[str, float]) -> pd.DataFrame:
    """Formate les indicateurs en DataFrame pour affichage."""
    data = []
    
    for name, value in indicators.items():
        if np.isnan(value) if isinstance(value, float) else False:
            formatted = "N/A"
        elif 'Ratio' in name or 'Alpha' in name or 'Bêta' in name:
            formatted = f"{value:.4f}"
        elif 'Drawdown' in name or 'Hit' in name or 'Error' in name:
            formatted = f"{value:.2%}"
        else:
            formatted = f"{value:.4f}"
        
        data.append({
            'Indicateur': name,
            'Valeur': formatted
        })
    
    return pd.DataFrame(data)

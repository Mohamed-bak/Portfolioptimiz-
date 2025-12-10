"""
PortfoliOptimiz - Module de backtesting
Simulation historique et validation des stratégies
"""

import numpy as np
import pandas as pd
from typing import Dict, Optional, Callable, List
from datetime import datetime

from .optimization import (
    minimum_variance_portfolio,
    max_sharpe_portfolio,
    utility_portfolio,
    equal_weight_portfolio
)
from .performance import calculate_all_performance_metrics


def run_backtest(
    prices: pd.DataFrame,
    strategy: str = 'mvp',
    rebalance_freq: str = 'M',
    estimation_window: int = 252,
    rf: float = 0.0,
    phi: float = 3.0,
    allow_short: bool = False,
    transaction_cost: float = 0.001,
    initial_capital: float = 100000
) -> Dict:
    """
    Exécute un backtest de stratégie de portefeuille.
    
    Parameters
    ----------
    prices : pd.DataFrame
        Prix historiques des actifs
    strategy : str
        Stratégie à tester ('mvp', 'max_sharpe', 'utility', 'equal_weight')
    rebalance_freq : str
        Fréquence de rebalancement ('M', 'Q', 'Y')
    estimation_window : int
        Fenêtre d'estimation en jours
    rf : float
        Taux sans risque
    phi : float
        Coefficient d'aversion au risque (pour 'utility')
    allow_short : bool
        Autoriser les positions courtes
    transaction_cost : float
        Coût de transaction (en %)
    initial_capital : float
        Capital initial
    
    Returns
    -------
    dict
        Résultats du backtest
    """
    # Calcul des rendements
    returns = prices.pct_change().dropna()
    
    # S'assurer que l'index est un DatetimeIndex
    if not isinstance(returns.index, pd.DatetimeIndex):
        returns.index = pd.to_datetime(returns.index)
    
    # Vérifier qu'on a assez de données
    if len(returns) < estimation_window + 20:
        raise ValueError(f"Pas assez de données pour le backtest. "
                        f"Nécessaire: {estimation_window + 20}, Disponible: {len(returns)}")
    
    # Dates de rebalancement
    rebalance_dates = returns.resample(rebalance_freq).last().index
    rebalance_dates = rebalance_dates[rebalance_dates >= returns.index[estimation_window]]
    rebalance_dates = list(rebalance_dates)  # Convertir en liste pour manipulation
    
    if len(rebalance_dates) < 2:
        raise ValueError("Pas assez de dates de rebalancement. Réduire la fenêtre d'estimation ou la fréquence.")
    
    # Initialisation
    portfolio_values = [initial_capital]
    portfolio_returns = []
    weights_history = []
    dates = [returns.index[estimation_window - 1]]
    
    current_weights = None
    current_value = initial_capital
    
    for i in range(len(rebalance_dates) - 1):
        rebal_date = rebalance_dates[i]
        next_rebal_date = rebalance_dates[i + 1]
        
        # Trouver l'index le plus proche dans returns
        try:
            est_end_idx = returns.index.get_indexer([rebal_date], method='ffill')[0]
        except:
            est_end_idx = returns.index.searchsorted(rebal_date)
        
        if est_end_idx < 0:
            est_end_idx = 0
        if est_end_idx >= len(returns):
            est_end_idx = len(returns) - 1
            
        est_start_idx = max(0, est_end_idx - estimation_window)
        estimation_returns = returns.iloc[est_start_idx:est_end_idx]
        
        if len(estimation_returns) < 30:
            continue  # Pas assez de données pour cette période
        
        # Calcul des paramètres
        r = estimation_returns.mean() * 252
        Sigma = estimation_returns.cov() * 252
        
        # Vérifier que Sigma est valide
        if Sigma.isnull().any().any():
            continue
        
        # Optimisation selon la stratégie
        try:
            if strategy == 'mvp':
                result = minimum_variance_portfolio(Sigma, allow_short)
            elif strategy == 'max_sharpe':
                result = max_sharpe_portfolio(r, Sigma, rf, allow_short)
            elif strategy == 'utility':
                result = utility_portfolio(r, Sigma, phi, allow_short)
            elif strategy == 'equal_weight':
                result = equal_weight_portfolio(r, Sigma)
            else:
                raise ValueError(f"Stratégie inconnue: {strategy}")
        except Exception:
            continue  # Passer à la prochaine période si l'optimisation échoue
        
        new_weights = result['weights']
        
        # Coûts de transaction
        if current_weights is not None:
            turnover = np.abs(new_weights - current_weights).sum()
            tc_cost = current_value * turnover * transaction_cost
            current_value -= tc_cost
        
        current_weights = new_weights
        weights_history.append({
            'date': rebal_date,
            **new_weights.to_dict()
        })
        
        # Période de holding jusqu'au prochain rebalancement
        # Utiliser les indices numériques pour éviter les problèmes de Timestamp
        try:
            start_idx = returns.index.get_indexer([rebal_date], method='bfill')[0]
            end_idx = returns.index.get_indexer([next_rebal_date], method='ffill')[0]
        except:
            start_idx = returns.index.searchsorted(rebal_date)
            end_idx = returns.index.searchsorted(next_rebal_date)
        
        if start_idx < 0:
            start_idx = 0
        if end_idx >= len(returns):
            end_idx = len(returns) - 1
        if end_idx <= start_idx:
            continue
            
        holding_returns = returns.iloc[start_idx:end_idx + 1]
        
        if len(holding_returns) > 0:
            # Rendements du portefeuille
            portfolio_daily_returns = (holding_returns * current_weights).sum(axis=1)
            
            for date, ret in portfolio_daily_returns.items():
                current_value = current_value * (1 + ret)
                portfolio_values.append(current_value)
                portfolio_returns.append(ret)
                dates.append(date)
    
    # Vérifier qu'on a des résultats
    if len(portfolio_returns) == 0:
        raise ValueError("Aucun rendement calculé. Vérifier les données et paramètres.")
    
    # Création des séries résultats
    portfolio_returns_series = pd.Series(portfolio_returns, index=dates[1:len(portfolio_returns)+1])
    portfolio_values_series = pd.Series(portfolio_values[:len(dates)], index=dates[:len(portfolio_values)])
    
    if len(weights_history) > 0:
        weights_df = pd.DataFrame(weights_history).set_index('date')
    else:
        weights_df = pd.DataFrame()
    
    # Métriques de performance
    performance_metrics = calculate_all_performance_metrics(
        portfolio_returns_series,
        rf=rf
    )
    
    return {
        'strategy': strategy,
        'returns': portfolio_returns_series,
        'values': portfolio_values_series,
        'weights_history': weights_df,
        'metrics': performance_metrics,
        'rebalance_dates': rebalance_dates,
        'n_rebalances': len(rebalance_dates),
        'final_value': current_value,
        'total_return': (current_value - initial_capital) / initial_capital
    }


def run_benchmark_comparison(
    prices: pd.DataFrame,
    benchmark_prices: pd.Series,
    strategies: List[str] = ['mvp', 'max_sharpe', 'equal_weight'],
    **kwargs
) -> pd.DataFrame:
    """
    Compare plusieurs stratégies avec un benchmark.
    
    Parameters
    ----------
    prices : pd.DataFrame
        Prix des actifs
    benchmark_prices : pd.Series
        Prix du benchmark
    strategies : list
        Liste des stratégies à comparer
    **kwargs
        Arguments supplémentaires pour run_backtest
    
    Returns
    -------
    pd.DataFrame
        Comparaison des performances
    """
    results = []
    
    # S'assurer que benchmark_prices est une Series
    if isinstance(benchmark_prices, pd.DataFrame):
        benchmark_prices = benchmark_prices.iloc[:, 0]
    
    # Supprimer les NaN
    benchmark_prices = benchmark_prices.dropna()
    
    if len(benchmark_prices) == 0:
        raise ValueError("Pas de données de benchmark valides")
    
    # Benchmark
    benchmark_returns = benchmark_prices.pct_change().dropna()
    
    if len(benchmark_returns) == 0:
        raise ValueError("Pas de rendements de benchmark calculables")
    
    benchmark_metrics = calculate_all_performance_metrics(benchmark_returns)
    
    # Extraire max_drawdown de manière sûre
    max_dd_bench = benchmark_metrics.get('max_drawdown', {})
    if isinstance(max_dd_bench, dict):
        max_dd_value_bench = max_dd_bench.get('max_drawdown', 0)
    else:
        max_dd_value_bench = float(max_dd_bench) if max_dd_bench else 0
    
    results.append({
        'Strategy': 'Benchmark',
        'Return': benchmark_metrics.get('annualized_return', 0),
        'Volatility': benchmark_metrics.get('annualized_volatility', 0),
        'Sharpe': benchmark_metrics.get('sharpe_ratio', 0),
        'Max DD': max_dd_value_bench,
        'Sortino': benchmark_metrics.get('sortino_ratio', 0)
    })
    
    # Stratégies
    for strategy in strategies:
        try:
            backtest = run_backtest(prices, strategy=strategy, **kwargs)
            metrics = backtest['metrics']
            
            # Extraire max_drawdown de manière sûre
            max_dd = metrics.get('max_drawdown', {})
            if isinstance(max_dd, dict):
                max_dd_value = max_dd.get('max_drawdown', 0)
            else:
                max_dd_value = float(max_dd) if max_dd else 0
            
            results.append({
                'Strategy': strategy.upper(),
                'Return': metrics.get('annualized_return', 0),
                'Volatility': metrics.get('annualized_volatility', 0),
                'Sharpe': metrics.get('sharpe_ratio', 0),
                'Max DD': max_dd_value,
                'Sortino': metrics.get('sortino_ratio', 0)
            })
        except Exception as e:
            # Si une stratégie échoue, ajouter des valeurs par défaut
            results.append({
                'Strategy': f"{strategy.upper()} (erreur)",
                'Return': 0,
                'Volatility': 0,
                'Sharpe': 0,
                'Max DD': 0,
                'Sortino': 0
            })
    
    return pd.DataFrame(results)


def rolling_backtest(
    prices: pd.DataFrame,
    strategy: str = 'mvp',
    window_size: int = 252,
    step_size: int = 21,
    **kwargs
) -> Dict:
    """
    Backtest avec fenêtre roulante pour analyse de robustesse.
    
    Parameters
    ----------
    prices : pd.DataFrame
        Prix des actifs
    strategy : str
        Stratégie à tester
    window_size : int
        Taille de la fenêtre d'estimation
    step_size : int
        Pas entre chaque estimation
    **kwargs
        Arguments supplémentaires
    
    Returns
    -------
    dict
        Statistiques roulantes
    """
    returns = prices.pct_change().dropna()
    n_obs = len(returns)
    
    rolling_sharpes = []
    rolling_returns = []
    rolling_vols = []
    dates = []
    
    for start in range(0, n_obs - window_size, step_size):
        end = start + window_size
        window_returns = returns.iloc[start:end]
        
        # Estimation des paramètres
        r = window_returns.mean() * 252
        Sigma = window_returns.cov() * 252
        
        # Optimisation
        if strategy == 'mvp':
            result = minimum_variance_portfolio(Sigma, kwargs.get('allow_short', False))
        elif strategy == 'max_sharpe':
            result = max_sharpe_portfolio(r, Sigma, kwargs.get('rf', 0), kwargs.get('allow_short', False))
        else:
            result = equal_weight_portfolio(r, Sigma)
        
        weights = result['weights']
        
        # Performance out-of-sample
        if end < n_obs:
            oos_returns = returns.iloc[end:min(end + step_size, n_obs)]
            port_returns = (oos_returns * weights).sum(axis=1)
            
            rolling_returns.append(port_returns.mean() * 252)
            rolling_vols.append(port_returns.std() * np.sqrt(252))
            sharpe = rolling_returns[-1] / rolling_vols[-1] if rolling_vols[-1] > 0 else 0
            rolling_sharpes.append(sharpe)
            dates.append(returns.index[end])
    
    return {
        'dates': dates,
        'rolling_sharpe': pd.Series(rolling_sharpes, index=dates),
        'rolling_return': pd.Series(rolling_returns, index=dates),
        'rolling_volatility': pd.Series(rolling_vols, index=dates),
        'mean_sharpe': np.mean(rolling_sharpes),
        'std_sharpe': np.std(rolling_sharpes)
    }


def calculate_turnover(weights_history: pd.DataFrame) -> pd.Series:
    """
    Calcule le turnover du portefeuille.
    
    Parameters
    ----------
    weights_history : pd.DataFrame
        Historique des poids
    
    Returns
    -------
    pd.Series
        Turnover à chaque rebalancement
    """
    turnover = weights_history.diff().abs().sum(axis=1)
    return turnover.dropna()


def calculate_yearly_returns(returns: pd.Series) -> pd.DataFrame:
    """
    Calcule les rendements annuels.
    
    Parameters
    ----------
    returns : pd.Series
        Rendements quotidiens
    
    Returns
    -------
    pd.DataFrame
        Rendements par année
    """
    yearly = returns.groupby(returns.index.year).apply(
        lambda x: (1 + x).prod() - 1
    )
    
    return pd.DataFrame({
        'Year': yearly.index,
        'Return': yearly.values
    })


def calculate_monthly_returns(returns: pd.Series) -> pd.DataFrame:
    """
    Calcule les rendements mensuels.
    
    Parameters
    ----------
    returns : pd.Series
        Rendements quotidiens
    
    Returns
    -------
    pd.DataFrame
        Matrice des rendements mensuels
    """
    monthly = returns.groupby([returns.index.year, returns.index.month]).apply(
        lambda x: (1 + x).prod() - 1
    ).unstack()
    
    monthly.columns = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                       'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][:len(monthly.columns)]
    
    return monthly


def analyze_drawdowns(returns: pd.Series, top_n: int = 5) -> pd.DataFrame:
    """
    Analyse les principaux drawdowns.
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    top_n : int
        Nombre de drawdowns à analyser
    
    Returns
    -------
    pd.DataFrame
        Top drawdowns avec caractéristiques
    """
    # S'assurer que returns est une Series
    if isinstance(returns, pd.DataFrame):
        returns = returns.iloc[:, 0]
    
    # Supprimer les NaN et réinitialiser l'index pour éviter les doublons
    returns = returns.dropna()
    
    if len(returns) == 0:
        return pd.DataFrame(columns=['Start', 'Trough', 'Recovery', 'Depth', 'Length (days)'])
    
    # Réinitialiser l'index si dupliqué
    if returns.index.duplicated().any():
        returns = returns.reset_index(drop=True)
    
    cumulative = (1 + returns).cumprod()
    running_max = cumulative.cummax()
    drawdown = (cumulative - running_max) / running_max
    
    # Identifier les périodes de drawdown
    is_dd = drawdown < 0
    dd_groups = (~is_dd).cumsum()
    
    drawdowns_info = []
    
    for group in dd_groups.unique():
        group_dd = drawdown[dd_groups == group]
        if (group_dd < 0).any():
            min_dd = group_dd.min()
            start_idx = group_dd.index[0]
            end_idx = group_dd.idxmin()
            
            # Chercher la date de récupération
            recovery_data = cumulative[cumulative.index >= end_idx]
            
            # Extraire la valeur scalaire du peak de manière sûre
            peak_val = running_max.iloc[running_max.index.get_indexer([start_idx], method='nearest')[0]]
            if isinstance(peak_val, pd.Series):
                peak_val = peak_val.iloc[0]
            peak_value = float(peak_val)
            
            # Comparer avec la valeur scalaire
            recovery_mask = recovery_data >= peak_value
            
            if recovery_mask.any():
                recovery_idx = recovery_mask.idxmax()
            else:
                recovery_idx = None
            
            # Récupérer les dates réelles si l'index est DatetimeIndex
            try:
                start_date = returns.index[start_idx] if isinstance(start_idx, int) else start_idx
                end_date = returns.index[end_idx] if isinstance(end_idx, int) else end_idx
                recovery_date = returns.index[recovery_idx] if recovery_idx is not None and isinstance(recovery_idx, int) else recovery_idx
            except:
                start_date = start_idx
                end_date = end_idx
                recovery_date = recovery_idx
            
            # Calculer la durée
            try:
                if hasattr(end_date, 'days') or hasattr(start_date, 'days'):
                    length_days = (end_date - start_date).days
                else:
                    length_days = abs(end_idx - start_idx) if isinstance(end_idx, (int, np.integer)) else len(group_dd)
            except:
                length_days = len(group_dd)
            
            drawdowns_info.append({
                'Start': start_date,
                'Trough': end_date,
                'Recovery': recovery_date,
                'Depth': min_dd,
                'Length (days)': length_days
            })
    
    # Trier par profondeur
    df = pd.DataFrame(drawdowns_info)
    if len(df) > 0:
        df = df.sort_values('Depth').head(top_n)
    
    return df


def backtest_summary_report(backtest_results: Dict) -> str:
    """
    Génère un résumé textuel détaillé et amélioré du backtest.
    
    Parameters
    ----------
    backtest_results : dict
        Résultats du backtest
    
    Returns
    -------
    str
        Rapport textuel formaté
    """
    metrics = backtest_results['metrics']
    
    # Extraire max_drawdown de manière sûre
    max_dd = metrics.get('max_drawdown', {})
    if isinstance(max_dd, dict):
        max_dd_value = max_dd.get('max_drawdown', 0)
        max_dd_duration = max_dd.get('duration', 'N/A')
        peak_date = max_dd.get('peak_date', 'N/A')
        trough_date = max_dd.get('trough_date', 'N/A')
    else:
        max_dd_value = float(max_dd) if max_dd else 0
        max_dd_duration = 'N/A'
        peak_date = 'N/A'
        trough_date = 'N/A'
    
    # Formater les dates
    if hasattr(peak_date, 'strftime'):
        peak_date = peak_date.strftime('%Y-%m-%d')
    if hasattr(trough_date, 'strftime'):
        trough_date = trough_date.strftime('%Y-%m-%d')
    
    # Calculer des statistiques supplémentaires
    returns = backtest_results.get('returns', pd.Series())
    if len(returns) > 0:
        best_day = returns.max() * 100
        worst_day = returns.min() * 100
        positive_days = (returns > 0).sum()
        negative_days = (returns < 0).sum()
        total_days = len(returns)
        avg_positive = returns[returns > 0].mean() * 100 if positive_days > 0 else 0
        avg_negative = returns[returns < 0].mean() * 100 if negative_days > 0 else 0
    else:
        best_day = worst_day = avg_positive = avg_negative = 0
        positive_days = negative_days = total_days = 0
    
    # Évaluation qualitative
    sharpe = metrics.get('sharpe_ratio', 0)
    if sharpe > 1.5:
        sharpe_eval = "Excellent ⭐⭐⭐"
    elif sharpe > 1.0:
        sharpe_eval = "Très Bon ⭐⭐"
    elif sharpe > 0.5:
        sharpe_eval = "Correct ⭐"
    elif sharpe > 0:
        sharpe_eval = "Faible ⚠️"
    else:
        sharpe_eval = "Négatif ❌"
    
    if abs(max_dd_value) < 0.10:
        dd_eval = "Faible ✅"
    elif abs(max_dd_value) < 0.20:
        dd_eval = "Modéré ⚠️"
    elif abs(max_dd_value) < 0.30:
        dd_eval = "Élevé ⚠️⚠️"
    else:
        dd_eval = "Très Élevé ❌"
    
    strategy_name = backtest_results.get('strategy', 'N/A').upper()
    
    report = f"""
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                    📊 RAPPORT DE BACKTEST - {strategy_name:^20}                    ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃                                                                              ┃
┃  📈 PERFORMANCE                                                              ┃
┃  ─────────────────────────────────────────────────────────────────────────   ┃
┃    Rendement Total:              {backtest_results['total_return']:>12.2%}                            ┃
┃    Rendement Annualisé:          {metrics.get('annualized_return', 0):>12.2%}                            ┃
┃    Valeur Finale:                {backtest_results.get('final_value', 0):>12,.0f} €                         ┃
┃                                                                              ┃
┃  📉 RISQUE                                                                   ┃
┃  ─────────────────────────────────────────────────────────────────────────   ┃
┃    Volatilité Annualisée:        {metrics.get('annualized_volatility', 0):>12.2%}                            ┃
┃    Max Drawdown:                 {max_dd_value:>12.2%}    [{dd_eval}]              ┃
┃    Durée Max Drawdown:           {str(max_dd_duration):>12} jours                       ┃
┃    Période:                      {str(peak_date):>12} → {str(trough_date)}              ┃
┃                                                                              ┃
┃  ⚖️  RATIOS AJUSTÉS AU RISQUE                                                 ┃
┃  ─────────────────────────────────────────────────────────────────────────   ┃
┃    Ratio de Sharpe:              {metrics.get('sharpe_ratio', 0):>12.3f}    [{sharpe_eval}]        ┃
┃    Ratio de Sortino:             {metrics.get('sortino_ratio', 0):>12.3f}                            ┃
┃    Ratio de Calmar:              {metrics.get('calmar_ratio', 0):>12.3f}                            ┃
┃    Ratio Omega:                  {metrics.get('omega_ratio', 0):>12.3f}                            ┃
┃                                                                              ┃
┃  📊 STATISTIQUES DÉTAILLÉES                                                  ┃
┃  ─────────────────────────────────────────────────────────────────────────   ┃
┃    Hit Ratio (jours positifs):   {metrics.get('hit_ratio', 0):>12.1f}%                           ┃
┃    Jours Positifs / Négatifs:    {positive_days:>6} / {negative_days:<6}                          ┃
┃    Meilleur Jour:                {best_day:>12.2f}%                           ┃
┃    Pire Jour:                    {worst_day:>12.2f}%                           ┃
┃    Gain Moyen (jours +):         {avg_positive:>12.2f}%                           ┃
┃    Perte Moyenne (jours -):      {avg_negative:>12.2f}%                           ┃
┃    Ratio Gain/Perte:             {metrics.get('gain_loss_ratio', 0):>12.2f}                            ┃
┃                                                                              ┃
┃  🔄 REBALANCEMENT                                                            ┃
┃  ─────────────────────────────────────────────────────────────────────────   ┃
┃    Nombre de Rebalancings:       {backtest_results.get('n_rebalances', 0):>12}                            ┃
┃    Total Observations:           {total_days:>12}                            ┃
┃                                                                              ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

╭─────────────────────────────────────────────────────────────────────────────╮
│  💡 INTERPRÉTATION                                                          │
├─────────────────────────────────────────────────────────────────────────────┤
"""
    
    # Ajouter l'interprétation
    interpretations = []
    
    ann_return = metrics.get('annualized_return', 0)
    ann_vol = metrics.get('annualized_volatility', 0)
    
    if ann_return > 0.15:
        interpretations.append("│  ✅ Rendement annualisé excellent (>15%)                                  │")
    elif ann_return > 0.08:
        interpretations.append("│  ✅ Rendement annualisé satisfaisant (8-15%)                              │")
    elif ann_return > 0:
        interpretations.append("│  ⚠️  Rendement annualisé modeste (<8%)                                    │")
    else:
        interpretations.append("│  ❌ Rendement annualisé négatif - stratégie à revoir                      │")
    
    if sharpe > 1:
        interpretations.append("│  ✅ Sharpe > 1: Excellente performance ajustée au risque                  │")
    elif sharpe > 0.5:
        interpretations.append("│  ⚠️  Sharpe entre 0.5-1: Performance correcte mais améliorable            │")
    else:
        interpretations.append("│  ❌ Sharpe < 0.5: Rapport rendement/risque insuffisant                    │")
    
    if abs(max_dd_value) > 0.25:
        interpretations.append("│  ⚠️  Drawdown >25%: Risque de pertes importantes en période de stress     │")
    
    if metrics.get('hit_ratio', 0) > 55:
        interpretations.append("│  ✅ Hit ratio >55%: Plus de jours gagnants que perdants                   │")
    
    report += "\n".join(interpretations)
    
    report += """
╰─────────────────────────────────────────────────────────────────────────────╯

📝 Généré par PortfoliOptimiz
"""
    
    return report


def calculate_information_ratio_backtest(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series
) -> float:
    """
    Calcule l'Information Ratio du backtest.
    
    Parameters
    ----------
    portfolio_returns : pd.Series
        Rendements du portefeuille
    benchmark_returns : pd.Series
        Rendements du benchmark
    
    Returns
    -------
    float
        Information Ratio
    """
    # Aligner les séries
    aligned = pd.concat([portfolio_returns, benchmark_returns], axis=1).dropna()
    aligned.columns = ['portfolio', 'benchmark']
    
    excess_returns = aligned['portfolio'] - aligned['benchmark']
    tracking_error = excess_returns.std() * np.sqrt(252)
    
    if tracking_error > 0:
        ir = (excess_returns.mean() * 252) / tracking_error
    else:
        ir = 0.0
    
    return ir


def calculate_capture_ratios(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series
) -> Dict[str, float]:
    """
    Calcule les ratios de capture up/down.
    
    Parameters
    ----------
    portfolio_returns : pd.Series
        Rendements du portefeuille
    benchmark_returns : pd.Series
        Rendements du benchmark
    
    Returns
    -------
    dict
        Ratios de capture (upside, downside)
    """
    aligned = pd.concat([portfolio_returns, benchmark_returns], axis=1).dropna()
    aligned.columns = ['portfolio', 'benchmark']
    
    # Périodes haussières du benchmark
    up_periods = aligned[aligned['benchmark'] > 0]
    if len(up_periods) > 0:
        upside_capture = (1 + up_periods['portfolio']).prod() / (1 + up_periods['benchmark']).prod()
    else:
        upside_capture = 1.0
    
    # Périodes baissières du benchmark
    down_periods = aligned[aligned['benchmark'] < 0]
    if len(down_periods) > 0:
        downside_capture = (1 + down_periods['portfolio']).prod() / (1 + down_periods['benchmark']).prod()
    else:
        downside_capture = 1.0
    
    return {
        'upside_capture': upside_capture,
        'downside_capture': downside_capture,
        'capture_ratio': upside_capture / downside_capture if downside_capture != 0 else np.inf
    }


def calculate_rolling_beta(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series,
    window: int = 60
) -> pd.Series:
    """
    Calcule le beta roulant du portefeuille.
    
    Parameters
    ----------
    portfolio_returns : pd.Series
        Rendements du portefeuille
    benchmark_returns : pd.Series
        Rendements du benchmark
    window : int
        Fenêtre de calcul
    
    Returns
    -------
    pd.Series
        Beta roulant
    """
    aligned = pd.concat([portfolio_returns, benchmark_returns], axis=1).dropna()
    aligned.columns = ['portfolio', 'benchmark']
    
    rolling_cov = aligned['portfolio'].rolling(window).cov(aligned['benchmark'])
    rolling_var = aligned['benchmark'].rolling(window).var()
    
    rolling_beta = rolling_cov / rolling_var
    
    return rolling_beta.dropna()


def monte_carlo_backtest(
    prices: pd.DataFrame,
    strategy: str = 'mvp',
    n_simulations: int = 1000,
    estimation_window: int = 252,
    horizon: int = 252,
    rf: float = 0.0,
    phi: float = 3.0,
    allow_short: bool = False
) -> Dict:
    """
    Backtest par simulation Monte Carlo.
    
    Parameters
    ----------
    prices : pd.DataFrame
        Prix historiques
    strategy : str
        Stratégie à tester
    n_simulations : int
        Nombre de simulations
    estimation_window : int
        Fenêtre d'estimation
    horizon : int
        Horizon de simulation
    rf : float
        Taux sans risque
    phi : float
        Aversion au risque
    allow_short : bool
        Short selling autorisé
    
    Returns
    -------
    dict
        Résultats des simulations
    """
    returns = prices.pct_change().dropna()
    
    # Estimation des paramètres sur les dernières données
    est_returns = returns.iloc[-estimation_window:]
    r = est_returns.mean() * 252
    Sigma = est_returns.cov() * 252
    
    # Optimisation
    if strategy == 'mvp':
        result = minimum_variance_portfolio(Sigma, allow_short)
    elif strategy == 'max_sharpe':
        result = max_sharpe_portfolio(r, Sigma, rf, allow_short)
    elif strategy == 'utility':
        result = utility_portfolio(r, Sigma, phi, allow_short)
    else:
        result = equal_weight_portfolio(r, Sigma)
    
    weights = result['weights']
    
    # Paramètres journaliers
    daily_r = r / 252
    daily_Sigma = Sigma / 252
    
    # Simulations
    final_values = []
    
    for _ in range(n_simulations):
        # Générer des rendements aléatoires
        sim_returns = np.random.multivariate_normal(
            daily_r.values,
            daily_Sigma.values,
            size=horizon
        )
        
        # Rendements du portefeuille
        portfolio_returns = sim_returns @ weights.values
        
        # Valeur finale
        final_value = np.prod(1 + portfolio_returns)
        final_values.append(final_value)
    
    final_values = np.array(final_values)
    
    return {
        'mean_return': np.mean(final_values) - 1,
        'median_return': np.median(final_values) - 1,
        'std_return': np.std(final_values),
        'var_5': np.percentile(final_values, 5) - 1,
        'var_1': np.percentile(final_values, 1) - 1,
        'best_case': np.max(final_values) - 1,
        'worst_case': np.min(final_values) - 1,
        'prob_positive': np.mean(final_values > 1),
        'all_returns': final_values - 1
    }


def walk_forward_optimization(
    prices: pd.DataFrame,
    strategy: str = 'mvp',
    in_sample_size: int = 252,
    out_of_sample_size: int = 63,
    rf: float = 0.0,
    phi: float = 3.0,
    allow_short: bool = False
) -> Dict:
    """
    Optimisation Walk-Forward pour validation robuste.
    
    Parameters
    ----------
    prices : pd.DataFrame
        Prix historiques
    strategy : str
        Stratégie à tester
    in_sample_size : int
        Taille de l'échantillon in-sample
    out_of_sample_size : int
        Taille de l'échantillon out-of-sample
    rf : float
        Taux sans risque
    phi : float
        Aversion au risque
    allow_short : bool
        Short selling autorisé
    
    Returns
    -------
    dict
        Résultats de l'analyse walk-forward
    """
    returns = prices.pct_change().dropna()
    n_obs = len(returns)
    
    oos_returns_all = []
    oos_dates = []
    weights_all = []
    
    step = 0
    while step + in_sample_size + out_of_sample_size <= n_obs:
        # Période in-sample
        is_start = step
        is_end = step + in_sample_size
        is_returns = returns.iloc[is_start:is_end]
        
        # Estimation des paramètres
        r = is_returns.mean() * 252
        Sigma = is_returns.cov() * 252
        
        # Optimisation
        if strategy == 'mvp':
            result = minimum_variance_portfolio(Sigma, allow_short)
        elif strategy == 'max_sharpe':
            result = max_sharpe_portfolio(r, Sigma, rf, allow_short)
        elif strategy == 'utility':
            result = utility_portfolio(r, Sigma, phi, allow_short)
        else:
            result = equal_weight_portfolio(r, Sigma)
        
        weights = result['weights']
        weights_all.append(weights)
        
        # Période out-of-sample
        oos_start = is_end
        oos_end = min(is_end + out_of_sample_size, n_obs)
        oos_returns = returns.iloc[oos_start:oos_end]
        
        # Performance OOS
        portfolio_oos_returns = (oos_returns * weights).sum(axis=1)
        oos_returns_all.extend(portfolio_oos_returns.values)
        oos_dates.extend(portfolio_oos_returns.index)
        
        step += out_of_sample_size
    
    # Agrégation des résultats
    oos_series = pd.Series(oos_returns_all, index=oos_dates)
    
    # Métriques
    ann_return = oos_series.mean() * 252
    ann_vol = oos_series.std() * np.sqrt(252)
    sharpe = ann_return / ann_vol if ann_vol > 0 else 0
    
    return {
        'oos_returns': oos_series,
        'cumulative_returns': (1 + oos_series).cumprod(),
        'annualized_return': ann_return,
        'annualized_volatility': ann_vol,
        'sharpe_ratio': sharpe,
        'n_periods': len(weights_all),
        'weights_history': weights_all
    }

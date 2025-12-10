"""
PortfoliOptimiz - Module de métriques de risque
VaR, CVaR, contributions au risque et stress tests
"""

import numpy as np
import pandas as pd
from scipy import stats
from typing import Dict, Optional, Tuple


def calculate_var_parametric(
    portfolio_return: float,
    portfolio_vol: float,
    confidence_level: float = 0.95,
    horizon: int = 1,
    initial_value: float = 1.0
) -> Dict:
    """
    Calcule la VaR paramétrique (sous hypothèse de normalité).
    
    VaR_α = -(μ_P + z_{1-α} × σ_P)
    """
    daily_return = portfolio_return / 252
    daily_vol = portfolio_vol / np.sqrt(252)
    
    horizon_return = daily_return * horizon
    horizon_vol = daily_vol * np.sqrt(horizon)
    
    z = stats.norm.ppf(1 - confidence_level)
    
    var_pct = -(horizon_return + z * horizon_vol)
    var_abs = var_pct * initial_value
    
    return {
        'var_pct': var_pct,
        'var_abs': var_abs,
        'confidence_level': confidence_level,
        'horizon_days': horizon,
        'method': 'Parametric (Normal)',
        'z_score': z
    }


def calculate_var_historical(
    returns: pd.Series,
    confidence_level: float = 0.95,
    horizon: int = 1,
    initial_value: float = 1.0
) -> Dict:
    """
    Calcule la VaR historique (simulation historique).
    """
    if horizon > 1:
        rolling_returns = returns.rolling(window=horizon).sum().dropna()
    else:
        rolling_returns = returns
    
    var_pct = -np.percentile(rolling_returns, (1 - confidence_level) * 100)
    var_abs = var_pct * initial_value
    
    return {
        'var_pct': var_pct,
        'var_abs': var_abs,
        'confidence_level': confidence_level,
        'horizon_days': horizon,
        'method': 'Historical',
        'n_observations': len(rolling_returns)
    }


def calculate_cvar(
    returns: pd.Series,
    confidence_level: float = 0.95,
    horizon: int = 1,
    initial_value: float = 1.0
) -> Dict:
    """
    Calcule la CVaR (Expected Shortfall).
    
    CVaR_α = E[-R_P | -R_P ≥ VaR_α]
    """
    if horizon > 1:
        rolling_returns = returns.rolling(window=horizon).sum().dropna()
    else:
        rolling_returns = returns
    
    var_threshold = np.percentile(rolling_returns, (1 - confidence_level) * 100)
    
    tail_losses = rolling_returns[rolling_returns <= var_threshold]
    cvar_pct = -tail_losses.mean()
    cvar_abs = cvar_pct * initial_value
    
    return {
        'cvar_pct': cvar_pct,
        'cvar_abs': cvar_abs,
        'var_pct': -var_threshold,
        'confidence_level': confidence_level,
        'horizon_days': horizon,
        'method': 'Historical CVaR',
        'n_tail_observations': len(tail_losses)
    }


def calculate_var_monte_carlo(
    portfolio_return: float,
    portfolio_vol: float,
    confidence_level: float = 0.95,
    horizon: int = 1,
    n_simulations: int = 10000,
    initial_value: float = 1.0,
    seed: int = 42
) -> Dict:
    """
    Calcule la VaR par simulation Monte Carlo.
    """
    np.random.seed(seed)
    
    daily_return = portfolio_return / 252
    daily_vol = portfolio_vol / np.sqrt(252)
    
    simulated_returns = np.random.normal(
        daily_return * horizon,
        daily_vol * np.sqrt(horizon),
        n_simulations
    )
    
    var_pct = -np.percentile(simulated_returns, (1 - confidence_level) * 100)
    var_abs = var_pct * initial_value
    
    tail_losses = simulated_returns[simulated_returns <= -var_pct]
    cvar_pct = -tail_losses.mean() if len(tail_losses) > 0 else var_pct
    
    return {
        'var_pct': var_pct,
        'var_abs': var_abs,
        'cvar_pct': cvar_pct,
        'cvar_abs': cvar_pct * initial_value,
        'confidence_level': confidence_level,
        'horizon_days': horizon,
        'method': 'Monte Carlo',
        'n_simulations': n_simulations
    }


def calculate_risk_contributions(
    weights: pd.Series,
    Sigma: pd.DataFrame
) -> Dict:
    """
    Calcule les contributions au risque de chaque actif.
    
    RC_i = π_i × (Σπ)_i
    Contribution relative = RC_i / σ_P
    """
    w = weights.values
    cov = Sigma.values
    
    portfolio_var = w @ cov @ w
    portfolio_vol = np.sqrt(portfolio_var)
    
    marginal_contrib = cov @ w / portfolio_vol
    risk_contrib = w * (cov @ w)
    relative_contrib = risk_contrib / portfolio_var
    
    return {
        'marginal_contribution': pd.Series(marginal_contrib, index=weights.index),
        'risk_contribution': pd.Series(risk_contrib, index=weights.index),
        'relative_contribution': pd.Series(relative_contrib, index=weights.index),
        'portfolio_volatility': portfolio_vol
    }


def calculate_drawdown(cumulative_returns: pd.Series) -> Dict:
    """
    Calcule le drawdown historique.
    
    Drawdown = 1 - V_t / max(V_s pour s < t)
    """
    running_max = cumulative_returns.cummax()
    drawdown = (cumulative_returns - running_max) / running_max
    
    max_drawdown = drawdown.min()
    max_dd_date = drawdown.idxmin()
    
    is_drawdown = drawdown < 0
    drawdown_periods = is_drawdown.astype(int).groupby((~is_drawdown).cumsum()).cumsum()
    max_drawdown_duration = drawdown_periods.max()
    
    return {
        'drawdown_series': drawdown,
        'max_drawdown': max_drawdown,
        'max_drawdown_date': max_dd_date,
        'max_drawdown_duration': max_drawdown_duration,
        'current_drawdown': drawdown.iloc[-1]
    }


def calculate_maximum_loss(returns: pd.Series, window: int = 5) -> float:
    """
    Calcule la perte maximale sur une fenêtre donnée.
    """
    cumulative = (1 + returns).rolling(window=window).apply(np.prod, raw=True) - 1
    return cumulative.min()


def stress_test_portfolio(
    weights: pd.Series,
    r: pd.Series,
    Sigma: pd.DataFrame,
    scenarios: Dict[str, Dict]
) -> pd.DataFrame:
    """
    Effectue des stress tests sur le portefeuille.
    """
    results = []
    w = weights.values
    
    base_return = w @ r.values
    base_vol = np.sqrt(w @ Sigma.values @ w)
    
    results.append({
        'Scenario': 'Base',
        'Rendement': base_return,
        'Volatilité': base_vol,
        'VaR 95%': calculate_var_parametric(base_return, base_vol)['var_pct'],
        'Impact': 0
    })
    
    for name, params in scenarios.items():
        stressed_r = r.values * (1 + params.get('return_shock', 0))
        vol_mult = params.get('vol_multiplier', 1)
        stressed_Sigma = Sigma.values * vol_mult
        
        if 'corr_stress' in params:
            corr_factor = params['corr_stress']
            std = np.sqrt(np.diag(Sigma.values))
            corr = Sigma.values / np.outer(std, std)
            stressed_corr = corr + corr_factor * (1 - np.abs(corr))
            np.fill_diagonal(stressed_corr, 1)
            stressed_Sigma = stressed_corr * np.outer(std * vol_mult, std * vol_mult)
        
        stressed_return = w @ stressed_r
        stressed_vol = np.sqrt(w @ stressed_Sigma @ w)
        
        results.append({
            'Scenario': name,
            'Rendement': stressed_return,
            'Volatilité': stressed_vol,
            'VaR 95%': calculate_var_parametric(stressed_return, stressed_vol)['var_pct'],
            'Impact': stressed_return - base_return
        })
    
    return pd.DataFrame(results)


def get_default_stress_scenarios() -> Dict:
    """
    Retourne les scénarios de stress par défaut.
    """
    return {
        'Krach Actions (-20%)': {
            'return_shock': -0.20,
            'vol_multiplier': 2.0
        },
        'Crise de Volatilité': {
            'return_shock': -0.05,
            'vol_multiplier': 2.5,
            'corr_stress': 0.3
        },
        'Récession Modérée': {
            'return_shock': -0.10,
            'vol_multiplier': 1.5
        },
        'Hausse des Taux': {
            'return_shock': -0.08,
            'vol_multiplier': 1.3
        },
        'Contagion Globale': {
            'return_shock': -0.15,
            'vol_multiplier': 2.0,
            'corr_stress': 0.5
        }
    }


def calculate_component_var(
    weights: pd.Series,
    Sigma: pd.DataFrame,
    confidence_level: float = 0.95
) -> pd.Series:
    """
    Calcule la VaR composante de chaque actif.
    """
    w = weights.values
    portfolio_vol = np.sqrt(w @ Sigma.values @ w)
    z = stats.norm.ppf(1 - confidence_level)
    
    marginal_var = z * (Sigma.values @ w) / portfolio_vol
    component_var = w * marginal_var
    
    return pd.Series(component_var, index=weights.index)


def calculate_all_risk_metrics(
    weights: pd.Series,
    r: pd.Series,
    Sigma: pd.DataFrame,
    returns: pd.Series,
    rf: float = 0.0,
    confidence_level: float = 0.95,
    horizon: int = 1
) -> Dict:
    """
    Calcule toutes les métriques de risque.
    """
    portfolio_return = weights.values @ r.values
    portfolio_vol = np.sqrt(weights.values @ Sigma.values @ weights.values)
    
    return {
        'portfolio_return': portfolio_return,
        'portfolio_volatility': portfolio_vol,
        'sharpe_ratio': (portfolio_return - rf) / portfolio_vol if portfolio_vol > 0 else 0,
        'var_parametric': calculate_var_parametric(
            portfolio_return, portfolio_vol, confidence_level, horizon
        ),
        'var_historical': calculate_var_historical(
            returns, confidence_level, horizon
        ),
        'cvar': calculate_cvar(returns, confidence_level, horizon),
        'var_monte_carlo': calculate_var_monte_carlo(
            portfolio_return, portfolio_vol, confidence_level, horizon
        ),
        'risk_contributions': calculate_risk_contributions(weights, Sigma),
        'drawdown': calculate_drawdown((1 + returns).cumprod())
    }

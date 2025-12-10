"""
PortfoliOptimiz - Module d'optimisation de portefeuille
Implémentation de la théorie de Markowitz et extensions
"""

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from typing import Dict, Optional, Tuple, List


def minimum_variance_portfolio(
    Sigma: pd.DataFrame,
    allow_short: bool = False
) -> Dict:
    """
    Calcule le portefeuille à variance minimale (MVP).
    
    π_MVP = Σ⁻¹·1 / (1ᵀ·Σ⁻¹·1)
    
    Parameters
    ----------
    Sigma : pd.DataFrame
        Matrice de covariance
    allow_short : bool
        Si True, autorise les positions courtes
    
    Returns
    -------
    dict
        Poids optimaux et caractéristiques du portefeuille
    """
    n = len(Sigma)
    Sigma_inv = np.linalg.inv(Sigma.values)
    ones = np.ones(n)
    
    if allow_short:
        # Solution analytique
        weights = Sigma_inv @ ones / (ones @ Sigma_inv @ ones)
    else:
        # Optimisation numérique avec contraintes
        def portfolio_variance(w):
            return w @ Sigma.values @ w
        
        constraints = [{'type': 'eq', 'fun': lambda w: np.sum(w) - 1}]
        bounds = [(0, 1) for _ in range(n)]
        x0 = np.ones(n) / n
        
        result = minimize(
            portfolio_variance,
            x0,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        weights = result.x
    
    # Caractéristiques du MVP
    sigma_mvp = np.sqrt(weights @ Sigma.values @ weights)
    
    return {
        'weights': pd.Series(weights, index=Sigma.columns),
        'variance': sigma_mvp ** 2,
        'volatility': sigma_mvp,
        'type': 'MVP'
    }


def target_return_portfolio(
    r: pd.Series,
    Sigma: pd.DataFrame,
    target_return: float,
    allow_short: bool = False
) -> Dict:
    """
    Calcule le portefeuille avec rendement cible à variance minimale.
    
    min π'Σπ  s.c.  π'r = R̲,  π'1 = 1
    
    Parameters
    ----------
    r : pd.Series
        Vecteur des rendements espérés
    Sigma : pd.DataFrame
        Matrice de covariance
    target_return : float
        Rendement cible (R̲)
    allow_short : bool
        Si True, autorise les positions courtes
    
    Returns
    -------
    dict
        Poids optimaux et caractéristiques
    """
    n = len(r)
    
    if allow_short:
        # Solution analytique via multiplicateurs de Lagrange
        Sigma_inv = np.linalg.inv(Sigma.values)
        ones = np.ones(n)
        r_vals = r.values
        
        A = ones @ Sigma_inv @ ones
        B = ones @ Sigma_inv @ r_vals
        C = r_vals @ Sigma_inv @ r_vals
        D = A * C - B ** 2
        
        lambda1 = (C - B * target_return) / D
        lambda2 = (A * target_return - B) / D
        
        weights = lambda1 * Sigma_inv @ ones + lambda2 * Sigma_inv @ r_vals
    else:
        # Optimisation numérique
        def portfolio_variance(w):
            return w @ Sigma.values @ w
        
        constraints = [
            {'type': 'eq', 'fun': lambda w: np.sum(w) - 1},
            {'type': 'eq', 'fun': lambda w: w @ r.values - target_return}
        ]
        bounds = [(0, 1) for _ in range(n)]
        x0 = np.ones(n) / n
        
        result = minimize(
            portfolio_variance,
            x0,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        weights = result.x
    
    portfolio_return = weights @ r.values
    portfolio_vol = np.sqrt(weights @ Sigma.values @ weights)
    
    return {
        'weights': pd.Series(weights, index=r.index),
        'expected_return': portfolio_return,
        'volatility': portfolio_vol,
        'variance': portfolio_vol ** 2,
        'target_return': target_return,
        'type': 'Target Return'
    }


def max_sharpe_portfolio(
    r: pd.Series,
    Sigma: pd.DataFrame,
    rf: float = 0.0,
    allow_short: bool = False
) -> Dict:
    """
    Calcule le portefeuille tangent (maximum Sharpe ratio).
    
    π_tan = Σ⁻¹(r - rf·1) / (1'Σ⁻¹(r - rf·1))
    
    Parameters
    ----------
    r : pd.Series
        Vecteur des rendements espérés
    Sigma : pd.DataFrame
        Matrice de covariance
    rf : float
        Taux sans risque
    allow_short : bool
        Si True, autorise les positions courtes
    
    Returns
    -------
    dict
        Poids optimaux et caractéristiques
    """
    n = len(r)
    excess_r = r.values - rf
    
    if allow_short:
        # Solution analytique
        Sigma_inv = np.linalg.inv(Sigma.values)
        ones = np.ones(n)
        
        weights = Sigma_inv @ excess_r / (ones @ Sigma_inv @ excess_r)
    else:
        # Optimisation numérique
        def neg_sharpe(w):
            port_return = w @ r.values
            port_vol = np.sqrt(w @ Sigma.values @ w)
            return -(port_return - rf) / port_vol if port_vol > 0 else 0
        
        constraints = [{'type': 'eq', 'fun': lambda w: np.sum(w) - 1}]
        bounds = [(0, 1) for _ in range(n)]
        x0 = np.ones(n) / n
        
        result = minimize(
            neg_sharpe,
            x0,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        weights = result.x
    
    portfolio_return = weights @ r.values
    portfolio_vol = np.sqrt(weights @ Sigma.values @ weights)
    sharpe = (portfolio_return - rf) / portfolio_vol if portfolio_vol > 0 else 0
    
    return {
        'weights': pd.Series(weights, index=r.index),
        'expected_return': portfolio_return,
        'volatility': portfolio_vol,
        'sharpe_ratio': sharpe,
        'risk_free_rate': rf,
        'type': 'Max Sharpe'
    }


def utility_portfolio(
    r: pd.Series,
    Sigma: pd.DataFrame,
    phi: float,
    allow_short: bool = False
) -> Dict:
    """
    Calcule le portefeuille optimal selon l'utilité quadratique.
    
    max U(π) = π'r - (φ/2)π'Σπ  s.c.  π'1 = 1
    
    π*(φ) = π_MVP + (1/φ)Σ⁻¹(r - r_MVP·1)
    
    Parameters
    ----------
    r : pd.Series
        Vecteur des rendements espérés
    Sigma : pd.DataFrame
        Matrice de covariance
    phi : float
        Coefficient d'aversion au risque
    allow_short : bool
        Si True, autorise les positions courtes
    
    Returns
    -------
    dict
        Poids optimaux et caractéristiques
    """
    n = len(r)
    
    if allow_short:
        # Solution analytique
        Sigma_inv = np.linalg.inv(Sigma.values)
        ones = np.ones(n)
        r_vals = r.values
        
        # Calcul du MVP
        pi_mvp = Sigma_inv @ ones / (ones @ Sigma_inv @ ones)
        r_mvp = pi_mvp @ r_vals
        
        # Portefeuille optimal
        weights = pi_mvp + (1 / phi) * Sigma_inv @ (r_vals - r_mvp * ones)
    else:
        # Optimisation numérique
        def neg_utility(w):
            port_return = w @ r.values
            port_var = w @ Sigma.values @ w
            return -(port_return - (phi / 2) * port_var)
        
        constraints = [{'type': 'eq', 'fun': lambda w: np.sum(w) - 1}]
        bounds = [(0, 1) for _ in range(n)]
        x0 = np.ones(n) / n
        
        result = minimize(
            neg_utility,
            x0,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        weights = result.x
    
    portfolio_return = weights @ r.values
    portfolio_vol = np.sqrt(weights @ Sigma.values @ weights)
    utility = portfolio_return - (phi / 2) * (portfolio_vol ** 2)
    
    return {
        'weights': pd.Series(weights, index=r.index),
        'expected_return': portfolio_return,
        'volatility': portfolio_vol,
        'utility': utility,
        'phi': phi,
        'type': f'Utility (φ={phi})'
    }


def efficient_frontier(
    r: pd.Series,
    Sigma: pd.DataFrame,
    n_points: int = 50,
    allow_short: bool = False,
    rf: Optional[float] = None
) -> pd.DataFrame:
    """
    Calcule la frontière efficiente.
    
    Parameters
    ----------
    r : pd.Series
        Vecteur des rendements espérés
    Sigma : pd.DataFrame
        Matrice de covariance
    n_points : int
        Nombre de points sur la frontière
    allow_short : bool
        Si True, autorise les positions courtes
    rf : float, optional
        Taux sans risque (pour calculer le Sharpe)
    
    Returns
    -------
    pd.DataFrame
        Points de la frontière efficiente
    """
    # MVP comme point de départ
    mvp = minimum_variance_portfolio(Sigma, allow_short)
    mvp_return = mvp['weights'].values @ r.values
    
    # Plage de rendements
    if allow_short:
        min_ret = mvp_return
        max_ret = r.max() * 1.5
    else:
        min_ret = mvp_return
        max_ret = r.max()
    
    target_returns = np.linspace(min_ret, max_ret, n_points)
    
    frontier_points = []
    
    for target_ret in target_returns:
        try:
            port = target_return_portfolio(r, Sigma, target_ret, allow_short)
            sharpe = (port['expected_return'] - (rf or 0)) / port['volatility'] if port['volatility'] > 0 else 0
            
            frontier_points.append({
                'return': port['expected_return'],
                'volatility': port['volatility'],
                'sharpe': sharpe
            })
        except Exception:
            continue
    
    return pd.DataFrame(frontier_points)


def equal_weight_portfolio(
    r: pd.Series,
    Sigma: pd.DataFrame
) -> Dict:
    """
    Calcule le portefeuille équipondéré.
    
    Parameters
    ----------
    r : pd.Series
        Vecteur des rendements espérés
    Sigma : pd.DataFrame
        Matrice de covariance
    
    Returns
    -------
    dict
        Caractéristiques du portefeuille équipondéré
    """
    n = len(r)
    weights = np.ones(n) / n
    
    portfolio_return = weights @ r.values
    portfolio_vol = np.sqrt(weights @ Sigma.values @ weights)
    
    return {
        'weights': pd.Series(weights, index=r.index),
        'expected_return': portfolio_return,
        'volatility': portfolio_vol,
        'type': 'Equal Weight'
    }


def risk_parity_portfolio(
    Sigma: pd.DataFrame,
    budget: Optional[np.ndarray] = None
) -> Dict:
    """
    Calcule le portefeuille Risk Parity.
    Chaque actif contribue également au risque total.
    
    Parameters
    ----------
    Sigma : pd.DataFrame
        Matrice de covariance
    budget : np.ndarray, optional
        Budget de risque (proportions des contributions)
    
    Returns
    -------
    dict
        Poids optimaux et caractéristiques
    """
    n = len(Sigma)
    
    if budget is None:
        budget = np.ones(n) / n
    
    def risk_budget_objective(w):
        portfolio_vol = np.sqrt(w @ Sigma.values @ w)
        marginal_contrib = Sigma.values @ w
        risk_contrib = w * marginal_contrib / portfolio_vol
        risk_budget_diff = risk_contrib - budget * portfolio_vol
        return np.sum(risk_budget_diff ** 2)
    
    constraints = [{'type': 'eq', 'fun': lambda w: np.sum(w) - 1}]
    bounds = [(0.01, 1) for _ in range(n)]  # Poids minimum pour éviter division par 0
    x0 = np.ones(n) / n
    
    result = minimize(
        risk_budget_objective,
        x0,
        method='SLSQP',
        bounds=bounds,
        constraints=constraints
    )
    
    weights = result.x
    portfolio_vol = np.sqrt(weights @ Sigma.values @ weights)
    
    # Contributions au risque
    marginal_contrib = Sigma.values @ weights
    risk_contrib = weights * marginal_contrib / portfolio_vol
    
    return {
        'weights': pd.Series(weights, index=Sigma.columns),
        'volatility': portfolio_vol,
        'risk_contributions': pd.Series(risk_contrib, index=Sigma.columns),
        'type': 'Risk Parity'
    }


def constrained_portfolio(
    r: pd.Series,
    Sigma: pd.DataFrame,
    target_return: Optional[float] = None,
    min_weights: Optional[Dict] = None,
    max_weights: Optional[Dict] = None,
    sector_constraints: Optional[List[Dict]] = None
) -> Dict:
    """
    Optimise un portefeuille avec contraintes personnalisées.
    
    Parameters
    ----------
    r : pd.Series
        Vecteur des rendements espérés
    Sigma : pd.DataFrame
        Matrice de covariance
    target_return : float, optional
        Rendement cible
    min_weights : dict, optional
        Poids minimaux par actif
    max_weights : dict, optional
        Poids maximaux par actif
    sector_constraints : list, optional
        Contraintes sectorielles [{assets: [], min: x, max: y}]
    
    Returns
    -------
    dict
        Poids optimaux et caractéristiques
    """
    n = len(r)
    
    def portfolio_variance(w):
        return w @ Sigma.values @ w
    
    # Contraintes de base
    constraints = [{'type': 'eq', 'fun': lambda w: np.sum(w) - 1}]
    
    # Contrainte de rendement
    if target_return is not None:
        constraints.append({
            'type': 'eq',
            'fun': lambda w: w @ r.values - target_return
        })
    
    # Bornes par actif
    bounds = []
    for i, asset in enumerate(r.index):
        lb = min_weights.get(asset, 0) if min_weights else 0
        ub = max_weights.get(asset, 1) if max_weights else 1
        bounds.append((lb, ub))
    
    # Contraintes sectorielles
    if sector_constraints:
        for constraint in sector_constraints:
            assets = constraint['assets']
            indices = [r.index.get_loc(a) for a in assets if a in r.index]
            
            if 'min' in constraint:
                constraints.append({
                    'type': 'ineq',
                    'fun': lambda w, idx=indices, val=constraint['min']: 
                           sum(w[i] for i in idx) - val
                })
            if 'max' in constraint:
                constraints.append({
                    'type': 'ineq',
                    'fun': lambda w, idx=indices, val=constraint['max']: 
                           val - sum(w[i] for i in idx)
                })
    
    x0 = np.ones(n) / n
    
    result = minimize(
        portfolio_variance,
        x0,
        method='SLSQP',
        bounds=bounds,
        constraints=constraints
    )
    
    weights = result.x
    portfolio_return = weights @ r.values
    portfolio_vol = np.sqrt(weights @ Sigma.values @ weights)
    
    return {
        'weights': pd.Series(weights, index=r.index),
        'expected_return': portfolio_return,
        'volatility': portfolio_vol,
        'success': result.success,
        'type': 'Constrained'
    }


def get_portfolio_analytics(
    weights: pd.Series,
    r: pd.Series,
    Sigma: pd.DataFrame,
    rf: float = 0.0
) -> Dict:
    """
    Calcule les métriques analytiques d'un portefeuille.
    
    Parameters
    ----------
    weights : pd.Series
        Poids du portefeuille
    r : pd.Series
        Vecteur des rendements espérés
    Sigma : pd.DataFrame
        Matrice de covariance
    rf : float
        Taux sans risque
    
    Returns
    -------
    dict
        Métriques du portefeuille
    """
    w = weights.values
    
    portfolio_return = w @ r.values
    portfolio_var = w @ Sigma.values @ w
    portfolio_vol = np.sqrt(portfolio_var)
    sharpe = (portfolio_return - rf) / portfolio_vol if portfolio_vol > 0 else 0
    
    # Contributions marginales au risque
    marginal_risk = Sigma.values @ w / portfolio_vol
    
    # Contributions absolues au risque
    risk_contrib = w * Sigma.values @ w / portfolio_vol
    
    return {
        'expected_return': portfolio_return,
        'variance': portfolio_var,
        'volatility': portfolio_vol,
        'sharpe_ratio': sharpe,
        'marginal_risk': pd.Series(marginal_risk, index=weights.index),
        'risk_contribution': pd.Series(risk_contrib, index=weights.index),
        'weights': weights
    }

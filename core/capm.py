"""
PortfoliOptimiz - Module CAPM
Modèle d'évaluation des actifs financiers
"""

import numpy as np
import pandas as pd
from typing import Dict, Tuple, Optional
from scipy import stats


def calculate_beta(
    returns: pd.Series,
    market_returns: pd.Series
) -> float:
    """
    Calcule le bêta d'un actif ou portefeuille.
    
    β = Cov(R_P, R_M) / Var(R_M)
    
    Parameters
    ----------
    returns : pd.Series
        Rendements de l'actif/portefeuille
    market_returns : pd.Series
        Rendements du marché (benchmark)
    
    Returns
    -------
    float
        Coefficient bêta
    """
    # Aligner les séries
    aligned = pd.concat([returns, market_returns], axis=1).dropna()
    if len(aligned) < 2:
        return np.nan
    
    cov_matrix = aligned.cov()
    return cov_matrix.iloc[0, 1] / cov_matrix.iloc[1, 1]


def calculate_alpha(
    returns: pd.Series,
    market_returns: pd.Series,
    rf: float = 0.0,
    annualize: bool = True,
    periods_per_year: int = 252
) -> float:
    """
    Calcule l'alpha de Jensen.
    
    α = R_P - [r_f + β(R_M - r_f)]
    
    Parameters
    ----------
    returns : pd.Series
        Rendements de l'actif/portefeuille
    market_returns : pd.Series
        Rendements du marché
    rf : float
        Taux sans risque (annualisé)
    annualize : bool
        Si True, annualise l'alpha
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    float
        Alpha de Jensen
    """
    # Convertir rf en périodique
    rf_periodic = rf / periods_per_year
    
    # Aligner les séries
    aligned = pd.concat([returns, market_returns], axis=1).dropna()
    if len(aligned) < 2:
        return np.nan
    
    port_returns = aligned.iloc[:, 0]
    mkt_returns = aligned.iloc[:, 1]
    
    beta = calculate_beta(port_returns, mkt_returns)
    
    # Excès de rendement
    excess_port = port_returns.mean() - rf_periodic
    excess_mkt = mkt_returns.mean() - rf_periodic
    
    # Alpha
    alpha = excess_port - beta * excess_mkt
    
    if annualize:
        alpha = alpha * periods_per_year
    
    return alpha


def capm_regression(
    returns: pd.Series,
    market_returns: pd.Series,
    rf: float = 0.0,
    periods_per_year: int = 252
) -> Dict:
    """
    Effectue une régression CAPM complète.
    
    R_P - r_f = α + β(R_M - r_f) + ε
    
    Parameters
    ----------
    returns : pd.Series
        Rendements de l'actif/portefeuille
    market_returns : pd.Series
        Rendements du marché
    rf : float
        Taux sans risque annualisé
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    dict
        Résultats de la régression (alpha, beta, R², etc.)
    """
    rf_periodic = rf / periods_per_year
    
    # Aligner les séries
    aligned = pd.concat([returns, market_returns], axis=1).dropna()
    
    # Excès de rendements
    excess_port = aligned.iloc[:, 0] - rf_periodic
    excess_mkt = aligned.iloc[:, 1] - rf_periodic
    
    # Régression linéaire
    slope, intercept, r_value, p_value, std_err = stats.linregress(excess_mkt, excess_port)
    
    # Calcul du R²
    r_squared = r_value ** 2
    
    # Volatilité des résidus
    predicted = intercept + slope * excess_mkt
    residuals = excess_port - predicted
    residual_vol = residuals.std() * np.sqrt(periods_per_year)
    
    return {
        'alpha': intercept * periods_per_year,  # Annualisé
        'alpha_periodic': intercept,
        'beta': slope,
        'r_squared': r_squared,
        'p_value': p_value,
        'std_error': std_err,
        'residual_volatility': residual_vol,
        'n_observations': len(aligned),
        'is_significant': p_value < 0.05
    }


def calculate_systematic_risk(
    beta: float,
    market_volatility: float
) -> float:
    """
    Calcule le risque systématique.
    
    σ_sys² = β² × σ_M²
    
    Parameters
    ----------
    beta : float
        Coefficient bêta
    market_volatility : float
        Volatilité du marché
    
    Returns
    -------
    float
        Risque systématique (variance)
    """
    return (beta ** 2) * (market_volatility ** 2)


def calculate_specific_risk(
    total_volatility: float,
    beta: float,
    market_volatility: float
) -> float:
    """
    Calcule le risque spécifique (idiosyncratique).
    
    σ_spec² = σ_P² - β²σ_M²
    
    Parameters
    ----------
    total_volatility : float
        Volatilité totale du portefeuille
    beta : float
        Coefficient bêta
    market_volatility : float
        Volatilité du marché
    
    Returns
    -------
    float
        Risque spécifique (variance)
    """
    systematic = calculate_systematic_risk(beta, market_volatility)
    total_var = total_volatility ** 2
    return max(total_var - systematic, 0)


def calculate_expected_return_capm(
    beta: float,
    rf: float,
    market_premium: float
) -> float:
    """
    Calcule le rendement espéré selon le CAPM.
    
    E(R_P) = r_f + β × (E(R_M) - r_f)
    
    Parameters
    ----------
    beta : float
        Coefficient bêta
    rf : float
        Taux sans risque
    market_premium : float
        Prime de risque du marché (E(R_M) - r_f)
    
    Returns
    -------
    float
        Rendement espéré
    """
    return rf + beta * market_premium


def calculate_portfolio_beta(
    weights: pd.Series,
    asset_betas: pd.Series
) -> float:
    """
    Calcule le bêta du portefeuille.
    
    β_P = Σ π_i × β_i
    
    Parameters
    ----------
    weights : pd.Series
        Poids des actifs
    asset_betas : pd.Series
        Bêtas individuels des actifs
    
    Returns
    -------
    float
        Bêta du portefeuille
    """
    # Aligner les indices
    common = weights.index.intersection(asset_betas.index)
    return (weights[common] * asset_betas[common]).sum()


def calculate_treynor_ratio(
    returns: pd.Series,
    market_returns: pd.Series,
    rf: float = 0.0,
    periods_per_year: int = 252
) -> float:
    """
    Calcule le ratio de Treynor.
    
    Treynor = (R_P - r_f) / β_P
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    market_returns : pd.Series
        Rendements du marché
    rf : float
        Taux sans risque
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    float
        Ratio de Treynor
    """
    beta = calculate_beta(returns, market_returns)
    
    if beta == 0 or np.isnan(beta):
        return np.nan
    
    annualized_return = (1 + returns.mean()) ** periods_per_year - 1
    
    return (annualized_return - rf) / beta


def calculate_security_market_line(
    rf: float,
    market_return: float,
    beta_range: Tuple[float, float] = (0, 2),
    n_points: int = 50
) -> pd.DataFrame:
    """
    Calcule les points de la Security Market Line (SML).
    
    E(R) = r_f + β × (E(R_M) - r_f)
    
    Parameters
    ----------
    rf : float
        Taux sans risque
    market_return : float
        Rendement espéré du marché
    beta_range : tuple
        Plage des bêtas à calculer
    n_points : int
        Nombre de points
    
    Returns
    -------
    pd.DataFrame
        Points de la SML
    """
    betas = np.linspace(beta_range[0], beta_range[1], n_points)
    market_premium = market_return - rf
    
    expected_returns = rf + betas * market_premium
    
    return pd.DataFrame({
        'beta': betas,
        'expected_return': expected_returns
    })


def calculate_capm_decomposition(
    returns: pd.Series,
    market_returns: pd.Series,
    rf: float = 0.0,
    periods_per_year: int = 252
) -> Dict:
    """
    Décompose la performance selon le CAPM.
    
    R_P = r_f + β(R_M - r_f) + α + ε
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    market_returns : pd.Series
        Rendements du marché
    rf : float
        Taux sans risque
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    dict
        Décomposition complète de la performance
    """
    # Régression CAPM
    regression = capm_regression(returns, market_returns, rf, periods_per_year)
    
    # Volatilités
    aligned = pd.concat([returns, market_returns], axis=1).dropna()
    port_vol = aligned.iloc[:, 0].std() * np.sqrt(periods_per_year)
    mkt_vol = aligned.iloc[:, 1].std() * np.sqrt(periods_per_year)
    
    # Décomposition du risque
    systematic_risk = calculate_systematic_risk(regression['beta'], mkt_vol)
    specific_risk = calculate_specific_risk(port_vol, regression['beta'], mkt_vol)
    
    # Rendements
    port_return = (1 + aligned.iloc[:, 0].mean()) ** periods_per_year - 1
    mkt_return = (1 + aligned.iloc[:, 1].mean()) ** periods_per_year - 1
    
    # Attribution de performance
    risk_free_contrib = rf
    market_contrib = regression['beta'] * (mkt_return - rf)
    alpha_contrib = regression['alpha']
    
    return {
        'alpha': regression['alpha'],
        'beta': regression['beta'],
        'r_squared': regression['r_squared'],
        'total_return': port_return,
        'total_volatility': port_vol,
        'systematic_risk': np.sqrt(systematic_risk),
        'specific_risk': np.sqrt(specific_risk),
        'systematic_risk_pct': systematic_risk / (port_vol ** 2) * 100,
        'specific_risk_pct': specific_risk / (port_vol ** 2) * 100,
        'risk_free_contribution': risk_free_contrib,
        'market_contribution': market_contrib,
        'alpha_contribution': alpha_contrib,
        'market_return': mkt_return,
        'market_volatility': mkt_vol
    }


def identify_mispriced_assets(
    returns: pd.DataFrame,
    market_returns: pd.Series,
    rf: float = 0.0,
    periods_per_year: int = 252,
    significance_level: float = 0.05
) -> pd.DataFrame:
    """
    Identifie les actifs mal valorisés selon le CAPM.
    
    Parameters
    ----------
    returns : pd.DataFrame
        Rendements des actifs
    market_returns : pd.Series
        Rendements du marché
    rf : float
        Taux sans risque
    periods_per_year : int
        Nombre de périodes par an
    significance_level : float
        Seuil de significativité
    
    Returns
    -------
    pd.DataFrame
        Analyse des actifs avec indication de valorisation
    """
    results = []
    
    for col in returns.columns:
        reg = capm_regression(returns[col], market_returns, rf, periods_per_year)
        
        # Déterminer si l'actif est sur/sous-évalué
        if reg['alpha'] > 0 and reg['p_value'] < significance_level:
            valuation = 'Sous-évalué ↑'
        elif reg['alpha'] < 0 and reg['p_value'] < significance_level:
            valuation = 'Sur-évalué ↓'
        else:
            valuation = 'Correctement valorisé ='
        
        results.append({
            'Asset': col,
            'Alpha': reg['alpha'],
            'Beta': reg['beta'],
            'R²': reg['r_squared'],
            'p-value': reg['p_value'],
            'Significant': reg['is_significant'],
            'Valuation': valuation
        })
    
    return pd.DataFrame(results)


def calculate_rolling_alpha_beta(
    returns: pd.Series,
    market_returns: pd.Series,
    window: int = 60,
    rf: float = 0.0,
    periods_per_year: int = 252
) -> Dict[str, pd.Series]:
    """
    Calcule l'alpha et le bêta roulants.
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    market_returns : pd.Series
        Rendements du marché
    window : int
        Fenêtre de calcul
    rf : float
        Taux sans risque
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    dict
        Alpha et bêta roulants
    """
    aligned = pd.concat([returns, market_returns], axis=1).dropna()
    aligned.columns = ['portfolio', 'market']
    
    rf_periodic = rf / periods_per_year
    
    rolling_alpha = []
    rolling_beta = []
    dates = []
    
    for i in range(window, len(aligned)):
        window_data = aligned.iloc[i-window:i]
        
        excess_port = window_data['portfolio'] - rf_periodic
        excess_mkt = window_data['market'] - rf_periodic
        
        slope, intercept, _, _, _ = stats.linregress(excess_mkt, excess_port)
        
        rolling_alpha.append(intercept * periods_per_year)
        rolling_beta.append(slope)
        dates.append(aligned.index[i])
    
    return {
        'alpha': pd.Series(rolling_alpha, index=dates),
        'beta': pd.Series(rolling_beta, index=dates)
    }


def calculate_beta_adjusted_return(
    returns: pd.Series,
    market_returns: pd.Series,
    target_beta: float = 1.0,
    rf: float = 0.0,
    periods_per_year: int = 252
) -> Dict:
    """
    Calcule le rendement ajusté au bêta.
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    market_returns : pd.Series
        Rendements du marché
    target_beta : float
        Bêta cible pour l'ajustement
    rf : float
        Taux sans risque
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    dict
        Rendement ajusté et détails
    """
    # Calcul du bêta actuel
    beta = calculate_beta(returns, market_returns)
    
    # Rendement annualisé
    port_return = (1 + returns.mean()) ** periods_per_year - 1
    mkt_return = (1 + market_returns.mean()) ** periods_per_year - 1
    
    # Rendement ajusté (ramené à un bêta cible)
    if beta != 0:
        beta_adj_return = rf + (port_return - rf) * (target_beta / beta)
    else:
        beta_adj_return = port_return
    
    return {
        'actual_beta': beta,
        'target_beta': target_beta,
        'actual_return': port_return,
        'beta_adjusted_return': beta_adj_return,
        'adjustment_factor': target_beta / beta if beta != 0 else 1.0
    }


def calculate_characteristic_line(
    returns: pd.Series,
    market_returns: pd.Series,
    rf: float = 0.0,
    periods_per_year: int = 252
) -> Dict:
    """
    Calcule la ligne caractéristique (SCL) du portefeuille.
    
    R_P - r_f = α + β(R_M - r_f)
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    market_returns : pd.Series
        Rendements du marché
    rf : float
        Taux sans risque
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    dict
        Paramètres de la ligne caractéristique et données pour traçage
    """
    rf_periodic = rf / periods_per_year
    
    aligned = pd.concat([returns, market_returns], axis=1).dropna()
    excess_port = aligned.iloc[:, 0] - rf_periodic
    excess_mkt = aligned.iloc[:, 1] - rf_periodic
    
    # Régression
    slope, intercept, r_value, _, _ = stats.linregress(excess_mkt, excess_port)
    
    # Points pour le graphique
    x_range = np.linspace(excess_mkt.min(), excess_mkt.max(), 100)
    y_line = intercept + slope * x_range
    
    return {
        'alpha': intercept * periods_per_year,
        'beta': slope,
        'r_squared': r_value ** 2,
        'scatter_x': excess_mkt.values,
        'scatter_y': excess_port.values,
        'line_x': x_range,
        'line_y': y_line,
        'dates': aligned.index
    }


def fama_french_three_factor(
    returns: pd.Series,
    market_returns: pd.Series,
    smb: pd.Series,
    hml: pd.Series,
    rf: float = 0.0,
    periods_per_year: int = 252
) -> Dict:
    """
    Régression Fama-French à 3 facteurs.
    
    R_P - r_f = α + β_M(R_M - r_f) + β_SMB × SMB + β_HML × HML + ε
    
    Parameters
    ----------
    returns : pd.Series
        Rendements du portefeuille
    market_returns : pd.Series
        Rendements du marché
    smb : pd.Series
        Facteur Small Minus Big
    hml : pd.Series
        Facteur High Minus Low
    rf : float
        Taux sans risque
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    dict
        Résultats de la régression
    """
    try:
        import statsmodels.api as sm
    except ImportError:
        return {'error': 'statsmodels non disponible'}
    
    rf_periodic = rf / periods_per_year
    
    # Aligner toutes les séries
    aligned = pd.concat([returns, market_returns, smb, hml], axis=1).dropna()
    aligned.columns = ['portfolio', 'market', 'smb', 'hml']
    
    # Variables
    y = aligned['portfolio'] - rf_periodic
    X = aligned[['market', 'smb', 'hml']] - rf_periodic
    X = sm.add_constant(X)
    
    # Régression
    model = sm.OLS(y, X).fit()
    
    return {
        'alpha': model.params['const'] * periods_per_year,
        'beta_market': model.params['market'],
        'beta_smb': model.params['smb'],
        'beta_hml': model.params['hml'],
        'r_squared': model.rsquared,
        'adj_r_squared': model.rsquared_adj,
        'p_values': {
            'alpha': model.pvalues['const'],
            'market': model.pvalues['market'],
            'smb': model.pvalues['smb'],
            'hml': model.pvalues['hml']
        },
        'std_errors': {
            'alpha': model.bse['const'],
            'market': model.bse['market'],
            'smb': model.bse['smb'],
            'hml': model.bse['hml']
        }
    }


def calculate_information_coefficient(
    predicted_returns: pd.Series,
    actual_returns: pd.Series
) -> float:
    """
    Calcule le coefficient d'information (IC).
    
    IC = Corrélation(prédictions, rendements réels)
    
    Parameters
    ----------
    predicted_returns : pd.Series
        Rendements prédits
    actual_returns : pd.Series
        Rendements réels
    
    Returns
    -------
    float
        Coefficient d'information
    """
    aligned = pd.concat([predicted_returns, actual_returns], axis=1).dropna()
    return aligned.corr().iloc[0, 1]


def calculate_fundamental_law(
    ic: float,
    breadth: int
) -> float:
    """
    Calcule le ratio d'information selon la Loi Fondamentale de la Gestion Active.
    
    IR = IC × √Breadth
    
    Parameters
    ----------
    ic : float
        Coefficient d'information
    breadth : int
        Nombre de paris indépendants
    
    Returns
    -------
    float
        Information Ratio attendu
    """
    return ic * np.sqrt(breadth)

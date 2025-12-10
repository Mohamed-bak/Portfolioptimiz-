"""
PortfoliOptimiz - Module de statistiques
Calcul de mu, Sigma, corrélations, moments et tests statistiques
"""

import pandas as pd
import numpy as np
from scipy import stats
from sklearn.covariance import LedoitWolf
from typing import Tuple, Dict, Optional


def calculate_mean_returns(
    returns: pd.DataFrame,
    annualize: bool = True,
    periods_per_year: int = 252
) -> pd.Series:
    """
    Calcule les rendements moyens (espérance).
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements
    annualize : bool
        Si True, annualise les rendements
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    pd.Series
        Vecteur des rendements moyens (r̂)
    """
    mean_returns = returns.mean()
    
    if annualize:
        mean_returns = (1 + mean_returns) ** periods_per_year - 1
    
    return mean_returns


def calculate_covariance_matrix(
    returns: pd.DataFrame,
    annualize: bool = True,
    periods_per_year: int = 252,
    method: str = 'sample'
) -> pd.DataFrame:
    """
    Calcule la matrice de covariance.
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements
    annualize : bool
        Si True, annualise la covariance
    periods_per_year : int
        Nombre de périodes par an
    method : str
        - 'sample': Covariance échantillonnale
        - 'ledoit_wolf': Estimateur shrinkage Ledoit-Wolf
    
    Returns
    -------
    pd.DataFrame
        Matrice de covariance (Σ̂)
    """
    if method == 'sample':
        cov_matrix = returns.cov()
    elif method == 'ledoit_wolf':
        lw = LedoitWolf().fit(returns)
        cov_matrix = pd.DataFrame(
            lw.covariance_,
            index=returns.columns,
            columns=returns.columns
        )
    else:
        raise ValueError(f"Méthode inconnue: {method}")
    
    if annualize:
        cov_matrix = cov_matrix * periods_per_year
    
    return cov_matrix


def calculate_correlation_matrix(returns: pd.DataFrame) -> pd.DataFrame:
    """
    Calcule la matrice de corrélation.
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements
    
    Returns
    -------
    pd.DataFrame
        Matrice de corrélation (ρ)
    """
    return returns.corr()


def calculate_volatility(
    returns: pd.DataFrame,
    annualize: bool = True,
    periods_per_year: int = 252
) -> pd.Series:
    """
    Calcule la volatilité (écart-type) de chaque actif.
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements
    annualize : bool
        Si True, annualise la volatilité
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    pd.Series
        Vecteur des volatilités
    """
    volatility = returns.std()
    
    if annualize:
        volatility = volatility * np.sqrt(periods_per_year)
    
    return volatility


def calculate_skewness(returns: pd.DataFrame) -> pd.Series:
    """
    Calcule le coefficient d'asymétrie (skewness) de chaque actif.
    
    S = E[(X - μ)³] / σ³
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements
    
    Returns
    -------
    pd.Series
        Vecteur des skewness
    """
    return returns.skew()


def calculate_kurtosis(returns: pd.DataFrame, excess: bool = True) -> pd.Series:
    """
    Calcule le coefficient d'aplatissement (kurtosis) de chaque actif.
    
    K = E[(X - μ)⁴] / σ⁴
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements
    excess : bool
        Si True, retourne l'excès de kurtosis (K - 3)
    
    Returns
    -------
    pd.Series
        Vecteur des kurtosis
    """
    if excess:
        return returns.kurtosis()  # pandas retourne l'excès de kurtosis par défaut
    else:
        return returns.kurtosis() + 3


def jarque_bera_test(returns: pd.DataFrame) -> pd.DataFrame:
    """
    Effectue le test de Jarque-Bera pour la normalité.
    
    JB = (n/6) * (S² + (K-3)²/4)
    
    Sous H0 (normalité), JB ~ χ²(2)
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements
    
    Returns
    -------
    pd.DataFrame
        Résultats du test avec statistique JB, p-value et verdict
    """
    results = []
    
    for col in returns.columns:
        data = returns[col].dropna()
        n = len(data)
        skew = data.skew()
        kurt = data.kurtosis()  # Excès de kurtosis
        
        # Statistique JB
        jb_stat = (n / 6) * (skew**2 + (kurt**2) / 4)
        
        # p-value (distribution chi-carré à 2 degrés de liberté)
        p_value = 1 - stats.chi2.cdf(jb_stat, df=2)
        
        # Verdict
        if p_value >= 0.05:
            verdict = "✅ Normal"
        else:
            verdict = "⚠️ Non-normal"
        
        results.append({
            'Actif': col,
            'n': n,
            'Moyenne': data.mean(),
            'Vol': data.std(),
            'Skewness': skew,
            'Kurtosis': kurt,
            'JB': jb_stat,
            'p-value': p_value,
            'Verdict': verdict
        })
    
    return pd.DataFrame(results)


def shapiro_wilk_test(returns: pd.DataFrame) -> pd.DataFrame:
    """
    Effectue le test de Shapiro-Wilk pour la normalité.
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements
    
    Returns
    -------
    pd.DataFrame
        Résultats du test
    """
    results = []
    
    for col in returns.columns:
        data = returns[col].dropna()
        
        # Limite à 5000 observations pour Shapiro-Wilk
        if len(data) > 5000:
            data = data.sample(5000, random_state=42)
        
        stat, p_value = stats.shapiro(data)
        
        verdict = "✅ Normal" if p_value >= 0.05 else "⚠️ Non-normal"
        
        results.append({
            'Actif': col,
            'Statistique W': stat,
            'p-value': p_value,
            'Verdict': verdict
        })
    
    return pd.DataFrame(results)


def calculate_descriptive_stats(
    returns: pd.DataFrame,
    annualize: bool = True,
    periods_per_year: int = 252
) -> pd.DataFrame:
    """
    Calcule les statistiques descriptives complètes.
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements
    annualize : bool
        Si True, annualise moyenne et volatilité
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    pd.DataFrame
        Tableau des statistiques descriptives
    """
    stats_dict = {
        'Observations': returns.count(),
        'Moyenne': calculate_mean_returns(returns, annualize, periods_per_year),
        'Volatilité': calculate_volatility(returns, annualize, periods_per_year),
        'Min': returns.min(),
        'Max': returns.max(),
        'Skewness': calculate_skewness(returns),
        'Kurtosis': calculate_kurtosis(returns),
        'Médiane': returns.median()
    }
    
    return pd.DataFrame(stats_dict).T


def estimate_parameters(
    returns: pd.DataFrame,
    annualize: bool = True,
    periods_per_year: int = 252,
    cov_method: str = 'sample'
) -> Dict:
    """
    Estime tous les paramètres nécessaires à l'optimisation.
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements
    annualize : bool
        Si True, annualise les paramètres
    periods_per_year : int
        Nombre de périodes par an
    cov_method : str
        Méthode pour la matrice de covariance
    
    Returns
    -------
    dict
        Dictionnaire contenant:
        - 'r': vecteur des rendements moyens
        - 'Sigma': matrice de covariance
        - 'rho': matrice de corrélation
        - 'volatility': vecteur des volatilités
        - 'stats': statistiques descriptives
        - 'normality': test de normalité
    """
    r = calculate_mean_returns(returns, annualize, periods_per_year)
    Sigma = calculate_covariance_matrix(returns, annualize, periods_per_year, cov_method)
    rho = calculate_correlation_matrix(returns)
    vol = calculate_volatility(returns, annualize, periods_per_year)
    stats_df = calculate_descriptive_stats(returns, annualize, periods_per_year)
    normality = jarque_bera_test(returns)
    
    return {
        'r': r,
        'Sigma': Sigma,
        'rho': rho,
        'volatility': vol,
        'stats': stats_df,
        'normality': normality,
        'n_assets': len(returns.columns),
        'n_observations': len(returns),
        'annualized': annualize,
        'periods_per_year': periods_per_year
    }


def calculate_rolling_statistics(
    returns: pd.DataFrame,
    window: int = 60,
    annualize: bool = True,
    periods_per_year: int = 252
) -> Dict[str, pd.DataFrame]:
    """
    Calcule les statistiques roulantes.
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements
    window : int
        Taille de la fenêtre roulante
    annualize : bool
        Si True, annualise les résultats
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    dict
        Dictionnaire avec statistiques roulantes
    """
    rolling_mean = returns.rolling(window=window).mean()
    rolling_std = returns.rolling(window=window).std()
    rolling_corr = returns.rolling(window=window).corr()
    
    if annualize:
        rolling_mean = (1 + rolling_mean) ** periods_per_year - 1
        rolling_std = rolling_std * np.sqrt(periods_per_year)
    
    return {
        'mean': rolling_mean,
        'volatility': rolling_std,
        'correlation': rolling_corr
    }


def check_stationarity(returns: pd.Series) -> Dict:
    """
    Vérifie la stationnarité d'une série via le test ADF.
    
    Parameters
    ----------
    returns : pd.Series
        Série des rendements
    
    Returns
    -------
    dict
        Résultats du test ADF
    """
    from statsmodels.tsa.stattools import adfuller
    
    result = adfuller(returns.dropna())
    
    return {
        'statistic': result[0],
        'p_value': result[1],
        'n_lags': result[2],
        'n_obs': result[3],
        'critical_values': result[4],
        'is_stationary': result[1] < 0.05
    }


def calculate_information_ratio(
    returns: pd.Series,
    benchmark_returns: pd.Series,
    periods_per_year: int = 252
) -> float:
    """
    Calcule le ratio d'information.
    
    IR = (Rp - Rb) / TE
    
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
        Ratio d'information annualisé
    """
    excess_returns = returns - benchmark_returns
    tracking_error = excess_returns.std() * np.sqrt(periods_per_year)
    mean_excess = excess_returns.mean() * periods_per_year
    
    return mean_excess / tracking_error if tracking_error > 0 else 0

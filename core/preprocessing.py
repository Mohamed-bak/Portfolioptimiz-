"""
PortfoliOptimiz - Module de prétraitement des données
Nettoyage, transformation et calcul des rendements
"""

import pandas as pd
import numpy as np
from typing import Tuple, Optional, Literal


def handle_missing_data(
    prices: pd.DataFrame,
    method: Literal['drop', 'ffill', 'bfill', 'interpolate'] = 'ffill'
) -> Tuple[pd.DataFrame, dict]:
    """
    Gère les données manquantes dans le DataFrame de prix.
    
    Parameters
    ----------
    prices : pd.DataFrame
        DataFrame des prix avec potentielles valeurs manquantes
    method : str
        Méthode de traitement:
        - 'drop': Supprime les lignes avec valeurs manquantes
        - 'ffill': Forward fill (propagation avant)
        - 'bfill': Backward fill (propagation arrière)
        - 'interpolate': Interpolation linéaire
    
    Returns
    -------
    pd.DataFrame
        DataFrame nettoyé
    dict
        Rapport de nettoyage
    """
    initial_missing = prices.isna().sum().sum()
    initial_rows = len(prices)
    
    if method == 'drop':
        cleaned = prices.dropna()
    elif method == 'ffill':
        cleaned = prices.ffill().bfill()  # ffill puis bfill pour les premières valeurs
    elif method == 'bfill':
        cleaned = prices.bfill().ffill()
    elif method == 'interpolate':
        cleaned = prices.interpolate(method='linear').ffill().bfill()
    else:
        raise ValueError(f"Méthode inconnue: {method}")
    
    report = {
        'method': method,
        'initial_missing': initial_missing,
        'final_missing': cleaned.isna().sum().sum(),
        'rows_before': initial_rows,
        'rows_after': len(cleaned),
        'rows_removed': initial_rows - len(cleaned)
    }
    
    return cleaned, report


def calculate_returns(
    prices: pd.DataFrame,
    method: Literal['simple', 'log'] = 'simple',
    frequency: Optional[str] = None
) -> pd.DataFrame:
    """
    Calcule les rendements à partir des prix.
    
    Parameters
    ----------
    prices : pd.DataFrame
        DataFrame des prix
    method : str
        - 'simple': Rendements arithmétiques (P_t - P_{t-1}) / P_{t-1}
        - 'log': Rendements logarithmiques ln(P_t / P_{t-1})
    frequency : str, optional
        Fréquence de rééchantillonnage ('W' pour hebdomadaire, 'M' pour mensuel)
    
    Returns
    -------
    pd.DataFrame
        DataFrame des rendements
    """
    # Rééchantillonnage si demandé
    if frequency:
        prices = prices.resample(frequency).last()
    
    if method == 'simple':
        returns = prices.pct_change()
    elif method == 'log':
        returns = np.log(prices / prices.shift(1))
    else:
        raise ValueError(f"Méthode de rendement inconnue: {method}")
    
    # Supprimer la première ligne (NaN)
    returns = returns.dropna()
    
    return returns


def resample_data(
    data: pd.DataFrame,
    frequency: Literal['D', 'W', 'M', 'Q', 'Y'] = 'M',
    agg_method: str = 'last'
) -> pd.DataFrame:
    """
    Rééchantillonne les données à une fréquence différente.
    
    Parameters
    ----------
    data : pd.DataFrame
        DataFrame avec index temporel
    frequency : str
        Fréquence cible ('D', 'W', 'M', 'Q', 'Y')
    agg_method : str
        Méthode d'agrégation ('last', 'first', 'mean', 'sum')
    
    Returns
    -------
    pd.DataFrame
        DataFrame rééchantillonné
    """
    if agg_method == 'last':
        return data.resample(frequency).last()
    elif agg_method == 'first':
        return data.resample(frequency).first()
    elif agg_method == 'mean':
        return data.resample(frequency).mean()
    elif agg_method == 'sum':
        return data.resample(frequency).sum()
    else:
        raise ValueError(f"Méthode d'agrégation inconnue: {agg_method}")


def normalize_prices(prices: pd.DataFrame, base: float = 100.0) -> pd.DataFrame:
    """
    Normalise les prix à une base commune.
    
    Parameters
    ----------
    prices : pd.DataFrame
        DataFrame des prix bruts
    base : float
        Valeur de base pour la normalisation (défaut: 100)
    
    Returns
    -------
    pd.DataFrame
        Prix normalisés (base 100 au début)
    """
    return prices / prices.iloc[0] * base


def winsorize_returns(
    returns: pd.DataFrame,
    lower_percentile: float = 0.01,
    upper_percentile: float = 0.99
) -> pd.DataFrame:
    """
    Winsorise les rendements pour limiter l'impact des valeurs extrêmes.
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements
    lower_percentile : float
        Percentile inférieur (défaut: 1%)
    upper_percentile : float
        Percentile supérieur (défaut: 99%)
    
    Returns
    -------
    pd.DataFrame
        Rendements winsorisés
    """
    winsorized = returns.copy()
    
    for col in returns.columns:
        lower = returns[col].quantile(lower_percentile)
        upper = returns[col].quantile(upper_percentile)
        winsorized[col] = returns[col].clip(lower=lower, upper=upper)
    
    return winsorized


def detect_outliers(
    returns: pd.DataFrame,
    method: Literal['zscore', 'iqr', 'mad'] = 'zscore',
    threshold: float = 3.0
) -> pd.DataFrame:
    """
    Détecte les valeurs aberrantes dans les rendements.
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements
    method : str
        - 'zscore': Z-score (nombre d'écarts-types)
        - 'iqr': Méthode de l'intervalle interquartile
        - 'mad': Median Absolute Deviation
    threshold : float
        Seuil de détection
    
    Returns
    -------
    pd.DataFrame
        DataFrame booléen indiquant les outliers
    """
    outliers = pd.DataFrame(index=returns.index, columns=returns.columns)
    
    for col in returns.columns:
        if method == 'zscore':
            mean = returns[col].mean()
            std = returns[col].std()
            z_scores = np.abs((returns[col] - mean) / std)
            outliers[col] = z_scores > threshold
            
        elif method == 'iqr':
            Q1 = returns[col].quantile(0.25)
            Q3 = returns[col].quantile(0.75)
            IQR = Q3 - Q1
            lower = Q1 - threshold * IQR
            upper = Q3 + threshold * IQR
            outliers[col] = (returns[col] < lower) | (returns[col] > upper)
            
        elif method == 'mad':
            median = returns[col].median()
            mad = np.median(np.abs(returns[col] - median))
            modified_z = 0.6745 * (returns[col] - median) / mad
            outliers[col] = np.abs(modified_z) > threshold
    
    return outliers.astype(bool)


def align_data(
    *dataframes: pd.DataFrame,
    method: Literal['inner', 'outer'] = 'inner'
) -> Tuple[pd.DataFrame, ...]:
    """
    Aligne plusieurs DataFrames sur un index commun.
    
    Parameters
    ----------
    *dataframes : pd.DataFrame
        DataFrames à aligner
    method : str
        - 'inner': Garde uniquement les dates communes
        - 'outer': Garde toutes les dates (avec NaN)
    
    Returns
    -------
    Tuple[pd.DataFrame, ...]
        Tuple de DataFrames alignés
    """
    if method == 'inner':
        common_index = dataframes[0].index
        for df in dataframes[1:]:
            common_index = common_index.intersection(df.index)
        return tuple(df.loc[common_index] for df in dataframes)
    else:
        combined_index = dataframes[0].index
        for df in dataframes[1:]:
            combined_index = combined_index.union(df.index)
        return tuple(df.reindex(combined_index) for df in dataframes)


def filter_date_range(
    data: pd.DataFrame,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> pd.DataFrame:
    """
    Filtre les données sur une plage de dates.
    
    Parameters
    ----------
    data : pd.DataFrame
        DataFrame avec index temporel
    start_date : str, optional
        Date de début (format 'YYYY-MM-DD')
    end_date : str, optional
        Date de fin (format 'YYYY-MM-DD')
    
    Returns
    -------
    pd.DataFrame
        DataFrame filtré
    """
    filtered = data.copy()
    
    if start_date:
        filtered = filtered[filtered.index >= pd.to_datetime(start_date)]
    if end_date:
        filtered = filtered[filtered.index <= pd.to_datetime(end_date)]
    
    return filtered


def prepare_data_for_optimization(
    prices: pd.DataFrame,
    return_method: str = 'simple',
    missing_method: str = 'ffill',
    frequency: Optional[str] = None
) -> Tuple[pd.DataFrame, pd.DataFrame, dict]:
    """
    Pipeline complet de préparation des données pour l'optimisation.
    
    Parameters
    ----------
    prices : pd.DataFrame
        DataFrame des prix bruts
    return_method : str
        Méthode de calcul des rendements ('simple' ou 'log')
    missing_method : str
        Méthode de gestion des données manquantes
    frequency : str, optional
        Fréquence de rééchantillonnage
    
    Returns
    -------
    pd.DataFrame
        Prix nettoyés
    pd.DataFrame
        Rendements calculés
    dict
        Rapport de prétraitement
    """
    # Étape 1: Gestion des données manquantes
    cleaned_prices, missing_report = handle_missing_data(prices, method=missing_method)
    
    # Étape 2: Calcul des rendements
    returns = calculate_returns(cleaned_prices, method=return_method, frequency=frequency)
    
    # Rapport complet
    report = {
        'missing_data': missing_report,
        'return_method': return_method,
        'frequency': frequency or 'original',
        'n_observations': len(returns),
        'n_assets': len(returns.columns),
        'date_range': {
            'start': str(returns.index.min().date()),
            'end': str(returns.index.max().date())
        },
        'assets': list(returns.columns)
    }
    
    return cleaned_prices, returns, report


def calculate_cumulative_returns(returns: pd.DataFrame) -> pd.DataFrame:
    """
    Calcule les rendements cumulés à partir des rendements périodiques.
    
    Parameters
    ----------
    returns : pd.DataFrame
        DataFrame des rendements périodiques
    
    Returns
    -------
    pd.DataFrame
        Rendements cumulés (wealth index)
    """
    return (1 + returns).cumprod()


def annualize_returns(returns: pd.Series, periods_per_year: int = 252) -> float:
    """
    Annualise les rendements moyens.
    
    Parameters
    ----------
    returns : pd.Series
        Série des rendements
    periods_per_year : int
        Nombre de périodes par an (252 pour journalier, 52 pour hebdo, 12 pour mensuel)
    
    Returns
    -------
    float
        Rendement annualisé
    """
    mean_return = returns.mean()
    return (1 + mean_return) ** periods_per_year - 1


def annualize_volatility(returns: pd.Series, periods_per_year: int = 252) -> float:
    """
    Annualise la volatilité.
    
    Parameters
    ----------
    returns : pd.Series
        Série des rendements
    periods_per_year : int
        Nombre de périodes par an
    
    Returns
    -------
    float
        Volatilité annualisée
    """
    return returns.std() * np.sqrt(periods_per_year)

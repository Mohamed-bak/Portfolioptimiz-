"""
PortfoliOptimiz - Module de chargement des données
Importation des données via Yahoo Finance, fichiers CSV ou exemples intégrés
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
from pathlib import Path
import warnings

warnings.filterwarnings('ignore')


def load_from_yfinance(tickers, start_date, end_date, interval='1d'):
    """
    Télécharge les données de prix depuis Yahoo Finance.
    
    Parameters
    ----------
    tickers : list
        Liste des symboles boursiers (ex: ['AAPL', 'GOOGL', 'MSFT'])
    start_date : str ou datetime
        Date de début au format 'YYYY-MM-DD'
    end_date : str ou datetime
        Date de fin au format 'YYYY-MM-DD'
    interval : str
        Fréquence des données ('1d', '1wk', '1mo')
    
    Returns
    -------
    pd.DataFrame
        DataFrame des prix ajustés de clôture
    dict
        Métadonnées du téléchargement
    """
    try:
        data = yf.download(
            tickers=tickers,
            start=start_date,
            end=end_date,
            interval=interval,
            progress=False,
            auto_adjust=True
        )
        
        # Extraire les prix de clôture
        if len(tickers) == 1:
            prices = data['Close'].to_frame(name=tickers[0])
        else:
            prices = data['Close']
        
        # Métadonnées
        metadata = {
            'source': 'Yahoo Finance',
            'tickers': tickers,
            'start_date': str(start_date),
            'end_date': str(end_date),
            'interval': interval,
            'n_observations': len(prices),
            'n_assets': len(tickers),
            'missing_data_pct': prices.isna().sum().sum() / prices.size * 100
        }
        
        return prices, metadata
        
    except Exception as e:
        raise ValueError(f"Erreur lors du téléchargement: {str(e)}")


def load_from_csv(file_path, date_column=None, price_columns=None):
    """
    Charge les données depuis un fichier CSV.
    
    Parameters
    ----------
    file_path : str ou Path
        Chemin vers le fichier CSV
    date_column : str, optional
        Nom de la colonne de dates
    price_columns : list, optional
        Liste des colonnes de prix à utiliser
    
    Returns
    -------
    pd.DataFrame
        DataFrame des prix
    dict
        Métadonnées du chargement
    """
    try:
        df = pd.read_csv(file_path)
        
        # Détection automatique de la colonne de dates
        if date_column is None:
            date_cols = [col for col in df.columns if 'date' in col.lower()]
            if date_cols:
                date_column = date_cols[0]
            else:
                date_column = df.columns[0]
        
        # Conversion en datetime et définition comme index
        df[date_column] = pd.to_datetime(df[date_column])
        df.set_index(date_column, inplace=True)
        df.sort_index(inplace=True)
        
        # Sélection des colonnes de prix
        if price_columns:
            df = df[price_columns]
        else:
            # Garder uniquement les colonnes numériques
            df = df.select_dtypes(include=[np.number])
        
        # Métadonnées
        metadata = {
            'source': 'CSV File',
            'file_path': str(file_path),
            'tickers': list(df.columns),
            'start_date': str(df.index.min().date()),
            'end_date': str(df.index.max().date()),
            'n_observations': len(df),
            'n_assets': len(df.columns),
            'missing_data_pct': df.isna().sum().sum() / df.size * 100
        }
        
        return df, metadata
        
    except Exception as e:
        raise ValueError(f"Erreur lors du chargement CSV: {str(e)}")


def load_from_uploaded_file(uploaded_file, date_column=None):
    """
    Charge les données depuis un fichier uploadé via Streamlit.
    
    Parameters
    ----------
    uploaded_file : UploadedFile
        Fichier uploadé via st.file_uploader
    date_column : str, optional
        Nom de la colonne de dates
    
    Returns
    -------
    pd.DataFrame
        DataFrame des prix
    dict
        Métadonnées
    """
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(uploaded_file)
        else:
            raise ValueError("Format de fichier non supporté. Utilisez CSV ou Excel.")
        
        # Détection de la colonne de dates
        if date_column is None:
            date_cols = [col for col in df.columns if 'date' in col.lower()]
            if date_cols:
                date_column = date_cols[0]
            else:
                date_column = df.columns[0]
        
        df[date_column] = pd.to_datetime(df[date_column])
        df.set_index(date_column, inplace=True)
        df.sort_index(inplace=True)
        df = df.select_dtypes(include=[np.number])
        
        metadata = {
            'source': 'Uploaded File',
            'file_name': uploaded_file.name,
            'tickers': list(df.columns),
            'start_date': str(df.index.min().date()),
            'end_date': str(df.index.max().date()),
            'n_observations': len(df),
            'n_assets': len(df.columns),
            'missing_data_pct': df.isna().sum().sum() / df.size * 100
        }
        
        return df, metadata
        
    except Exception as e:
        raise ValueError(f"Erreur lors du chargement: {str(e)}")


def load_example_data(example_name='default'):
    """
    Charge un jeu de données d'exemple.
    
    Parameters
    ----------
    example_name : str
        Nom de l'exemple ('default', 'tech', 'diversified')
    
    Returns
    -------
    pd.DataFrame
        DataFrame des prix
    dict
        Métadonnées
    """
    # Définition des exemples disponibles
    examples = {
        'default': {
            'tickers': ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'META'],
            'description': 'Portefeuille FAANG'
        },
        'tech': {
            'tickers': ['AAPL', 'MSFT', 'NVDA', 'AMD', 'INTC'],
            'description': 'Portefeuille Technologie'
        },
        'diversified': {
            'tickers': ['SPY', 'TLT', 'GLD', 'VNQ', 'EEM'],
            'description': 'Portefeuille Diversifié Multi-Asset'
        },
        'european': {
            'tickers': ['SAP.DE', 'ASML.AS', 'MC.PA', 'SIE.DE', 'OR.PA'],
            'description': 'Portefeuille Européen'
        }
    }
    
    if example_name not in examples:
        example_name = 'default'
    
    example = examples[example_name]
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365*3)  # 3 ans d'historique
    
    prices, metadata = load_from_yfinance(
        tickers=example['tickers'],
        start_date=start_date,
        end_date=end_date
    )
    
    metadata['example_name'] = example_name
    metadata['description'] = example['description']
    
    return prices, metadata


def load_benchmark(ticker='SPY', start_date=None, end_date=None):
    """
    Charge les données d'un benchmark.
    
    Parameters
    ----------
    ticker : str
        Symbole du benchmark (défaut: 'SPY' pour S&P 500)
    start_date : str ou datetime
        Date de début
    end_date : str ou datetime
        Date de fin
    
    Returns
    -------
    pd.Series
        Série des prix du benchmark
    """
    if start_date is None:
        start_date = datetime.now() - timedelta(days=365*3)
    if end_date is None:
        end_date = datetime.now()
    
    data = yf.download(
        tickers=ticker,
        start=start_date,
        end=end_date,
        progress=False,
        auto_adjust=True
    )
    
    return data['Close']


def generate_sample_csv(output_path, n_assets=5, n_observations=252):
    """
    Génère un fichier CSV d'exemple avec des données simulées.
    
    Parameters
    ----------
    output_path : str ou Path
        Chemin de sortie pour le fichier CSV
    n_assets : int
        Nombre d'actifs à simuler
    n_observations : int
        Nombre d'observations (jours)
    
    Returns
    -------
    str
        Chemin du fichier créé
    """
    np.random.seed(42)
    
    # Paramètres de simulation
    asset_names = [f'Asset_{i+1}' for i in range(n_assets)]
    dates = pd.date_range(
        end=datetime.now(),
        periods=n_observations,
        freq='B'  # Business days
    )
    
    # Simulation de prix avec marche aléatoire
    initial_prices = np.random.uniform(50, 200, n_assets)
    returns = np.random.normal(0.0003, 0.015, (n_observations, n_assets))
    
    prices = np.zeros((n_observations, n_assets))
    prices[0] = initial_prices
    
    for t in range(1, n_observations):
        prices[t] = prices[t-1] * (1 + returns[t])
    
    df = pd.DataFrame(prices, index=dates, columns=asset_names)
    df.index.name = 'Date'
    df.to_csv(output_path)
    
    return str(output_path)


def validate_data(prices):
    """
    Valide les données de prix chargées.
    
    Parameters
    ----------
    prices : pd.DataFrame
        DataFrame des prix
    
    Returns
    -------
    dict
        Résultats de validation avec warnings et erreurs
    """
    validation = {
        'is_valid': True,
        'warnings': [],
        'errors': [],
        'summary': {}
    }
    
    # Vérification du type
    if not isinstance(prices, pd.DataFrame):
        validation['errors'].append("Les données doivent être un DataFrame pandas.")
        validation['is_valid'] = False
        return validation
    
    # Vérification des colonnes
    if prices.empty:
        validation['errors'].append("Le DataFrame est vide.")
        validation['is_valid'] = False
        return validation
    
    # Vérification de l'index temporel
    if not isinstance(prices.index, pd.DatetimeIndex):
        validation['warnings'].append("L'index n'est pas de type DatetimeIndex.")
    
    # Données manquantes
    missing_pct = prices.isna().sum() / len(prices) * 100
    for col in prices.columns:
        if missing_pct[col] > 0:
            if missing_pct[col] > 20:
                validation['errors'].append(
                    f"{col}: {missing_pct[col]:.1f}% de données manquantes (>20%)."
                )
                validation['is_valid'] = False
            else:
                validation['warnings'].append(
                    f"{col}: {missing_pct[col]:.1f}% de données manquantes."
                )
    
    # Valeurs négatives ou nulles
    for col in prices.columns:
        if (prices[col] <= 0).any():
            validation['warnings'].append(
                f"{col}: contient des valeurs négatives ou nulles."
            )
    
    # Résumé
    validation['summary'] = {
        'n_observations': len(prices),
        'n_assets': len(prices.columns),
        'date_range': f"{prices.index.min().date()} à {prices.index.max().date()}",
        'total_missing_pct': prices.isna().sum().sum() / prices.size * 100
    }
    
    return validation


def get_available_examples():
    """Retourne la liste des exemples disponibles."""
    return {
        'default': 'Portefeuille FAANG (AAPL, GOOGL, MSFT, AMZN, META)',
        'tech': 'Portefeuille Technologie (AAPL, MSFT, NVDA, AMD, INTC)',
        'diversified': 'Portefeuille Diversifié Multi-Asset (SPY, TLT, GLD, VNQ, EEM)',
        'european': 'Portefeuille Européen (SAP, ASML, LVMH, Siemens, L\'Oréal)'
    }

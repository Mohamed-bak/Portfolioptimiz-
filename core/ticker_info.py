"""
PortfoliOptimiz - Module d'informations sur les tickers
Récupération des informations des entreprises via yfinance
"""

import pandas as pd

# Dictionnaire de correspondance ticker -> informations
TICKER_INFO = {
    # Technologie
    'AAPL': {'name': 'Apple Inc.', 'sector': 'Technologie / Électronique'},
    'MSFT': {'name': 'Microsoft Corporation', 'sector': 'Technologie / Logiciels'},
    'GOOGL': {'name': 'Alphabet Inc. (Google)', 'sector': 'Technologie / Services Internet'},
    'GOOG': {'name': 'Alphabet Inc. (Google)', 'sector': 'Technologie / Services Internet'},
    'AMZN': {'name': 'Amazon.com Inc.', 'sector': 'E-commerce / Cloud'},
    'META': {'name': 'Meta Platforms Inc.', 'sector': 'Technologie / Réseaux sociaux'},
    'NVDA': {'name': 'NVIDIA Corporation', 'sector': 'Technologie / Semi-conducteurs'},
    'TSLA': {'name': 'Tesla Inc.', 'sector': 'Automobile / Énergie'},
    'ORCL': {'name': 'Oracle Corporation', 'sector': 'Technologie / Logiciels'},
    'IBM': {'name': 'IBM Corporation', 'sector': 'Technologie / Services IT'},
    'INTC': {'name': 'Intel Corporation', 'sector': 'Technologie / Semi-conducteurs'},
    'AMD': {'name': 'Advanced Micro Devices', 'sector': 'Technologie / Semi-conducteurs'},
    'CRM': {'name': 'Salesforce Inc.', 'sector': 'Technologie / Cloud'},
    'ADBE': {'name': 'Adobe Inc.', 'sector': 'Technologie / Logiciels'},
    'NFLX': {'name': 'Netflix Inc.', 'sector': 'Technologie / Streaming'},
    'CSCO': {'name': 'Cisco Systems Inc.', 'sector': 'Technologie / Réseaux'},
    
    # Finance
    'JPM': {'name': 'JPMorgan Chase & Co.', 'sector': 'Services financiers / Banque'},
    'BAC': {'name': 'Bank of America Corp.', 'sector': 'Services financiers / Banque'},
    'WFC': {'name': 'Wells Fargo & Co.', 'sector': 'Services financiers / Banque'},
    'GS': {'name': 'Goldman Sachs Group', 'sector': 'Services financiers / Banque d\'investissement'},
    'MS': {'name': 'Morgan Stanley', 'sector': 'Services financiers / Banque d\'investissement'},
    'BLK': {'name': 'BlackRock Inc.', 'sector': 'Services financiers / Gestion d\'actifs'},
    'V': {'name': 'Visa Inc.', 'sector': 'Services financiers / Paiements'},
    'MA': {'name': 'Mastercard Inc.', 'sector': 'Services financiers / Paiements'},
    'AXP': {'name': 'American Express Co.', 'sector': 'Services financiers / Paiements'},
    'C': {'name': 'Citigroup Inc.', 'sector': 'Services financiers / Banque'},
    'SCHW': {'name': 'Charles Schwab Corp.', 'sector': 'Services financiers / Courtage'},
    
    # Santé
    'JNJ': {'name': 'Johnson & Johnson', 'sector': 'Santé / Pharmaceutique'},
    'UNH': {'name': 'UnitedHealth Group', 'sector': 'Santé / Assurance santé'},
    'PFE': {'name': 'Pfizer Inc.', 'sector': 'Santé / Pharmaceutique'},
    'MRK': {'name': 'Merck & Co.', 'sector': 'Santé / Pharmaceutique'},
    'ABBV': {'name': 'AbbVie Inc.', 'sector': 'Santé / Pharmaceutique'},
    'LLY': {'name': 'Eli Lilly & Co.', 'sector': 'Santé / Pharmaceutique'},
    'TMO': {'name': 'Thermo Fisher Scientific', 'sector': 'Santé / Équipements médicaux'},
    'ABT': {'name': 'Abbott Laboratories', 'sector': 'Santé / Équipements médicaux'},
    'BMY': {'name': 'Bristol-Myers Squibb', 'sector': 'Santé / Pharmaceutique'},
    'AMGN': {'name': 'Amgen Inc.', 'sector': 'Santé / Biotechnologie'},
    
    # Consommation
    'PG': {'name': 'Procter & Gamble Co.', 'sector': 'Biens de consommation'},
    'KO': {'name': 'Coca-Cola Company', 'sector': 'Biens de consommation / Boissons'},
    'PEP': {'name': 'PepsiCo Inc.', 'sector': 'Biens de consommation / Boissons'},
    'WMT': {'name': 'Walmart Inc.', 'sector': 'Distribution / Retail'},
    'HD': {'name': 'Home Depot Inc.', 'sector': 'Distribution / Bricolage'},
    'MCD': {'name': 'McDonald\'s Corporation', 'sector': 'Restauration rapide'},
    'NKE': {'name': 'Nike Inc.', 'sector': 'Biens de consommation / Sport'},
    'SBUX': {'name': 'Starbucks Corporation', 'sector': 'Restauration / Café'},
    'CL': {'name': 'Colgate-Palmolive Co.', 'sector': 'Biens de consommation de base'},
    'KMB': {'name': 'Kimberly-Clark Corp.', 'sector': 'Biens de consommation de base'},
    'COST': {'name': 'Costco Wholesale Corp.', 'sector': 'Distribution / Retail'},
    'TGT': {'name': 'Target Corporation', 'sector': 'Distribution / Retail'},
    
    # Énergie
    'XOM': {'name': 'Exxon Mobil Corporation', 'sector': 'Énergie / Pétrole & Gaz'},
    'CVX': {'name': 'Chevron Corporation', 'sector': 'Énergie / Pétrole & Gaz'},
    'COP': {'name': 'ConocoPhillips', 'sector': 'Énergie / Pétrole & Gaz'},
    'SLB': {'name': 'Schlumberger Limited', 'sector': 'Énergie / Services pétroliers'},
    'EOG': {'name': 'EOG Resources Inc.', 'sector': 'Énergie / Pétrole & Gaz'},
    
    # Utilities
    'NEE': {'name': 'NextEra Energy Inc.', 'sector': 'Utilities / Électricité'},
    'DUK': {'name': 'Duke Energy Corporation', 'sector': 'Utilities / Électricité'},
    'SO': {'name': 'Southern Company', 'sector': 'Utilities / Électricité'},
    'AEP': {'name': 'American Electric Power', 'sector': 'Utilities / Électricité'},
    'D': {'name': 'Dominion Energy Inc.', 'sector': 'Utilities / Électricité'},
    
    # Industrie
    'BA': {'name': 'Boeing Company', 'sector': 'Industrie / Aérospatial'},
    'CAT': {'name': 'Caterpillar Inc.', 'sector': 'Industrie / Machines'},
    'GE': {'name': 'General Electric Co.', 'sector': 'Industrie / Conglomérat'},
    'MMM': {'name': '3M Company', 'sector': 'Industrie / Conglomérat'},
    'HON': {'name': 'Honeywell International', 'sector': 'Industrie / Technologie'},
    'UPS': {'name': 'United Parcel Service', 'sector': 'Industrie / Logistique'},
    'LMT': {'name': 'Lockheed Martin Corp.', 'sector': 'Industrie / Défense'},
    'RTX': {'name': 'Raytheon Technologies', 'sector': 'Industrie / Défense'},
    
    # Télécoms
    'T': {'name': 'AT&T Inc.', 'sector': 'Télécommunications'},
    'VZ': {'name': 'Verizon Communications', 'sector': 'Télécommunications'},
    'TMUS': {'name': 'T-Mobile US Inc.', 'sector': 'Télécommunications'},
    
    # Immobilier
    'AMT': {'name': 'American Tower Corp.', 'sector': 'Immobilier / REIT'},
    'PLD': {'name': 'Prologis Inc.', 'sector': 'Immobilier / REIT Logistique'},
    'CCI': {'name': 'Crown Castle Inc.', 'sector': 'Immobilier / REIT Télécoms'},
    
    # ETFs et Indices
    'SPY': {'name': 'SPDR S&P 500 ETF', 'sector': 'ETF / Indice S&P 500'},
    'QQQ': {'name': 'Invesco QQQ Trust', 'sector': 'ETF / Indice Nasdaq-100'},
    'DIA': {'name': 'SPDR Dow Jones ETF', 'sector': 'ETF / Indice Dow Jones'},
    'IWM': {'name': 'iShares Russell 2000', 'sector': 'ETF / Small Caps'},
    'EFA': {'name': 'iShares MSCI EAFE', 'sector': 'ETF / Marchés développés'},
    'VTI': {'name': 'Vanguard Total Stock', 'sector': 'ETF / Marché US Total'},
    'VOO': {'name': 'Vanguard S&P 500', 'sector': 'ETF / Indice S&P 500'},
    'GLD': {'name': 'SPDR Gold Shares', 'sector': 'ETF / Or'},
    'TLT': {'name': 'iShares 20+ Year Treasury', 'sector': 'ETF / Obligations'},
    '^GSPC': {'name': 'S&P 500 Index', 'sector': 'Indice / Marché US'},
    '^DJI': {'name': 'Dow Jones Industrial', 'sector': 'Indice / Blue Chips US'},
    '^IXIC': {'name': 'NASDAQ Composite', 'sector': 'Indice / Technologie US'},
}


def get_ticker_info(ticker: str) -> dict:
    """
    Récupère les informations d'un ticker.
    
    Parameters
    ----------
    ticker : str
        Symbole du ticker
        
    Returns
    -------
    dict
        Dictionnaire avec 'name' et 'sector'
    """
    ticker_upper = ticker.upper().strip()
    
    if ticker_upper in TICKER_INFO:
        return TICKER_INFO[ticker_upper]
    
    # Essayer de récupérer via yfinance
    try:
        import yfinance as yf
        stock = yf.Ticker(ticker_upper)
        info = stock.info
        return {
            'name': info.get('longName', info.get('shortName', ticker_upper)),
            'sector': info.get('sector', 'N/A')
        }
    except:
        return {
            'name': ticker_upper,
            'sector': 'N/A'
        }


def get_tickers_dataframe(tickers: list) -> pd.DataFrame:
    """
    Crée un DataFrame avec les informations de tous les tickers.
    
    Parameters
    ----------
    tickers : list
        Liste des symboles
        
    Returns
    -------
    pd.DataFrame
        DataFrame avec Ticker, Entreprise, Secteur
    """
    data = []
    for ticker in tickers:
        info = get_ticker_info(ticker)
        data.append({
            'Ticker': ticker.upper(),
            'Entreprise': info['name'],
            'Secteur': info['sector']
        })
    
    return pd.DataFrame(data)

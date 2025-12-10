"""
PortfoliOptimiz - Barre latérale de configuration
Paramétrage global de l'application
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta


def render_sidebar():
    """
    Affiche la barre latérale avec tous les paramètres de configuration.
    
    Returns
    -------
    dict
        Dictionnaire contenant tous les paramètres sélectionnés
    """
    # En-tête du sidebar avec logo
    st.sidebar.markdown("""
    <div style='text-align: center; padding: 20px 10px; 
                background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%);
                border-radius: 12px; margin-bottom: 15px;'>
        <div style='font-size: 48px; margin-bottom: 5px;'>💼</div>
        <h1 style='color: white; margin: 0; font-size: 24px; font-weight: 700;'>PortfoliOptimiz</h1>
        <p style='color: #64B5F6; font-size: 11px; margin-top: 5px; letter-spacing: 1px;'>
            GESTION QUANTITATIVE DE PORTEFEUILLE
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    params = {}
    
    # ═══════════════════════════════════════════════════════════════
    # 1. CHARGEMENT DES DONNÉES
    # ═══════════════════════════════════════════════════════════════
    st.sidebar.markdown("""
    <div style='background: rgba(255,255,255,0.1); padding: 8px 12px; border-radius: 8px; margin: 10px 0;'>
        <span style='color: #64B5F6; font-weight: 600;'>📁 SOURCE DES DONNÉES</span>
    </div>
    """, unsafe_allow_html=True)
    
    data_source = st.sidebar.selectbox(
        "Type de source",
        options=['Exemple intégré', 'Yahoo Finance', 'Fichier CSV'],
        index=0,
        help="Sélectionnez la source de vos données"
    )
    params['data_source'] = data_source
    
    if data_source == 'Exemple intégré':
        example_choice = st.sidebar.selectbox(
            "Jeu de données",
            options=['default', 'tech', 'diversified', 'european'],
            format_func=lambda x: {
                'default': '🇺🇸 FAANG',
                'tech': '💻 Technologie US',
                'diversified': '🌍 Multi-Asset',
                'european': '🇪🇺 Europe'
            }.get(x, x)
        )
        params['example_choice'] = example_choice
        
    elif data_source == 'Yahoo Finance':
        tickers_input = st.sidebar.text_input(
            "Tickers (séparés par des virgules)",
            value="XOM, AEP, BLK, ORCL, UNH",
            help="Ex: AAPL, GOOGL, MSFT, AMZN, META, AAPL, GOOGL, MSFT"
        )
        params['tickers'] = [t.strip().upper() for t in tickers_input.split(',')]
        
    elif data_source == 'Fichier CSV':
        uploaded_file = st.sidebar.file_uploader(
            "Charger un fichier",
            type=['csv', 'xlsx'],
            help="Format attendu: Date en première colonne, puis prix par actif"
        )
        params['uploaded_file'] = uploaded_file
    
    # Période d'analyse
    st.sidebar.markdown("""
    <div style='background: rgba(255,255,255,0.1); padding: 8px 12px; border-radius: 8px; margin: 15px 0 10px 0;'>
        <span style='color: #64B5F6; font-weight: 600;'>📅 PÉRIODE D'ANALYSE</span>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.sidebar.columns(2)
    
    default_end = datetime.now()
    default_start = default_end - timedelta(days=365*3)
    
    with col1:
        start_date = st.date_input(
            "Début",
            value=default_start,
            max_value=default_end
        )
    
    with col2:
        end_date = st.date_input(
            "Fin",
            value=default_end,
            min_value=start_date
        )
    
    params['start_date'] = start_date
    params['end_date'] = end_date
    
    # Fréquence
    frequency = st.sidebar.selectbox(
        "Fréquence des données",
        options=['1d', '1wk', '1mo'],
        format_func=lambda x: {
            '1d': '📊 Journalière',
            '1wk': '📈 Hebdomadaire',
            '1mo': '📉 Mensuelle'
        }.get(x, x),
        index=0
    )
    params['frequency'] = frequency
    
    # ═══════════════════════════════════════════════════════════════
    # 2. CONTRAINTES D'ALLOCATION
    # ═══════════════════════════════════════════════════════════════
    st.sidebar.markdown("""
    <div style='background: rgba(255,255,255,0.1); padding: 8px 12px; border-radius: 8px; margin: 15px 0 10px 0;'>
        <span style='color: #64B5F6; font-weight: 600;'>⚙️ CONTRAINTES D'ALLOCATION</span>
    </div>
    """, unsafe_allow_html=True)
    
    allow_short = st.sidebar.checkbox(
        "Autoriser les ventes à découvert",
        value=False,
        help="Si décoché, tous les poids seront ≥ 0"
    )
    params['allow_short'] = allow_short
    
    with st.sidebar.expander("📐 Bornes de poids", expanded=False):
        min_weight = st.slider(
            "Poids minimum par actif",
            min_value=0.0,
            max_value=0.2,
            value=0.0,
            step=0.01,
            format="%.0f%%"
        )
        max_weight = st.slider(
            "Poids maximum par actif",
            min_value=0.1,
            max_value=1.0,
            value=1.0,
            step=0.05,
            format="%.0f%%"
        )
        params['min_weight'] = min_weight
        params['max_weight'] = max_weight
    
    # ═══════════════════════════════════════════════════════════════
    # 3. PARAMÈTRES DE RISQUE
    # ═══════════════════════════════════════════════════════════════
    st.sidebar.markdown("""
    <div style='background: rgba(255,255,255,0.1); padding: 8px 12px; border-radius: 8px; margin: 15px 0 10px 0;'>
        <span style='color: #64B5F6; font-weight: 600;'>⚠️ PARAMÈTRES DE RISQUE</span>
    </div>
    """, unsafe_allow_html=True)
    
    rf = st.sidebar.number_input(
        "Taux sans risque (annuel) %",
        min_value=0.0,
        max_value=15.0,
        value=3.0,
        step=0.5,
        format="%.2f",
        help="Taux sans risque utilisé pour le Sharpe et CAPM (en %)"
    )
    params['rf'] = rf / 100  # Convertir en décimal
    
    col1, col2 = st.sidebar.columns(2)
    
    with col1:
        confidence_level = st.selectbox(
            "Niveau VaR",
            options=[0.90, 0.95, 0.99],
            index=1,
            format_func=lambda x: f"{x:.0%}"
        )
    
    with col2:
        risk_horizon = st.selectbox(
            "Horizon",
            options=[1, 5, 10, 21],
            index=0,
            format_func=lambda x: f"{x}j"
        )
    
    params['confidence_level'] = confidence_level
    params['risk_horizon'] = risk_horizon
    
    # ═══════════════════════════════════════════════════════════════
    # 4. AVERSION AU RISQUE
    # ═══════════════════════════════════════════════════════════════
    st.sidebar.markdown("""
    <div style='background: rgba(255,255,255,0.1); padding: 8px 12px; border-radius: 8px; margin: 15px 0 10px 0;'>
        <span style='color: #64B5F6; font-weight: 600;'>🎯 PROFIL D'INVESTISSEUR</span>
    </div>
    """, unsafe_allow_html=True)
    
    phi = st.sidebar.slider(
        "Coefficient d'aversion au risque (φ)",
        min_value=0.5,
        max_value=10.0,
        value=3.0,
        step=0.5,
        help="φ élevé = prudent, φ faible = agressif"
    )
    params['phi'] = phi
    
    # Indicateur visuel du profil amélioré
    if phi >= 6:
        profile = "🛡️ Très Prudent"
        profile_color = "#4CAF50"
        profile_desc = "Priorité à la préservation du capital"
    elif phi >= 4:
        profile = "🔵 Prudent"
        profile_color = "#2196F3"
        profile_desc = "Équilibre vers la sécurité"
    elif phi >= 2:
        profile = "⚖️ Équilibré"
        profile_color = "#FF9800"
        profile_desc = "Compromis rendement/risque"
    else:
        profile = "🔥 Agressif"
        profile_color = "#F44336"
        profile_desc = "Recherche de performance"
    
    st.sidebar.markdown(
        f"""<div style='background: linear-gradient(135deg, {profile_color}33, {profile_color}11); 
        padding: 12px; border-radius: 8px; text-align: center; 
        border: 1px solid {profile_color}66; margin: 5px 0;'>
        <div style='color: white; font-weight: 700; font-size: 14px;'>{profile}</div>
        <div style='color: #B0BEC5; font-size: 11px; margin-top: 3px;'>{profile_desc}</div>
        </div>""",
        unsafe_allow_html=True
    )
    
    # ═══════════════════════════════════════════════════════════════
    # 5. BENCHMARK & BACKTEST
    # ═══════════════════════════════════════════════════════════════
    st.sidebar.markdown("""
    <div style='background: rgba(255,255,255,0.1); padding: 8px 12px; border-radius: 8px; margin: 15px 0 10px 0;'>
        <span style='color: #64B5F6; font-weight: 600;'>📊 BENCHMARK & BACKTEST</span>
    </div>
    """, unsafe_allow_html=True)
    
    benchmark = st.sidebar.selectbox(
        "Indice de référence",
        options=['SPY', '^GSPC', '^IXIC', '^DJI', 'EFA', 'VTI'],
        format_func=lambda x: {
            'SPY': '🇺🇸 S&P 500 ETF',
            '^GSPC': '📈 S&P 500 Index',
            '^IXIC': '💻 NASDAQ',
            '^DJI': '🏭 Dow Jones',
            'EFA': '🌍 MSCI EAFE',
            'VTI': '📊 Total Market'
        }.get(x, x),
        index=0
    )
    params['benchmark'] = benchmark
    
    with st.sidebar.expander("⏱️ Paramètres Backtest", expanded=False):
        rebalance_freq = st.selectbox(
            "Fréquence de rebalancement",
            options=['M', 'Q', 'Y'],
            format_func=lambda x: {
                'M': '📅 Mensuelle',
                'Q': '📆 Trimestrielle',
                'Y': '🗓️ Annuelle'
            }.get(x, x),
            index=0
        )
        params['rebalance_freq'] = rebalance_freq
        
        estimation_window = st.slider(
            "Fenêtre d'estimation (jours)",
            min_value=60,
            max_value=504,
            value=252,
            step=21
        )
        params['estimation_window'] = estimation_window
        
        transaction_cost = st.number_input(
            "Coût de transaction (%)",
            min_value=0.0,
            max_value=1.0,
            value=0.1,
            step=0.05
        ) / 100
        params['transaction_cost'] = transaction_cost
    
    # ═══════════════════════════════════════════════════════════════
    # 6. STRESS TESTS
    # ═══════════════════════════════════════════════════════════════
    with st.sidebar.expander("🔥 Stress Tests", expanded=False):
        enable_stress = st.checkbox("Activer les stress tests", value=True)
        params['enable_stress'] = enable_stress
        
        if enable_stress:
            stress_scenarios = st.multiselect(
                "Scénarios",
                options=[
                    'Krach Actions (-20%)',
                    'Crise de Volatilité',
                    'Récession Modérée',
                    'Hausse des Taux',
                    'Contagion Globale'
                ],
                default=['Krach Actions (-20%)', 'Crise de Volatilité']
            )
            params['stress_scenarios'] = stress_scenarios
    
    # ═══════════════════════════════════════════════════════════════
    # 7. ACTIONS GLOBALES
    # ═══════════════════════════════════════════════════════════════
    st.sidebar.markdown("""
    <div style='background: rgba(255,255,255,0.1); padding: 8px 12px; border-radius: 8px; margin: 15px 0 10px 0;'>
        <span style='color: #64B5F6; font-weight: 600;'>🚀 ACTIONS</span>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.sidebar.columns(2)
    
    with col1:
        run_analysis = st.button(
            "▶️ Analyser",
            use_container_width=True,
            type="primary"
        )
    
    with col2:
        reset = st.button(
            "🔄 Reset",
            use_container_width=True
        )
    
    params['run_analysis'] = run_analysis
    params['reset'] = reset
    
    # Statut de l'analyse
    st.sidebar.markdown("---")
    
    # Indicateurs de progression
    data_loaded = st.session_state.get('data_loaded', False)
    optimized = st.session_state.get('portfolio_optimized', False)
    risk_done = st.session_state.get('risk_analyzed', False)
    backtest_done = st.session_state.get('backtest_done', False)
    
    status_html = f"""
    <div style='background: rgba(0,0,0,0.2); padding: 12px; border-radius: 8px;'>
        <div style='color: #B0BEC5; font-size: 11px; margin-bottom: 8px; text-transform: uppercase;'>
            État de l'analyse
        </div>
        <div style='display: flex; flex-direction: column; gap: 5px;'>
            <div style='display: flex; align-items: center;'>
                <span style='color: {"#4CAF50" if data_loaded else "#757575"}; margin-right: 8px;'>
                    {"✅" if data_loaded else "⬜"}
                </span>
                <span style='color: white; font-size: 12px;'>Données chargées</span>
            </div>
            <div style='display: flex; align-items: center;'>
                <span style='color: {"#4CAF50" if optimized else "#757575"}; margin-right: 8px;'>
                    {"✅" if optimized else "⬜"}
                </span>
                <span style='color: white; font-size: 12px;'>Optimisation</span>
            </div>
            <div style='display: flex; align-items: center;'>
                <span style='color: {"#4CAF50" if risk_done else "#757575"}; margin-right: 8px;'>
                    {"✅" if risk_done else "⬜"}
                </span>
                <span style='color: white; font-size: 12px;'>Analyse du risque</span>
            </div>
            <div style='display: flex; align-items: center;'>
                <span style='color: {"#4CAF50" if backtest_done else "#757575"}; margin-right: 8px;'>
                    {"✅" if backtest_done else "⬜"}
                </span>
                <span style='color: white; font-size: 12px;'>Backtest</span>
            </div>
        </div>
    </div>
    """
    st.sidebar.markdown(status_html, unsafe_allow_html=True)
    
    return params


def initialize_session_state():
    """
    Initialise les variables de session Streamlit.
    """
    defaults = {
        'data_loaded': False,
        'prices': None,
        'returns': None,
        'metadata': None,
        'parameters_estimated': False,
        'estimated_params': None,
        'portfolio_optimized': False,
        'optimization_results': None,
        'risk_analyzed': False,
        'risk_results': None,
        'backtest_done': False,
        'backtest_results': None
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_session_state():
    """
    Réinitialise toutes les variables de session.
    """
    keys_to_reset = [
        'data_loaded', 'prices', 'returns', 'metadata',
        'parameters_estimated', 'estimated_params',
        'portfolio_optimized', 'optimization_results',
        'risk_analyzed', 'risk_results',
        'backtest_done', 'backtest_results'
    ]
    
    for key in keys_to_reset:
        if key in st.session_state:
            if key in ['data_loaded', 'parameters_estimated', 'portfolio_optimized', 
                       'risk_analyzed', 'backtest_done']:
                st.session_state[key] = False
            else:
                st.session_state[key] = None

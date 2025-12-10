"""
PortfoliOptimiz v2.0 - Application Principale
Gestion Quantitative de Portefeuille selon Markowitz
Développé par Mohamed BAK - FinBAK Applications
"""

import streamlit as st
import sys
from pathlib import Path

# Configuration de la page
st.set_page_config(
    page_title="PortfoliOptimiz",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Ajouter le répertoire courant au path
sys.path.insert(0, str(Path(__file__).parent))

# Imports des modules
from assets.styles import apply_custom_css, get_footer, entete_compacte
from app_pages.sidebar import render_sidebar, initialize_session_state, reset_session_state
from app_pages.tab0_Accueil import render_accueil
from app_pages.tab1_Données_Préparation import render_donnees_preparation
from app_pages.tab2_Optimisation_de_Portefeuille import render_optimisation
from app_pages.tab3_Analyse_du_Risque import render_analyse_risque
from app_pages.tab4_Backtesting_Performance import render_backtesting
from app_pages.tab5_Export_Reporting import render_export_reporting
from app_pages.tab6_À_propos import render_a_propos


def main():
    """
    Point d'entrée principal de l'application.
    """
    entete_compacte()
    # Appliquer les styles personnalisés
    apply_custom_css()
    
    # Initialiser l'état de la session
    initialize_session_state()
    
    # Afficher la barre latérale et récupérer les paramètres
    params = render_sidebar()
    
    # Gérer le reset
    if params.get('reset'):
        reset_session_state()
        st.rerun()
    
    # Créer les onglets principaux
    tabs = st.tabs([
        "🏠 Accueil",
        "📊 Données & Préparation",
        "📈 Optimisation",
        "⚠️ Analyse du Risque",
        "📉 Backtesting",
        "📑 Export & Reporting",
        "ℹ️ À propos"
    ])
    
    # Rendu de chaque onglet
    with tabs[0]:
        render_accueil()
    
    with tabs[1]:
        render_donnees_preparation(params)
    
    with tabs[2]:
        render_optimisation(params)
    
    with tabs[3]:
        render_analyse_risque(params)
    
    with tabs[4]:
        render_backtesting(params)
    
    with tabs[5]:
        render_export_reporting(params)
    
    with tabs[6]:
        render_a_propos()
    
    # Afficher le footer
    st.markdown(get_footer(), unsafe_allow_html=True)


if __name__ == "__main__":
    main()

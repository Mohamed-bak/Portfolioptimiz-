"""
PortfoliOptimiz - Onglet Données & Préparation
Chargement, nettoyage et estimation des paramètres
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from core.data_loader import (
    load_from_yfinance, load_example_data, 
    load_from_uploaded_file, validate_data
)
from core.preprocessing import (
    handle_missing_data, calculate_returns, 
    normalize_prices, prepare_data_for_optimization
)
from core.statistics import (
    estimate_parameters, jarque_bera_test,
    calculate_descriptive_stats
)
from core.plotting import (
    plot_price_evolution, plot_correlation_heatmap,
    plot_returns_distribution, plot_qq_plot
)
from core.ticker_info import get_tickers_dataframe
from reporting.section_reports import render_download_buttons


def render_donnees_preparation(params):
    """Affiche la page de données et préparation."""
    
    st.markdown("""
    <div style='background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                padding: 20px 25px; border-radius: 12px; margin-bottom: 20px;
                box-shadow: 0 4px 20px rgba(30, 136, 229, 0.3);'>
        <h2 style='color: white; margin: 0;'>📊 Données & Préparation</h2>
        <p style='color: #B0BEC5; margin: 5px 0 0 0;'>Chargement, nettoyage et estimation des paramètres statistiques</p>
    </div>
    """, unsafe_allow_html=True)
    
    # ═══════════════════════════════════════════════════════════════
    # A. RÉSUMÉ DE LA SOURCE
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## 📁 A. Source des Données")
    
    if params.get('run_analysis') or st.session_state.get('data_loaded'):
        try:
            if not st.session_state.get('data_loaded'):
                with st.spinner("Chargement des données en cours..."):
                    if params['data_source'] == 'Exemple intégré':
                        prices, metadata = load_example_data(params.get('example_choice', 'default'))
                    elif params['data_source'] == 'Yahoo Finance':
                        prices, metadata = load_from_yfinance(
                            tickers=params['tickers'],
                            start_date=params['start_date'],
                            end_date=params['end_date'],
                            interval=params['frequency']
                        )
                    elif params['data_source'] == 'Fichier CSV':
                        if params.get('uploaded_file') is not None:
                            prices, metadata = load_from_uploaded_file(params['uploaded_file'])
                        else:
                            st.warning("⚠️ Veuillez charger un fichier CSV dans la barre latérale.")
                            return
                    
                    validation = validate_data(prices)
                    if not validation['is_valid']:
                        for error in validation['errors']:
                            st.error(f"❌ {error}")
                        return
                    
                    st.session_state['prices'] = prices
                    st.session_state['metadata'] = metadata
                    st.session_state['data_loaded'] = True
            
            metadata = st.session_state['metadata']
            prices = st.session_state['prices']
            
            # Métriques principales
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Source", metadata.get('source', 'N/A'))
            with col2:
                st.metric("Actifs", metadata.get('n_assets', 0))
            with col3:
                st.metric("Observations", metadata.get('n_observations', 0))
            with col4:
                st.metric("Données manquantes", f"{metadata.get('missing_data_pct', 0):.1f}%")
            
            st.info(f"📅 **Période:** {metadata.get('start_date', 'N/A')} à {metadata.get('end_date', 'N/A')}")
            
            # Tableau des actifs pour Yahoo Finance
            if params.get('data_source') == 'Yahoo Finance' and params.get('tickers'):
                st.markdown("### 📋 Détails des Actifs")
                tickers_df = get_tickers_dataframe(params['tickers'])
                
                st.markdown("""
                <style>
                .ticker-table {
                    width: 100%;
                    border-collapse: collapse;
                    border-radius: 10px;
                    overflow: hidden;
                    box-shadow: 0 4px 15px rgba(0,0,0,0.08);
                }
                .ticker-table th {
                    background: linear-gradient(135deg, #1E88E5, #1565C0);
                    color: white;
                    padding: 12px 15px;
                    text-align: left;
                    font-weight: 600;
                }
                .ticker-table td {
                    padding: 10px 15px;
                    border-bottom: 1px solid #E3F2FD;
                }
                .ticker-table tr:nth-child(even) {
                    background-color: #F5F9FF;
                }
                .ticker-table tr:hover {
                    background-color: #E3F2FD;
                }
                </style>
                """, unsafe_allow_html=True)
                
                table_html = "<table class='ticker-table'><thead><tr><th>Ticker</th><th>Entreprise</th><th>Secteur</th></tr></thead><tbody>"
                for _, row in tickers_df.iterrows():
                    table_html += f"<tr><td><strong>{row['Ticker']}</strong></td><td>{row['Entreprise']}</td><td>{row['Secteur']}</td></tr>"
                table_html += "</tbody></table>"
                
                st.markdown(table_html, unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)
            
        except Exception as e:
            st.error(f"❌ Erreur lors du chargement: {str(e)}")
            return
    else:
        st.warning("👉 Configurez la source de données dans la barre latérale et cliquez sur 'Analyser'.")
        return
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # B. AFFICHAGE DES PRIX BRUTS
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## 📈 B. Prix Bruts")
    
    with st.expander("Voir le tableau des prix", expanded=False):
        st.dataframe(prices.style.format("{:.2f}"), use_container_width=True, height=300)
    
    fig_prices = plot_price_evolution(prices, normalize=True)
    st.plotly_chart(fig_prices, use_container_width=True)
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # C. NETTOYAGE ET TRANSFORMATION
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## 🔧 C. Nettoyage et Transformation")
    
    col1, col2 = st.columns(2)
    
    with col1:
        missing_method = st.selectbox(
            "Méthode de gestion des données manquantes",
            options=['ffill', 'bfill', 'interpolate', 'drop'],
            format_func=lambda x: {
                'ffill': 'Forward Fill (propagation avant)',
                'bfill': 'Backward Fill (propagation arrière)',
                'interpolate': 'Interpolation linéaire',
                'drop': 'Supprimer les lignes'
            }.get(x, x)
        )
    
    with col2:
        return_method = st.selectbox(
            "Type de rendements",
            options=['log', 'simple'],
            format_func=lambda x: {
                'simple': 'Arithmétiques (Pt - Pt-1)/Pt-1',
                'log': 'Logarithmiques ln(Pt/Pt-1)'
            }.get(x, x),
            key="return_method_select"
        )
    
    # Stocker le type de rendement pour la visualisation
    st.session_state['return_method'] = return_method
    
    with st.spinner("Calcul des rendements..."):
        cleaned_prices, returns, prep_report = prepare_data_for_optimization(
            prices, return_method=return_method, missing_method=missing_method
        )
        st.session_state['returns'] = returns
        st.session_state['cleaned_prices'] = cleaned_prices
    
    st.success(f"✅ Données nettoyées: {prep_report['n_observations']} observations pour {prep_report['n_assets']} actifs.")
    
    if prep_report['missing_data']['rows_removed'] > 0:
        st.info(f"ℹ️ {prep_report['missing_data']['rows_removed']} lignes traitées pour données manquantes.")
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # D. ESTIMATION DES PARAMÈTRES
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## 📐 D. Estimation des Paramètres")
    
    col1, col2 = st.columns(2)
    
    with col1:
        cov_method = st.selectbox(
            "Méthode d'estimation de la covariance",
            options=['sample', 'ledoit_wolf'],
            format_func=lambda x: {
                'sample': 'Échantillonnale (classique)',
                'ledoit_wolf': 'Shrinkage Ledoit-Wolf'
            }.get(x, x)
        )
    
    with col2:
        annualize = st.checkbox("Annualiser les paramètres", value=True)
    
    if st.button("📊 Estimer les paramètres", type="primary"):
        with st.spinner("Estimation en cours..."):
            periods = {'1d': 252, '1wk': 52, '1mo': 12}.get(params.get('frequency', '1d'), 252)
            
            estimated = estimate_parameters(
                returns, annualize=annualize,
                periods_per_year=periods, cov_method=cov_method
            )
            
            st.session_state['estimated_params'] = estimated
            st.session_state['parameters_estimated'] = True
        
        st.success("✅ Paramètres estimés avec succès!")
    
    if st.session_state.get('parameters_estimated'):
        estimated = st.session_state['estimated_params']
        
        tab1, tab2, tab3 = st.tabs(["📊 Rendements (r̂)", "📉 Covariance (Σ̂)", "🔗 Corrélation (ρ)"])
        
        with tab1:
            st.markdown("### Rendements Espérés")
            r_df = pd.DataFrame({
                'Actif': estimated['r'].index,
                'Rendement': estimated['r'].values,
                'Volatilité': estimated['volatility'].values
            })
            r_df['Rendement'] = r_df['Rendement'].apply(lambda x: f"{x:.2%}")
            r_df['Volatilité'] = r_df['Volatilité'].apply(lambda x: f"{x:.2%}")
            st.dataframe(r_df, use_container_width=True, hide_index=True)
        
        with tab2:
            st.markdown("### Matrice de Covariance")
            st.dataframe(
                estimated['Sigma'].style.format("{:.6f}").background_gradient(cmap='Blues'),
                use_container_width=True
            )
        
        with tab3:
            st.markdown("### Matrice de Corrélation")
            fig_corr = plot_correlation_heatmap(estimated['rho'])
            st.plotly_chart(fig_corr, use_container_width=True)
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # E. STATISTIQUES DESCRIPTIVES
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## 📋 E. Statistiques Descriptives")
    
    if st.session_state.get('parameters_estimated'):
        stats_df = estimated['stats'].T
        st.dataframe(
            stats_df.style.format({
                'Moyenne': '{:.2%}', 'Volatilité': '{:.2%}',
                'Min': '{:.4f}', 'Max': '{:.4f}', 'Médiane': '{:.4f}',
                'Skewness': '{:.3f}', 'Kurtosis': '{:.3f}'
            }),
            use_container_width=True
        )
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # F. TEST DE NORMALITÉ (JARQUE-BERA)
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## 🔬 F. Test de Normalité (Jarque-Bera)")
    
    st.markdown("""
    Le test de **Jarque-Bera** évalue si les rendements suivent une distribution normale:
    
    $$JB = \\frac{n}{6}\\left(S^2 + \\frac{(K-3)^2}{4}\\right)$$
    """)
    
    if st.session_state.get('returns') is not None:
        jb_results = jarque_bera_test(returns)
        
        def highlight_verdict(row):
            if '✅' in str(row['Verdict']):
                return ['background-color: #E8F5E9'] * len(row)
            else:
                return ['background-color: #FFEBEE'] * len(row)
        
        st.dataframe(
            jb_results.style.apply(highlight_verdict, axis=1).format({
                'Moyenne': '{:.4f}', 'Vol': '{:.4f}',
                'Skewness': '{:.3f}', 'Kurtosis': '{:.3f}',
                'JB': '{:.2f}', 'p-value': '{:.4f}'
            }),
            use_container_width=True, hide_index=True
        )
        
        # Interprétation améliorée
        normal_count = (jb_results['p-value'] >= 0.05).sum()
        total = len(jb_results)
        
        if normal_count == total:
            st.markdown("""
            <div style='background: linear-gradient(135deg, #E8F5E9, #C8E6C9);
                        border-radius: 12px; padding: 20px; border-left: 5px solid #4CAF50;'>
                <div style='display: flex; align-items: center; margin-bottom: 10px;'>
                    <span style='font-size: 24px; margin-right: 10px;'>✅</span>
                    <strong style='color: #2E7D32;'>Tous les actifs présentent une distribution compatible avec la normalité</strong>
                </div>
                <p style='color: #37474F; margin: 0;'>
                    → La VaR paramétrique et le ratio de Sharpe standard sont pertinents pour l'analyse.
                </p>
            </div>
            """, unsafe_allow_html=True)
        elif normal_count == 0:
            st.markdown("""
            <div style='background: linear-gradient(135deg, #FFF3E0, #FFE0B2);
                        border-radius: 12px; padding: 20px; border-left: 5px solid #FF9800;'>
                <div style='display: flex; align-items: center; margin-bottom: 10px;'>
                    <span style='font-size: 24px; margin-right: 10px;'>⚠️</span>
                    <strong style='color: #E65100;'>Aucun actif ne suit une distribution normale</strong>
                </div>
                <p style='color: #37474F; margin: 0;'>
                    → Privilégier la VaR historique, CVaR ou simulation Monte Carlo pour l'analyse du risque.
                </p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, #E3F2FD, #BBDEFB);
                        border-radius: 12px; padding: 20px; border-left: 5px solid #1E88E5;'>
                <div style='display: flex; align-items: center; margin-bottom: 10px;'>
                    <span style='font-size: 24px; margin-right: 10px;'>📊</span>
                    <strong style='color: #1565C0;'>{normal_count}/{total} actifs suivent une distribution normale</strong>
                </div>
                <p style='color: #37474F; margin: 0;'>
                    → Considérer des méthodes robustes pour les actifs non-normaux.
                </p>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # G. VISUALISATIONS (avec 5 onglets maintenant)
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## 📊 G. Visualisations")
    
    if st.session_state.get('returns') is not None:
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📈 Distribution", "📉 QQ-Plot", "📊 Rendements Cumulés", 
            "📋 Boxplot", "📉 Série des Rendements"
        ])
        
        with tab1:
            asset_choice = st.selectbox(
                "Sélectionner un actif", options=returns.columns.tolist(), key="dist_asset"
            )
            fig_dist = plot_returns_distribution(returns, asset=asset_choice)
            st.plotly_chart(fig_dist, use_container_width=True)
        
        with tab2:
            asset_choice_qq = st.selectbox(
                "Sélectionner un actif", options=returns.columns.tolist(), key="qq_asset"
            )
            fig_qq = plot_qq_plot(returns[asset_choice_qq])
            st.plotly_chart(fig_qq, use_container_width=True)
        
        with tab3:
            cumulative = (1 + returns).cumprod()
            fig_cum = plot_price_evolution(cumulative, title="Rendements Cumulés", normalize=False)
            st.plotly_chart(fig_cum, use_container_width=True)
        
        with tab4:
            import plotly.express as px
            fig_box = px.box(
                returns, title="Distribution des Rendements par Actif",
                labels={'variable': 'Actif', 'value': 'Rendement'}
            )
            fig_box.update_layout(template='plotly_white')
            st.plotly_chart(fig_box, use_container_width=True)
        
        with tab5:
            # Nouvelle visualisation: Série temporelle des rendements
            st.markdown("### 📉 Série Temporelle des Rendements")
            
            return_type_label = "logarithmiques" if st.session_state.get('return_method') == 'log' else "arithmétiques"
            st.info(f"Type de rendements affiché: **{return_type_label}**")
            
            asset_ts = st.selectbox(
                "Sélectionner un actif pour la série temporelle",
                options=returns.columns.tolist(),
                key="ts_asset"
            )
            
            import plotly.graph_objects as go
            
            fig_ts = go.Figure()
            
            # Rendements
            fig_ts.add_trace(go.Scatter(
                x=returns.index, y=returns[asset_ts],
                mode='lines', name=f'Rendements {asset_ts}',
                line=dict(color='#1E88E5', width=1)
            ))
            
            # Ligne zéro
            fig_ts.add_hline(y=0, line_dash="dash", line_color="#78909C")
            
            # Moyenne mobile 20 jours
            ma20 = returns[asset_ts].rolling(window=20).mean()
            fig_ts.add_trace(go.Scatter(
                x=returns.index, y=ma20,
                mode='lines', name='MM 20 périodes',
                line=dict(color='#FF9800', width=2)
            ))
            
            fig_ts.update_layout(
                title=f"Série des Rendements {return_type_label.capitalize()} - {asset_ts}",
                xaxis_title="Date",
                yaxis_title="Rendement",
                template='plotly_white',
                hovermode='x unified',
                yaxis_tickformat='.2%'
            )
            
            st.plotly_chart(fig_ts, use_container_width=True)
            
            # Statistiques rapides
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Moyenne", f"{returns[asset_ts].mean():.4%}")
            with col2:
                st.metric("Écart-type", f"{returns[asset_ts].std():.4%}")
            with col3:
                st.metric("Min", f"{returns[asset_ts].min():.4%}")
            with col4:
                st.metric("Max", f"{returns[asset_ts].max():.4%}")
    
    # ═══════════════════════════════════════════════════════════════
    # BOUTONS DE TÉLÉCHARGEMENT
    # ═══════════════════════════════════════════════════════════════
    if st.session_state.get('parameters_estimated'):
        export_data = {
            'metadata': st.session_state.get('metadata', {}),
            'estimated_params': st.session_state.get('estimated_params', {})
        }
        render_download_buttons("Données & Préparation", export_data)

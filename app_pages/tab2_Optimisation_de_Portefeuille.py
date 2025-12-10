"""
PortfoliOptimiz - Onglet Optimisation de Portefeuille
Résolution des problèmes de Markowitz
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from core.optimization import (
    minimum_variance_portfolio, max_sharpe_portfolio,
    utility_portfolio, target_return_portfolio,
    efficient_frontier, equal_weight_portfolio,
    risk_parity_portfolio, get_portfolio_analytics
)
from core.plotting import (
    plot_efficient_frontier, plot_portfolio_weights,
    plot_weights_comparison, plot_capital_market_line
)
from core.interpretation import interpret_portfolio_optimization, get_profile_description


def render_optimisation(params):
    """
    Affiche la page d'optimisation de portefeuille.
    """
    st.markdown("""
    <div style='background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                padding: 20px 25px; border-radius: 12px; margin-bottom: 20px;
                box-shadow: 0 4px 20px rgba(30, 136, 229, 0.3);'>
        <h2 style='color: white; margin: 0;'>📈 Optimisation du Portefeuille</h2>
        <p style='color: #B0BEC5; margin: 5px 0 0 0;'>Optimisation du portefeuille selon différents critères</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Vérification des prérequis
    if not st.session_state.get('parameters_estimated'):
        st.warning("""
        ⚠️ **Prérequis non remplis**
        
        Veuillez d'abord estimer les paramètres dans l'onglet **'Données & Préparation'** 
        avant de procéder à l'optimisation.
        """)
        return
    
    # Récupérer les paramètres estimés
    estimated = st.session_state['estimated_params']
    r = estimated['r']
    Sigma = estimated['Sigma']
    rf = params.get('rf', 0.03)
    phi = params.get('phi', 3.0)
    allow_short = params.get('allow_short', False)
    
    # ═══════════════════════════════════════════════════════════════
    # 1. SÉLECTION DU MODE D'OPTIMISATION
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## 🎯 Mode d'Optimisation")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        optimization_mode = st.selectbox(
            "Sélectionner le type de portefeuille",
            options=[
                'MVP - Variance Minimale',
                'Max Sharpe - Portefeuille Tangent',
                'Utilité Quadratique (φ)',
                'Rendement Cible',
                'Équipondéré',
                'Risk Parity'
            ],
            help="Choisissez le critère d'optimisation"
        )
    
    with col2:
        # Afficher uniquement les paramètres pertinents pour le mode choisi
        if optimization_mode == 'MVP - Variance Minimale':
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, #E3F2FD, #BBDEFB); padding: 18px; border-radius: 12px;
                        border-left: 4px solid #1E88E5;'>
                <div style='font-size: 12px; color: #1565C0; text-transform: uppercase; font-weight: 600;'>
                    Paramètres MVP
                </div>
                <div style='margin-top: 10px;'>
                    <div style='display: flex; justify-content: space-between; margin: 5px 0;'>
                        <span>📈 Vente à découvert:</span>
                        <strong>{'Oui' if allow_short else 'Non'}</strong>
                    </div>
                </div>
                <div style='font-size: 11px; color: #78909C; margin-top: 10px;'>
                    <em>Minimise σ² sans considérer les rendements</em>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        elif optimization_mode == 'Max Sharpe - Portefeuille Tangent':
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, #E8F5E9, #C8E6C9); padding: 18px; border-radius: 12px;
                        border-left: 4px solid #4CAF50;'>
                <div style='font-size: 12px; color: #2E7D32; text-transform: uppercase; font-weight: 600;'>
                    Paramètres Max Sharpe
                </div>
                <div style='margin-top: 10px;'>
                    <div style='display: flex; justify-content: space-between; margin: 5px 0;'>
                        <span>📊 Taux sans risque (rf):</span>
                        <strong>{rf:.2%}</strong>
                    </div>
                    <div style='display: flex; justify-content: space-between; margin: 5px 0;'>
                        <span>📈 Vente à découvert:</span>
                        <strong>{'Oui' if allow_short else 'Non'}</strong>
                    </div>
                </div>
                <div style='font-size: 11px; color: #78909C; margin-top: 10px;'>
                    <em>Maximise (E[r] - rf) / σ</em>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        elif optimization_mode == 'Utilité Quadratique (φ)':
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, #FFF3E0, #FFE0B2); padding: 18px; border-radius: 12px;
                        border-left: 4px solid #FF9800;'>
                <div style='font-size: 12px; color: #E65100; text-transform: uppercase; font-weight: 600;'>
                    Paramètres Utilité
                </div>
                <div style='margin-top: 10px;'>
                    <div style='display: flex; justify-content: space-between; margin: 5px 0;'>
                        <span>⚖️ Aversion au risque (φ):</span>
                        <strong>{phi}</strong>
                    </div>
                    <div style='display: flex; justify-content: space-between; margin: 5px 0;'>
                        <span>📈 Vente à découvert:</span>
                        <strong>{'Oui' if allow_short else 'Non'}</strong>
                    </div>
                </div>
                <div style='font-size: 11px; color: #78909C; margin-top: 10px;'>
                    <em>Max U = E[r] - (φ/2)σ²</em>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        elif optimization_mode == 'Rendement Cible':
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, #F3E5F5, #E1BEE7); padding: 18px; border-radius: 12px;
                        border-left: 4px solid #9C27B0;'>
                <div style='font-size: 12px; color: #6A1B9A; text-transform: uppercase; font-weight: 600;'>
                    Paramètres Rendement Cible
                </div>
                <div style='margin-top: 10px;'>
                    <div style='display: flex; justify-content: space-between; margin: 5px 0;'>
                        <span>📈 Vente à découvert:</span>
                        <strong>{'Oui' if allow_short else 'Non'}</strong>
                    </div>
                </div>
                <div style='font-size: 11px; color: #78909C; margin-top: 10px;'>
                    <em>Min σ² sous contrainte E[r] = cible</em>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        elif optimization_mode == 'Équipondéré':
            st.markdown("""
            <div style='background: linear-gradient(135deg, #ECEFF1, #CFD8DC); padding: 18px; border-radius: 12px;
                        border-left: 4px solid #607D8B;'>
                <div style='font-size: 12px; color: #37474F; text-transform: uppercase; font-weight: 600;'>
                    Paramètres Équipondéré
                </div>
                <div style='margin-top: 10px;'>
                    <div style='color: #546E7A;'>Aucun paramètre requis</div>
                </div>
                <div style='font-size: 11px; color: #78909C; margin-top: 10px;'>
                    <em>Poids = 1/N pour chaque actif</em>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        else:  # Risk Parity
            st.markdown("""
            <div style='background: linear-gradient(135deg, #FFEBEE, #FFCDD2); padding: 18px; border-radius: 12px;
                        border-left: 4px solid #F44336;'>
                <div style='font-size: 12px; color: #C62828; text-transform: uppercase; font-weight: 600;'>
                    Paramètres Risk Parity
                </div>
                <div style='margin-top: 10px;'>
                    <div style='color: #546E7A;'>Aucun paramètre requis</div>
                </div>
                <div style='font-size: 11px; color: #78909C; margin-top: 10px;'>
                    <em>Contribution au risque égale</em>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Paramètres supplémentaires selon le mode
    target_return = None
    if optimization_mode == 'Rendement Cible':
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            min_r = float(r.min())
            max_r = float(r.max())
            target_return = st.slider(
                "🎯 Rendement cible (annualisé)",
                min_value=min_r,
                max_value=max_r,
                value=(min_r + max_r) / 2,
                format="%.2f%%"
            )
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # 2. CALCUL DE L'OPTIMISATION
    # ═══════════════════════════════════════════════════════════════
    if st.button("🚀 Optimiser le Portefeuille", type="primary"):
        with st.spinner("Optimisation en cours..."):
            try:
                # Calcul selon le mode sélectionné
                if optimization_mode == 'MVP - Variance Minimale':
                    result = minimum_variance_portfolio(Sigma, allow_short)
                    result['expected_return'] = result['weights'].values @ r.values
                    
                elif optimization_mode == 'Max Sharpe - Portefeuille Tangent':
                    result = max_sharpe_portfolio(r, Sigma, rf, allow_short)
                    
                elif optimization_mode == 'Utilité Quadratique (φ)':
                    result = utility_portfolio(r, Sigma, phi, allow_short)
                    
                elif optimization_mode == 'Rendement Cible':
                    result = target_return_portfolio(r, Sigma, target_return, allow_short)
                    
                elif optimization_mode == 'Équipondéré':
                    result = equal_weight_portfolio(r, Sigma)
                    
                elif optimization_mode == 'Risk Parity':
                    result = risk_parity_portfolio(Sigma)
                    result['expected_return'] = result['weights'].values @ r.values
                
                # Calculer le Sharpe si non présent
                if 'sharpe_ratio' not in result:
                    result['sharpe_ratio'] = (result['expected_return'] - rf) / result['volatility'] if result['volatility'] > 0 else 0
                
                # Ajouter phi si utilité
                if optimization_mode == 'Utilité Quadratique (φ)':
                    result['phi'] = phi
                
                # Stocker les résultats
                st.session_state['optimization_results'] = result
                st.session_state['portfolio_optimized'] = True
                
                st.success("✅ Optimisation réussie!")
                
            except Exception as e:
                st.error(f"❌ Erreur lors de l'optimisation: {str(e)}")
                return
    
    # ═══════════════════════════════════════════════════════════════
    # 3. AFFICHAGE DES RÉSULTATS
    # ═══════════════════════════════════════════════════════════════
    if st.session_state.get('portfolio_optimized'):
        result = st.session_state['optimization_results']
        
        st.markdown("## 📊 Résultats de l'Optimisation")
        
        # Métriques principales
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Rendement Espéré",
                f"{result['expected_return']:.2%}",
                help="Rendement annualisé du portefeuille"
            )
        
        with col2:
            st.metric(
                "Volatilité",
                f"{result['volatility']:.2%}",
                help="Écart-type annualisé"
            )
        
        with col3:
            st.metric(
                "Ratio de Sharpe",
                f"{result['sharpe_ratio']:.3f}",
                help=f"(R_p - {rf:.2%}) / σ_p"
            )
        
        with col4:
            if 'utility' in result:
                st.metric("Utilité", f"{result['utility']:.4f}")
            else:
                st.metric("Type", result.get('type', 'N/A'))
        
        st.markdown("---")
        
        # Allocation optimale
        st.markdown("### 🎯 Allocation Optimale")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            # Tableau des poids
            weights_df = pd.DataFrame({
                'Actif': result['weights'].index,
                'Poids': result['weights'].values
            })
            weights_df['Poids (%)'] = weights_df['Poids'].apply(lambda x: f"{x:.2%}")
            weights_df = weights_df.sort_values('Poids', ascending=False)
            
            st.dataframe(
                weights_df[['Actif', 'Poids (%)']],
                use_container_width=True,
                hide_index=True
            )
        
        with col2:
            # Graphique des poids
            fig_weights = plot_portfolio_weights(result['weights'])
            st.plotly_chart(fig_weights, use_container_width=True)
        
        # ═══════════════════════════════════════════════════════════════
        # 4. FRONTIÈRE EFFICIENTE
        # ═══════════════════════════════════════════════════════════════
        st.markdown("---")
        st.markdown("### 📈 Frontière Efficiente")
        
        with st.spinner("Calcul de la frontière efficiente..."):
            # Calculer la frontière
            frontier = efficient_frontier(r, Sigma, n_points=50, allow_short=allow_short, rf=rf)
            
            # Calculer les portefeuilles de référence
            mvp = minimum_variance_portfolio(Sigma, allow_short)
            mvp['expected_return'] = mvp['weights'].values @ r.values
            
            max_sh = max_sharpe_portfolio(r, Sigma, rf, allow_short)
            
            portfolios = {
                'MVP': mvp,
                'Max Sharpe': max_sh
            }
            
            if optimization_mode == 'Utilité Quadratique (φ)':
                portfolios['Utility'] = result
            
            # Actifs individuels
            individual_assets = {
                'volatility': estimated['volatility'].values,
                'return': r.values,
                'names': r.index.tolist()
            }
            
            # Tracer
            fig_frontier = plot_efficient_frontier(
                frontier,
                portfolios=portfolios,
                individual_assets=individual_assets
            )
            st.plotly_chart(fig_frontier, use_container_width=True)
        
        # ═══════════════════════════════════════════════════════════════
        # 5. CAPITAL MARKET LINE (si rf défini)
        # ═══════════════════════════════════════════════════════════════
        if rf > 0:
            st.markdown("### 📐 Capital Market Line")
            
            market_return = max_sh['expected_return']
            market_vol = max_sh['volatility']
            
            fig_cml = plot_capital_market_line(
                rf, market_return, market_vol,
                frontier, portfolios
            )
            st.plotly_chart(fig_cml, use_container_width=True)
            
            st.latex(r"E(R_P) = r_f + \frac{E(R_M) - r_f}{\sigma_M} \times \sigma_P")
        
        # ═══════════════════════════════════════════════════════════════
        # 6. COMPARAISON DES PORTEFEUILLES
        # ═══════════════════════════════════════════════════════════════
        st.markdown("---")
        st.markdown("### 📊 Comparaison des Portefeuilles")
        
        # Calculer plusieurs portefeuilles pour comparaison
        portfolios_compare = {}
        
        # MVP
        mvp_result = minimum_variance_portfolio(Sigma, allow_short)
        mvp_result['expected_return'] = mvp_result['weights'].values @ r.values
        portfolios_compare['MVP'] = mvp_result['weights']
        
        # Max Sharpe
        ms_result = max_sharpe_portfolio(r, Sigma, rf, allow_short)
        portfolios_compare['Max Sharpe'] = ms_result['weights']
        
        # Équipondéré
        eq_result = equal_weight_portfolio(r, Sigma)
        portfolios_compare['Équipondéré'] = eq_result['weights']
        
        # Utilité avec le phi actuel
        util_result = utility_portfolio(r, Sigma, phi, allow_short)
        portfolios_compare[f'Utilité (φ={phi})'] = util_result['weights']
        
        fig_compare = plot_weights_comparison(portfolios_compare)
        st.plotly_chart(fig_compare, use_container_width=True)
        
        # Tableau comparatif
        comparison_data = []
        for name, weights in portfolios_compare.items():
            port_ret = weights.values @ r.values
            port_vol = np.sqrt(weights.values @ Sigma.values @ weights.values)
            sharpe = (port_ret - rf) / port_vol if port_vol > 0 else 0
            
            comparison_data.append({
                'Portefeuille': name,
                'Rendement': f"{port_ret:.2%}",
                'Volatilité': f"{port_vol:.2%}",
                'Sharpe': f"{sharpe:.3f}"
            })
        
        st.dataframe(pd.DataFrame(comparison_data), use_container_width=True, hide_index=True)
        
        # ═══════════════════════════════════════════════════════════════
        # 7. INTERPRÉTATIONS ET RECOMMANDATIONS
        # ═══════════════════════════════════════════════════════════════
        st.markdown("---")
        st.markdown("""
        <div style='background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                    padding: 20px 25px; border-radius: 12px; margin: 20px 0;
                    box-shadow: 0 4px 20px rgba(30, 136, 229, 0.3);'>
            <div style='display: flex; align-items: center;'>
                <span style='font-size: 28px; margin-right: 15px;'>💬</span>
                <div>
                    <h3 style='color: white; margin: 0;'>Interprétations & Recommandations</h3>
                    <p style='color: #B0BEC5; margin: 5px 0 0 0; font-size: 14px;'>
                        Analyse automatique des résultats d'optimisation
                    </p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        interpretation = interpret_portfolio_optimization(result, phi, rf)
        
        # Alertes
        if interpretation['alerts']:
            alerts_html = "".join([f"<li style='margin: 8px 0;'>⚠️ {alert}</li>" for alert in interpretation['alerts']])
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, #FFF3E0, #FFE0B2);
                        border-radius: 12px; padding: 20px; margin: 15px 0;
                        border-left: 5px solid #FF9800;'>
                <div style='display: flex; align-items: center; margin-bottom: 12px;'>
                    <span style='font-size: 24px; margin-right: 10px;'>🚨</span>
                    <span style='font-size: 16px; font-weight: 600; color: #E65100;'>Points d'Attention</span>
                </div>
                <ul style='margin: 0; padding-left: 20px; color: #37474F;'>
                    {alerts_html}
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        # Interprétations
        if interpretation['interpretations']:
            interp_html = "".join([f"<li style='margin: 8px 0;'>{interp}</li>" for interp in interpretation['interpretations']])
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, #E3F2FD, #BBDEFB);
                        border-radius: 12px; padding: 20px; margin: 15px 0;
                        border-left: 5px solid #1E88E5;'>
                <div style='display: flex; align-items: center; margin-bottom: 12px;'>
                    <span style='font-size: 24px; margin-right: 10px;'>📊</span>
                    <span style='font-size: 16px; font-weight: 600; color: #1565C0;'>Observations</span>
                </div>
                <ul style='margin: 0; padding-left: 20px; color: #37474F;'>
                    {interp_html}
                </ul>
            </div>
            """, unsafe_allow_html=True)
        
        # Recommandations
        if interpretation['recommendations']:
            recs_items = ""
            for i, rec in enumerate(interpretation['recommendations'], 1):
                recs_items += f'<div style="display: flex; align-items: flex-start; padding: 10px; margin: 8px 0; background: white; border-radius: 8px;"><div style="background: linear-gradient(135deg, #4CAF50, #43A047); color: white; width: 28px; height: 28px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 700; margin-right: 12px; flex-shrink: 0;">{i}</div><div style="color: #37474F;">{rec}</div></div>'
            
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, #E8F5E9, #C8E6C9);
                        border-radius: 12px; padding: 20px; margin: 15px 0;
                        border-left: 5px solid #4CAF50;'>
                <div style='display: flex; align-items: center; margin-bottom: 12px;'>
                    <span style='font-size: 24px; margin-right: 10px;'>💡</span>
                    <span style='font-size: 16px; font-weight: 600; color: #2E7D32;'>Recommandations</span>
                </div>
                {recs_items}
            </div>
            """, unsafe_allow_html=True)
        
        # Profil d'investisseur
        profile_desc = get_profile_description(phi)
        
        # Déterminer couleur et icône selon phi
        if phi >= 6:
            profile_color = "#4CAF50"
            profile_icon = "🛡️"
            profile_name = "Très Prudent"
        elif phi >= 4:
            profile_color = "#2196F3"
            profile_icon = "🔵"
            profile_name = "Prudent"
        elif phi >= 2:
            profile_color = "#FF9800"
            profile_icon = "⚖️"
            profile_name = "Équilibré"
        else:
            profile_color = "#F44336"
            profile_icon = "🔥"
            profile_name = "Agressif"
        
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, {profile_color}22, {profile_color}11);
                    border: 2px solid {profile_color}; border-radius: 12px; padding: 20px;
                    margin: 20px 0;'>
            <div style='display: flex; align-items: center; justify-content: space-between;'>
                <div>
                    <div style='font-size: 13px; color: #78909C; text-transform: uppercase;'>
                        Profil d'Investisseur
                    </div>
                    <div style='font-size: 24px; font-weight: 700; color: {profile_color};'>
                        {profile_icon} {profile_name}
                    </div>
                    <div style='font-size: 14px; color: #37474F; margin-top: 5px;'>
                        {profile_desc}
                    </div>
                </div>
                <div style='text-align: center; background: white; border-radius: 10px; padding: 15px;'>
                    <div style='font-size: 11px; color: #78909C;'>Coefficient φ</div>
                    <div style='font-size: 28px; font-weight: 700; color: {profile_color};'>{phi}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # ═══════════════════════════════════════════════════════════════
        # 8. SENSIBILITÉ AU PHI
        # ═══════════════════════════════════════════════════════════════
        st.markdown("---")
        st.markdown("### 📉 Sensibilité au Coefficient d'Aversion (φ)")
        
        phi_values = [0.5, 1, 2, 3, 5, 8, 10]
        sensitivity_data = []
        
        for p in phi_values:
            util = utility_portfolio(r, Sigma, p, allow_short)
            sensitivity_data.append({
                'φ': p,
                'Rendement': util['expected_return'],
                'Volatilité': util['volatility'],
                'Sharpe': (util['expected_return'] - rf) / util['volatility'] if util['volatility'] > 0 else 0
            })
        
        sens_df = pd.DataFrame(sensitivity_data)
        
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots
        
        fig_sens = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig_sens.add_trace(
            go.Scatter(x=sens_df['φ'], y=sens_df['Rendement'], name='Rendement', 
                      mode='lines+markers', line=dict(color='#1E88E5')),
            secondary_y=False
        )
        
        fig_sens.add_trace(
            go.Scatter(x=sens_df['φ'], y=sens_df['Volatilité'], name='Volatilité',
                      mode='lines+markers', line=dict(color='#F44336')),
            secondary_y=False
        )
        
        fig_sens.update_layout(
            title="Impact de φ sur le portefeuille optimal",
            xaxis_title="Coefficient d'aversion au risque (φ)",
            template='plotly_white'
        )
        fig_sens.update_yaxes(tickformat='.1%')
        
        st.plotly_chart(fig_sens, use_container_width=True)
        
        st.caption("*Plus φ est élevé, plus l'investisseur est prudent et se rapproche du MVP.*")
        
        # ═══════════════════════════════════════════════════════════════
        # BOUTONS DE TÉLÉCHARGEMENT
        # ═══════════════════════════════════════════════════════════════
        from reporting.section_reports import render_download_buttons
        
        export_data = {
            'optimization_results': st.session_state.get('optimization_results', {})
        }
        render_download_buttons("Optimisation", export_data)

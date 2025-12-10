"""
PortfoliOptimiz - Onglet Analyse du Risque
Évaluation VaR, CVaR, CAPM et contributions
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from core.risk_metrics import (
    calculate_var_parametric, calculate_var_historical,
    calculate_cvar, calculate_var_monte_carlo,
    calculate_risk_contributions, calculate_drawdown,
    stress_test_portfolio, get_default_stress_scenarios,
    calculate_all_risk_metrics
)
from core.capm import (
    capm_regression, calculate_capm_decomposition,
    calculate_security_market_line
)
from core.plotting import (
    plot_var_histogram, plot_risk_contributions,
    plot_drawdown
)
from core.interpretation import interpret_risk_analysis, interpret_capm_results


def render_analyse_risque(params):
    """
    Affiche la page d'analyse du risque.
    """
    st.markdown("""
    <div style='background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                padding: 20px 25px; border-radius: 12px; margin-bottom: 20px;
                box-shadow: 0 4px 20px rgba(30, 136, 229, 0.3);'>
        <h2 style='color: white; margin: 0;'>⚠️ Analyse du Risque</h2>
        <p style='color: #B0BEC5; margin: 5px 0 0 0;'>Évaluation et visualisation des risques du portefeuille</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Vérification des prérequis
    if not st.session_state.get('portfolio_optimized'):
        st.warning("""
        ⚠️ **Prérequis non remplis**
        
        Veuillez d'abord optimiser un portefeuille dans l'onglet **'Optimisation'**.
        """)
        return
    
    # Récupérer les données
    estimated = st.session_state['estimated_params']
    result = st.session_state['optimization_results']
    returns = st.session_state['returns']
    
    r = estimated['r']
    Sigma = estimated['Sigma']
    weights = result['weights']
    rf = params.get('rf', 0.03)
    confidence_level = params.get('confidence_level', 0.95)
    risk_horizon = params.get('risk_horizon', 1)
    
    # Calculer les rendements du portefeuille
    portfolio_returns = (returns * weights).sum(axis=1)
    
    # ═══════════════════════════════════════════════════════════════
    # 1. SÉLECTION DU PORTEFEUILLE
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## 🎯 Portefeuille Analysé")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Rendement Espéré", f"{result['expected_return']:.2%}")
    with col2:
        st.metric("Volatilité", f"{result['volatility']:.2%}")
    with col3:
        st.metric("Ratio de Sharpe", f"{result['sharpe_ratio']:.3f}")
    with col4:
        st.metric("Type", result.get('type', 'Optimisé'))
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # 2. RISQUE TOTAL ET CONTRIBUTIONS
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## 📊 Risque Total et Contributions")
    
    # Calcul des contributions
    risk_contrib = calculate_risk_contributions(weights, Sigma)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Contributions au Risque")
        
        contrib_df = pd.DataFrame({
            'Actif': weights.index,
            'Poids': weights.values,
            'Contribution Absolue': risk_contrib['risk_contribution'].values,
            'Contribution Relative': risk_contrib['relative_contribution'].values
        })
        contrib_df = contrib_df.sort_values('Contribution Relative', ascending=False)
        
        st.dataframe(
            contrib_df.style.format({
                'Poids': '{:.2%}',
                'Contribution Absolue': '{:.6f}',
                'Contribution Relative': '{:.1%}'
            }),
            use_container_width=True,
            hide_index=True
        )
    
    with col2:
        fig_contrib = plot_risk_contributions(
            risk_contrib['relative_contribution'],
            weights
        )
        st.plotly_chart(fig_contrib, use_container_width=True)
    
    # Alerte si concentration
    max_contrib = risk_contrib['relative_contribution'].max()
    max_asset = risk_contrib['relative_contribution'].idxmax()
    
    if max_contrib > 0.25:
        st.warning(f"""
        ⚠️ **Concentration du risque détectée**
        
        L'actif **{max_asset}** contribue à **{max_contrib:.1%}** du risque total du portefeuille.
        Envisagez de diversifier ou d'ajuster les contraintes de poids.
        """)
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # 3. VAR ET CVAR
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## 📉 Value at Risk (VaR) et CVaR")
    
    st.markdown(f"""
    **Paramètres:**
    - Niveau de confiance: **{confidence_level:.0%}**
    - Horizon: **{risk_horizon} jour(s)**
    """)
    
    # Calcul des VaR
    var_param = calculate_var_parametric(
        result['expected_return'], result['volatility'],
        confidence_level, risk_horizon
    )
    
    var_hist = calculate_var_historical(
        portfolio_returns, confidence_level, risk_horizon
    )
    
    cvar = calculate_cvar(
        portfolio_returns, confidence_level, risk_horizon
    )
    
    var_mc = calculate_var_monte_carlo(
        result['expected_return'], result['volatility'],
        confidence_level, risk_horizon
    )
    
    # Affichage
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div style='background: #E3F2FD; padding: 15px; border-radius: 10px; text-align: center;'>
            <h4 style='color: #1565C0; margin: 0;'>VaR Paramétrique</h4>
            <h2 style='color: #1E88E5; margin: 10px 0;'>{:.2%}</h2>
            <p style='color: #546E7A; font-size: 12px;'>Sous hypothèse normale</p>
        </div>
        """.format(var_param['var_pct']), unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style='background: #FFF3E0; padding: 15px; border-radius: 10px; text-align: center;'>
            <h4 style='color: #E65100; margin: 0;'>VaR Historique</h4>
            <h2 style='color: #FF9800; margin: 10px 0;'>{:.2%}</h2>
            <p style='color: #546E7A; font-size: 12px;'>Quantile empirique</p>
        </div>
        """.format(var_hist['var_pct']), unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style='background: #FFEBEE; padding: 15px; border-radius: 10px; text-align: center;'>
            <h4 style='color: #C62828; margin: 0;'>CVaR</h4>
            <h2 style='color: #F44336; margin: 10px 0;'>{:.2%}</h2>
            <p style='color: #546E7A; font-size: 12px;'>Expected Shortfall</p>
        </div>
        """.format(cvar['cvar_pct']), unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div style='background: #E8F5E9; padding: 15px; border-radius: 10px; text-align: center;'>
            <h4 style='color: #2E7D32; margin: 0;'>VaR Monte Carlo</h4>
            <h2 style='color: #4CAF50; margin: 10px 0;'>{:.2%}</h2>
            <p style='color: #546E7A; font-size: 12px;'>{:,} simulations</p>
        </div>
        """.format(var_mc['var_pct'], var_mc['n_simulations']), unsafe_allow_html=True)
    
    # Graphique de distribution avec VaR
    st.markdown("### Distribution des Rendements avec VaR/CVaR")
    fig_var = plot_var_histogram(
        portfolio_returns,
        var_hist['var_pct'],
        cvar['cvar_pct'],
        confidence_level
    )
    st.plotly_chart(fig_var, use_container_width=True)
    
    # Interprétation VaR
    if var_hist['var_pct'] > var_param['var_pct'] * 1.2:
        st.warning("""
        ⚠️ **VaR historique > VaR paramétrique**
        
        La distribution des rendements présente des queues plus épaisses que la normale.
        Privilégiez la VaR historique ou CVaR pour l'évaluation du risque.
        """)
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # 4. CAPM ET SENSIBILITÉ AU MARCHÉ
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## 📈 Sensibilité au Marché (CAPM)")
    
    # Charger le benchmark
    try:
        from core.data_loader import load_benchmark
        
        benchmark_ticker = params.get('benchmark', 'SPY')
        
        with st.spinner(f"Chargement du benchmark ({benchmark_ticker})..."):
            metadata = st.session_state.get('metadata', {})
            benchmark_prices = load_benchmark(
                benchmark_ticker,
                start_date=metadata.get('start_date'),
                end_date=metadata.get('end_date')
            )
            benchmark_returns = benchmark_prices.pct_change().dropna()
            
            # Aligner les données
            aligned = pd.concat([portfolio_returns, benchmark_returns], axis=1).dropna()
            aligned.columns = ['Portfolio', 'Benchmark']
            
            # Régression CAPM
            capm_result = capm_regression(
                aligned['Portfolio'],
                aligned['Benchmark'],
                rf=rf
            )
            
            # Décomposition
            capm_decomp = calculate_capm_decomposition(
                aligned['Portfolio'],
                aligned['Benchmark'],
                rf=rf
            )
        
        # Affichage des métriques CAPM
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            beta_color = "#F44336" if capm_result['beta'] > 1 else "#4CAF50"
            st.metric("Beta (β)", f"{capm_result['beta']:.3f}")
        
        with col2:
            alpha_color = "#4CAF50" if capm_result['alpha'] > 0 else "#F44336"
            st.metric("Alpha (α)", f"{capm_result['alpha']:.2%}")
        
        with col3:
            st.metric("R²", f"{capm_result['r_squared']:.1%}")
        
        with col4:
            st.metric("Significatif", "Oui ✅" if capm_result['is_significant'] else "Non ❌")
        
        # Décomposition du risque
        st.markdown("### Décomposition du Risque")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"""
            | Composante | Valeur |
            |------------|--------|
            | Risque Total | {capm_decomp['total_volatility']:.2%} |
            | Risque Systématique | {capm_decomp['systematic_risk']:.2%} ({capm_decomp['systematic_risk_pct']:.1f}%) |
            | Risque Spécifique | {capm_decomp['specific_risk']:.2%} ({capm_decomp['specific_risk_pct']:.1f}%) |
            """)
        
        with col2:
            # Pie chart de décomposition
            import plotly.graph_objects as go
            
            fig_risk_decomp = go.Figure(data=[go.Pie(
                labels=['Risque Systématique', 'Risque Spécifique'],
                values=[capm_decomp['systematic_risk_pct'], capm_decomp['specific_risk_pct']],
                marker_colors=['#1E88E5', '#FF9800'],
                hole=0.4
            )])
            fig_risk_decomp.update_layout(
                title="Décomposition du Risque",
                template='plotly_white',
                height=300
            )
            st.plotly_chart(fig_risk_decomp, use_container_width=True)
        
        # Interprétation CAPM
        capm_interp = interpret_capm_results(capm_result)
        
        for interp in capm_interp['interpretations']:
            st.info(interp)
        
        if capm_interp['alerts']:
            for alert in capm_interp['alerts']:
                st.warning(f"⚠️ {alert}")
        
    except Exception as e:
        st.error(f"Impossible de charger le benchmark: {str(e)}")
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # 5. DRAWDOWN
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## 📉 Analyse du Drawdown")
    
    cumulative_returns = (1 + portfolio_returns).cumprod()
    dd_results = calculate_drawdown(cumulative_returns)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Max Drawdown", f"{dd_results['max_drawdown']:.2%}")
    with col2:
        st.metric("Date du Creux", str(dd_results['max_drawdown_date'].date()) if hasattr(dd_results['max_drawdown_date'], 'date') else 'N/A')
    with col3:
        st.metric("Drawdown Actuel", f"{dd_results['current_drawdown']:.2%}")
    
    # Graphique drawdown
    fig_dd = plot_drawdown(cumulative_returns)
    st.plotly_chart(fig_dd, use_container_width=True)
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # 6. STRESS TESTS
    # ═══════════════════════════════════════════════════════════════
    if params.get('enable_stress', True):
        st.markdown("## 🔥 Stress Tests")
        
        scenarios = get_default_stress_scenarios()
        selected_scenarios = params.get('stress_scenarios', list(scenarios.keys())[:2])
        
        filtered_scenarios = {k: v for k, v in scenarios.items() if k in selected_scenarios}
        
        if filtered_scenarios:
            stress_results = stress_test_portfolio(weights, r, Sigma, filtered_scenarios)
            
            st.dataframe(
                stress_results.style.format({
                    'Rendement': '{:.2%}',
                    'Volatilité': '{:.2%}',
                    'VaR 95%': '{:.2%}',
                    'Impact': '{:.2%}'
                }).background_gradient(subset=['Impact'], cmap='RdYlGn_r'),
                use_container_width=True,
                hide_index=True
            )
            
            st.caption("*Impact négatif = perte de rendement par rapport au scénario de base*")
    
    # ═══════════════════════════════════════════════════════════════
    # 6. INDICATEURS DE PERFORMANCE AVANCÉS
    # ═══════════════════════════════════════════════════════════════
    st.markdown("---")
    st.markdown("## 📊 Indicateurs de Performance")
    
    st.markdown("""
    <div style='background: linear-gradient(135deg, #E3F2FD, #BBDEFB);
                border-radius: 12px; padding: 15px; margin-bottom: 20px;
                border-left: 4px solid #1E88E5;'>
        <strong>ℹ️ Note:</strong> Ces indicateurs sont calculés avec les données disponibles. 
        Pour des résultats plus précis basés sur les données historiques réelles, 
        consultez l'onglet <strong>Backtesting & Performance</strong>.
    </div>
    """, unsafe_allow_html=True)
    
    # Importer le module des indicateurs
    from core.performance_indicators import calculate_all_performance_indicators, format_indicators_dataframe
    
    # Récupérer les rendements du benchmark si disponibles
    benchmark_returns_data = None
    try:
        benchmark_ticker = params.get('benchmark', 'SPY')
        from core.data_loader import load_from_yfinance
        
        # Utiliser les mêmes dates que les données
        metadata = st.session_state.get('metadata', {})
        start_date = metadata.get('start_date')
        end_date = metadata.get('end_date')
        
        if start_date and end_date:
            bench_prices, _ = load_from_yfinance(
                tickers=[benchmark_ticker],
                start_date=start_date,
                end_date=end_date,
                interval=params.get('frequency', '1d')
            )
            if not bench_prices.empty:
                benchmark_returns_data = bench_prices.pct_change().dropna().iloc[:, 0]
    except:
        benchmark_returns_data = None
    
    # Calculer les indicateurs
    performance_indicators = calculate_all_performance_indicators(
        portfolio_returns,
        benchmark_returns_data,
        rf=rf,
        periods_per_year=252
    )
    
    # Stocker pour export
    st.session_state['performance_indicators'] = performance_indicators
    
    # Afficher en deux colonnes
    col1, col2 = st.columns(2)
    
    indicators_list = list(performance_indicators.items())
    mid = len(indicators_list) // 2 + len(indicators_list) % 2
    
    with col1:
        st.markdown("""
        <div style='background: white; border-radius: 12px; padding: 20px;
                    box-shadow: 0 4px 15px rgba(0,0,0,0.08);'>
        """, unsafe_allow_html=True)
        
        table_html = "<table style='width: 100%; border-collapse: collapse;'>"
        table_html += "<tr style='background: linear-gradient(135deg, #1E88E5, #1565C0);'>"
        table_html += "<th style='color: white; padding: 12px; text-align: left; border-radius: 8px 0 0 0;'>Indicateur</th>"
        table_html += "<th style='color: white; padding: 12px; text-align: right; border-radius: 0 8px 0 0;'>Valeur</th></tr>"
        
        for i, (name, value) in enumerate(indicators_list[:mid]):
            bg = "#F5F9FF" if i % 2 == 0 else "white"
            if isinstance(value, float) and not np.isnan(value):
                if 'Ratio' in name or 'Alpha' in name or 'Bêta' in name:
                    formatted = f"{value:.4f}"
                elif 'Drawdown' in name or 'Hit' in name or 'Error' in name:
                    formatted = f"{value:.2%}"
                else:
                    formatted = f"{value:.4f}"
            else:
                formatted = "N/A"
            table_html += f"<tr style='background: {bg};'><td style='padding: 10px; border-bottom: 1px solid #E3F2FD;'>{name}</td>"
            table_html += f"<td style='padding: 10px; text-align: right; border-bottom: 1px solid #E3F2FD; font-weight: 600;'>{formatted}</td></tr>"
        
        table_html += "</table></div>"
        st.markdown(table_html, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style='background: white; border-radius: 12px; padding: 20px;
                    box-shadow: 0 4px 15px rgba(0,0,0,0.08);'>
        """, unsafe_allow_html=True)
        
        table_html = "<table style='width: 100%; border-collapse: collapse;'>"
        table_html += "<tr style='background: linear-gradient(135deg, #1E88E5, #1565C0);'>"
        table_html += "<th style='color: white; padding: 12px; text-align: left; border-radius: 8px 0 0 0;'>Indicateur</th>"
        table_html += "<th style='color: white; padding: 12px; text-align: right; border-radius: 0 8px 0 0;'>Valeur</th></tr>"
        
        for i, (name, value) in enumerate(indicators_list[mid:]):
            bg = "#F5F9FF" if i % 2 == 0 else "white"
            if isinstance(value, float) and not np.isnan(value):
                if 'Ratio' in name or 'Alpha' in name or 'Bêta' in name:
                    formatted = f"{value:.4f}"
                elif 'Drawdown' in name or 'Hit' in name or 'Error' in name:
                    formatted = f"{value:.2%}"
                else:
                    formatted = f"{value:.4f}"
            else:
                formatted = "N/A"
            table_html += f"<tr style='background: {bg};'><td style='padding: 10px; border-bottom: 1px solid #E3F2FD;'>{name}</td>"
            table_html += f"<td style='padding: 10px; text-align: right; border-bottom: 1px solid #E3F2FD; font-weight: 600;'>{formatted}</td></tr>"
        
        table_html += "</table></div>"
        st.markdown(table_html, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # 7. SYNTHÈSE ET RECOMMANDATIONS
    # ═══════════════════════════════════════════════════════════════
    st.markdown("""
    <div style='background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                padding: 20px 25px; border-radius: 12px; margin: 20px 0;
                box-shadow: 0 4px 20px rgba(30, 136, 229, 0.3);'>
        <div style='display: flex; align-items: center;'>
            <span style='font-size: 28px; margin-right: 15px;'>💬</span>
            <div>
                <h3 style='color: white; margin: 0;'>Synthèse de l'Analyse du Risque</h3>
                <p style='color: #B0BEC5; margin: 5px 0 0 0; font-size: 14px;'>
                    Évaluation globale et recommandations
                </p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Stocker les résultats de risque
    st.session_state['risk_results'] = {
        'var_parametric': var_param,
        'var_historical': var_hist,
        'cvar': cvar,
        'var_monte_carlo': var_mc,
        'risk_contributions': risk_contrib,
        'drawdown': dd_results
    }
    st.session_state['risk_analyzed'] = True
    
    risk_interp = interpret_risk_analysis(st.session_state['risk_results'])
    
    # Indicateur de niveau de risque global
    var_pct = var_param.get('var_pct', 0) if var_param else 0
    cvar_pct = cvar.get('cvar_pct', 0) if cvar else 0
    max_dd = dd_results.get('max_drawdown', 0) if dd_results else 0
    
    risk_score = 0
    if var_pct > 0.05: risk_score += 2
    elif var_pct > 0.03: risk_score += 1
    if cvar_pct > 0.07: risk_score += 2
    elif cvar_pct > 0.04: risk_score += 1
    if abs(max_dd) > 0.25: risk_score += 2
    elif abs(max_dd) > 0.15: risk_score += 1
    
    if risk_score >= 4:
        risk_level = ("ÉLEVÉ", "🔴", "#F44336")
    elif risk_score >= 2:
        risk_level = ("MODÉRÉ", "🟠", "#FF9800")
    else:
        risk_level = ("FAIBLE", "🟢", "#4CAF50")
    
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, {risk_level[2]}22, {risk_level[2]}11);
                border: 2px solid {risk_level[2]}; border-radius: 15px; padding: 25px;
                text-align: center; margin: 20px 0;'>
        <div style='font-size: 48px; margin-bottom: 10px;'>{risk_level[1]}</div>
        <div style='font-size: 20px; font-weight: 700; color: {risk_level[2]};'>
            NIVEAU DE RISQUE: {risk_level[0]}
        </div>
        <div style='margin-top: 20px; display: flex; justify-content: space-around;'>
            <div style='text-align: center;'>
                <div style='color: #78909C; font-size: 11px; text-transform: uppercase;'>VaR (95%)</div>
                <div style='font-weight: 600; font-size: 18px; color: #37474F;'>{var_pct:.2%}</div>
            </div>
            <div style='text-align: center;'>
                <div style='color: #78909C; font-size: 11px; text-transform: uppercase;'>CVaR</div>
                <div style='font-weight: 600; font-size: 18px; color: #37474F;'>{cvar_pct:.2%}</div>
            </div>
            <div style='text-align: center;'>
                <div style='color: #78909C; font-size: 11px; text-transform: uppercase;'>Max Drawdown</div>
                <div style='font-weight: 600; font-size: 18px; color: #37474F;'>{max_dd:.2%}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Interprétations
    if risk_interp.get('interpretations'):
        interp_html = "".join([f"<li style='margin: 8px 0;'>{interp}</li>" for interp in risk_interp['interpretations']])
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
    
    # Alertes
    if risk_interp.get('alerts'):
        alerts_html = "".join([f"<li style='margin: 8px 0;'>⚠️ {alert}</li>" for alert in risk_interp['alerts']])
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
    
    # Recommandations
    if risk_interp.get('recommendations'):
        recs_items = ""
        for i, rec in enumerate(risk_interp['recommendations'], 1):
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
    
    # ═══════════════════════════════════════════════════════════════
    # BOUTONS DE TÉLÉCHARGEMENT
    # ═══════════════════════════════════════════════════════════════
    from reporting.section_reports import render_download_buttons
    
    export_data = {
        'risk_results': st.session_state.get('risk_results', {}),
        'performance_indicators': st.session_state.get('performance_indicators', {})
    }
    render_download_buttons("Analyse du Risque", export_data)

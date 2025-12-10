"""
PortfoliOptimiz - Onglet Backtesting & Performance
Simulation temporelle et mesure de performance ex post
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from core.backtesting import (
    run_backtest, run_benchmark_comparison,
    rolling_backtest, calculate_turnover,
    calculate_yearly_returns, calculate_monthly_returns,
    analyze_drawdowns, backtest_summary_report
)
from core.performance import (
    calculate_all_performance_metrics,
    format_performance_table
)
from core.plotting import (
    plot_backtest_results, plot_drawdown,
    plot_rolling_metrics
)
from core.interpretation import interpret_backtest_results


def render_backtesting(params):
    """
    Affiche la page de backtesting et performance.
    """
    st.markdown("""
    <div style='background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                padding: 20px 25px; border-radius: 12px; margin-bottom: 20px;
                box-shadow: 0 4px 20px rgba(30, 136, 229, 0.3);'>
        <h2 style='color: white; margin: 0;'>📉 Backtesting</h2>
        <p style='color: #B0BEC5; margin: 5px 0 0 0;'>Test des stratégies sur des données historiques</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Vérification des prérequis
    if not st.session_state.get('data_loaded'):
        st.warning("⚠️ Veuillez d'abord charger des données.")
        return
    
    prices = st.session_state['prices']
    
    # ═══════════════════════════════════════════════════════════════
    # 1. PARAMÈTRES DE BACKTEST
    # ═══════════════════════════════════════════════════════════════
    st.markdown("## ⚙️ Paramètres du Backtest")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        strategy = st.selectbox(
            "Stratégie à tester",
            options=['mvp', 'max_sharpe', 'utility', 'equal_weight'],
            format_func=lambda x: {
                'mvp': '🛡️ Variance Minimale (MVP)',
                'max_sharpe': '📈 Max Sharpe',
                'utility': '⚖️ Utilité Quadratique',
                'equal_weight': '📊 Équipondéré'
            }.get(x, x)
        )
    
    with col2:
        rebalance_freq = st.selectbox(
            "Fréquence de rebalancement",
            options=['M', 'Q', 'Y'],
            format_func=lambda x: {
                'M': 'Mensuelle',
                'Q': 'Trimestrielle',
                'Y': 'Annuelle'
            }.get(x, x),
            index=0
        )
    
    with col3:
        estimation_window = st.slider(
            "Fenêtre d'estimation (jours)",
            min_value=60,
            max_value=504,
            value=params.get('estimation_window', 252),
            step=21
        )
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        initial_capital = st.number_input(
            "Capital initial (€)",
            min_value=1000,
            max_value=10000000,
            value=100000,
            step=10000
        )
    
    with col2:
        transaction_cost = st.number_input(
            "Coût de transaction (%)",
            min_value=0.0,
            max_value=1.0,
            value=params.get('transaction_cost', 0.001) * 100,
            step=0.05
        ) / 100
    
    with col3:
        rf = params.get('rf', 0.03)
        st.metric("Taux sans risque", f"{rf:.2%}")
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════
    # 2. EXÉCUTION DU BACKTEST
    # ═══════════════════════════════════════════════════════════════
    if st.button("🚀 Lancer le Backtest", type="primary"):
        with st.spinner("Exécution du backtest en cours... Cela peut prendre quelques instants."):
            try:
                phi = params.get('phi', 3.0)
                allow_short = params.get('allow_short', False)
                
                backtest_results = run_backtest(
                    prices=prices,
                    strategy=strategy,
                    rebalance_freq=rebalance_freq,
                    estimation_window=estimation_window,
                    rf=rf,
                    phi=phi,
                    allow_short=allow_short,
                    transaction_cost=transaction_cost,
                    initial_capital=initial_capital
                )
                
                st.session_state['backtest_results'] = backtest_results
                st.session_state['backtest_done'] = True
                
                st.success("✅ Backtest terminé avec succès!")
                
            except Exception as e:
                st.error(f"❌ Erreur lors du backtest: {str(e)}")
                return
    
    # ═══════════════════════════════════════════════════════════════
    # 3. RÉSULTATS DU BACKTEST
    # ═══════════════════════════════════════════════════════════════
    if st.session_state.get('backtest_done'):
        backtest = st.session_state['backtest_results']
        metrics = backtest['metrics']
        
        st.markdown("## 📊 Résultats du Backtest")
        
        # Métriques principales
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Valeur Finale",
                f"{backtest['final_value']:,.0f} €",
                delta=f"{backtest['total_return']:.1%}"
            )
        
        with col2:
            st.metric(
                "Rendement Annualisé",
                f"{metrics['annualized_return']:.2%}"
            )
        
        with col3:
            st.metric(
                "Volatilité Annualisée",
                f"{metrics['annualized_volatility']:.2%}"
            )
        
        with col4:
            st.metric(
                "Ratio de Sharpe",
                f"{metrics['sharpe_ratio']:.3f}"
            )
        
        # Deuxième ligne de métriques
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Ratio de Sortino",
                f"{metrics['sortino_ratio']:.3f}"
            )
        
        with col2:
            st.metric(
                "Ratio de Calmar",
                f"{metrics['calmar_ratio']:.3f}"
            )
        
        with col3:
            max_dd = metrics['max_drawdown']
            if isinstance(max_dd, dict):
                st.metric("Max Drawdown", f"{max_dd['max_drawdown']:.2%}")
            else:
                st.metric("Max Drawdown", f"{max_dd:.2%}")
        
        with col4:
            st.metric(
                "Hit Ratio",
                f"{metrics['hit_ratio']:.1f}%"
            )
        
        st.markdown("---")
        
        # ═══════════════════════════════════════════════════════════════
        # 4. COURBE DE PERFORMANCE
        # ═══════════════════════════════════════════════════════════════
        st.markdown("### 📈 Performance Cumulative")
        
        # Charger le benchmark pour comparaison
        try:
            from core.data_loader import load_benchmark
            
            benchmark_ticker = params.get('benchmark', 'SPY')
            metadata = st.session_state.get('metadata', {})
            
            benchmark_prices = load_benchmark(
                benchmark_ticker,
                start_date=metadata.get('start_date'),
                end_date=metadata.get('end_date')
            )
            
            # Aligner avec les dates du backtest
            aligned_benchmark = benchmark_prices.reindex(backtest['values'].index).ffill()
            
            fig_perf = plot_backtest_results(
                backtest['values'],
                aligned_benchmark
            )
            st.plotly_chart(fig_perf, use_container_width=True)
            
        except Exception:
            fig_perf = plot_backtest_results(backtest['values'])
            st.plotly_chart(fig_perf, use_container_width=True)
        
        # ═══════════════════════════════════════════════════════════════
        # 5. ANALYSE DU DRAWDOWN
        # ═══════════════════════════════════════════════════════════════
        st.markdown("### 📉 Analyse du Drawdown")
        
        cumulative = backtest['values'] / backtest['values'].iloc[0]
        fig_dd = plot_drawdown(cumulative)
        st.plotly_chart(fig_dd, use_container_width=True)
        
        # Top drawdowns
        st.markdown("#### Principaux Drawdowns")
        top_dd = analyze_drawdowns(backtest['returns'], top_n=5)
        
        if len(top_dd) > 0:
            st.dataframe(
                top_dd.style.format({
                    'Depth': '{:.2%}'
                }),
                use_container_width=True,
                hide_index=True
            )
        
        st.markdown("---")
        
        # ═══════════════════════════════════════════════════════════════
        # 6. RENDEMENTS PAR PÉRIODE
        # ═══════════════════════════════════════════════════════════════
        st.markdown("### 📅 Rendements par Période")
        
        tab1, tab2 = st.tabs(["Annuels", "Mensuels"])
        
        with tab1:
            yearly = calculate_yearly_returns(backtest['returns'])
            
            import plotly.express as px
            fig_yearly = px.bar(
                yearly,
                x='Year',
                y='Return',
                color='Return',
                color_continuous_scale=['#F44336', '#FFEB3B', '#4CAF50'],
                color_continuous_midpoint=0
            )
            fig_yearly.update_layout(
                title="Rendements Annuels",
                yaxis_tickformat='.1%',
                template='plotly_white'
            )
            st.plotly_chart(fig_yearly, use_container_width=True)
        
        with tab2:
            monthly = calculate_monthly_returns(backtest['returns'])
            
            # Heatmap des rendements mensuels
            import plotly.graph_objects as go
            
            fig_monthly = go.Figure(data=go.Heatmap(
                z=monthly.values * 100,
                x=monthly.columns,
                y=monthly.index,
                colorscale='RdYlGn',
                zmid=0,
                text=np.round(monthly.values * 100, 1),
                texttemplate='%{text:.1f}%',
                textfont={"size": 10}
            ))
            fig_monthly.update_layout(
                title="Rendements Mensuels (%)",
                template='plotly_white',
                height=400
            )
            st.plotly_chart(fig_monthly, use_container_width=True)
        
        st.markdown("---")
        
        # ═══════════════════════════════════════════════════════════════
        # 7. ÉVOLUTION DES POIDS
        # ═══════════════════════════════════════════════════════════════
        st.markdown("### ⚖️ Évolution des Allocations")
        
        weights_history = backtest['weights_history']
        
        import plotly.graph_objects as go
        
        fig_weights_hist = go.Figure()
        
        for col in weights_history.columns:
            fig_weights_hist.add_trace(go.Scatter(
                x=weights_history.index,
                y=weights_history[col],
                name=col,
                mode='lines',
                stackgroup='one'
            ))
        
        fig_weights_hist.update_layout(
            title="Évolution des Poids du Portefeuille",
            yaxis_title="Poids",
            yaxis_tickformat='.0%',
            template='plotly_white',
            hovermode='x unified'
        )
        st.plotly_chart(fig_weights_hist, use_container_width=True)
        
        # Turnover
        turnover = calculate_turnover(weights_history)
        avg_turnover = turnover.mean()
        
        st.metric("Turnover Moyen par Rebalancement", f"{avg_turnover:.1%}")
        
        st.markdown("---")
        
        # ═══════════════════════════════════════════════════════════════
        # 8. MÉTRIQUES ROULANTES
        # ═══════════════════════════════════════════════════════════════
        st.markdown("### 📊 Métriques Roulantes")
        
        fig_rolling = plot_rolling_metrics(backtest['returns'], window=60)
        st.plotly_chart(fig_rolling, use_container_width=True)
        
        st.markdown("---")
        
        # ═══════════════════════════════════════════════════════════════
        # 9. TABLEAU RÉCAPITULATIF
        # ═══════════════════════════════════════════════════════════════
        st.markdown("### 📋 Tableau Récapitulatif")
        
        perf_table = format_performance_table(metrics)
        st.dataframe(perf_table, use_container_width=True, hide_index=True)
        
        st.markdown("---")
        
        # ═══════════════════════════════════════════════════════════════
        # 10. INTERPRÉTATIONS
        # ═══════════════════════════════════════════════════════════════
        st.markdown("### 💬 Interprétations")
        
        interpretation = interpret_backtest_results(metrics)
        
        for interp in interpretation['interpretations']:
            st.info(interp)
        
        if interpretation['alerts']:
            for alert in interpretation['alerts']:
                st.warning(f"⚠️ {alert}")
        
        if interpretation['recommendations']:
            st.markdown("**Recommandations:**")
            for rec in interpretation['recommendations']:
                st.markdown(f"- {rec}")
        
        st.markdown("---")
        
        # ═══════════════════════════════════════════════════════════════
        # RAPPORT COMPLET PROFESSIONNEL
        # ═══════════════════════════════════════════════════════════════
        st.markdown("### 📄 Rapport Complet de Backtest")
        
        with st.expander("📊 Voir le rapport détaillé", expanded=False):
            # Extraire les données pour le rapport
            max_dd = metrics.get('max_drawdown', {})
            if isinstance(max_dd, dict):
                max_dd_value = max_dd.get('max_drawdown', 0)
                max_dd_duration = max_dd.get('duration', 'N/A')
                peak_date = max_dd.get('peak_date', 'N/A')
                trough_date = max_dd.get('trough_date', 'N/A')
            else:
                max_dd_value = float(max_dd) if max_dd else 0
                max_dd_duration = 'N/A'
                peak_date = 'N/A'
                trough_date = 'N/A'
            
            # Formater les dates
            if hasattr(peak_date, 'strftime'):
                peak_date_str = peak_date.strftime('%d/%m/%Y')
            else:
                peak_date_str = str(peak_date)
            if hasattr(trough_date, 'strftime'):
                trough_date_str = trough_date.strftime('%d/%m/%Y')
            else:
                trough_date_str = str(trough_date)
            
            # Statistiques des rendements
            returns_data = backtest['returns']
            if len(returns_data) > 0:
                best_day = returns_data.max() * 100
                worst_day = returns_data.min() * 100
                positive_days = (returns_data > 0).sum()
                negative_days = (returns_data < 0).sum()
                total_days = len(returns_data)
                avg_positive = returns_data[returns_data > 0].mean() * 100 if positive_days > 0 else 0
                avg_negative = returns_data[returns_data < 0].mean() * 100 if negative_days > 0 else 0
            else:
                best_day = worst_day = avg_positive = avg_negative = 0
                positive_days = negative_days = total_days = 0
            
            # Évaluations
            sharpe = metrics.get('sharpe_ratio', 0)
            if sharpe > 1.5:
                sharpe_eval = "🌟 Excellent"
                sharpe_color = "green"
            elif sharpe > 1.0:
                sharpe_eval = "✅ Très Bon"
                sharpe_color = "green"
            elif sharpe > 0.5:
                sharpe_eval = "👍 Correct"
                sharpe_color = "orange"
            elif sharpe > 0:
                sharpe_eval = "⚠️ Faible"
                sharpe_color = "orange"
            else:
                sharpe_eval = "❌ Négatif"
                sharpe_color = "red"
            
            if abs(max_dd_value) < 0.10:
                dd_eval = "✅ Faible"
            elif abs(max_dd_value) < 0.20:
                dd_eval = "⚠️ Modéré"
            elif abs(max_dd_value) < 0.30:
                dd_eval = "⚠️ Élevé"
            else:
                dd_eval = "❌ Très Élevé"
            
            strategy_display = {
                'mvp': 'Variance Minimale (MVP)',
                'max_sharpe': 'Maximum Sharpe',
                'utility': 'Utilité Quadratique',
                'equal_weight': 'Équipondéré'
            }.get(backtest['strategy'], backtest['strategy'].upper())
            
            # Affichage Markdown professionnel
            st.markdown(f"""
## 📈 Rapport de Performance - {strategy_display}

---

### 🎯 Résumé Exécutif

| Métrique | Valeur | Évaluation |
|:---------|-------:|:-----------|
| **Rendement Total** | `{backtest['total_return']:.2%}` | {'🟢' if backtest['total_return'] > 0 else '🔴'} |
| **Rendement Annualisé** | `{metrics.get('annualized_return', 0):.2%}` | {'🟢' if metrics.get('annualized_return', 0) > 0.08 else '🟡' if metrics.get('annualized_return', 0) > 0 else '🔴'} |
| **Volatilité Annualisée** | `{metrics.get('annualized_volatility', 0):.2%}` | {'🟢' if metrics.get('annualized_volatility', 0) < 0.15 else '🟡' if metrics.get('annualized_volatility', 0) < 0.25 else '🔴'} |
| **Ratio de Sharpe** | `{sharpe:.3f}` | {sharpe_eval} |
| **Max Drawdown** | `{max_dd_value:.2%}` | {dd_eval} |
| **Valeur Finale** | `{backtest.get('final_value', 0):,.0f} €` | - |

---

### 📊 Métriques de Performance Détaillées

#### Rendement
| Indicateur | Valeur |
|:-----------|-------:|
| Rendement Total | {backtest['total_return']:.2%} |
| Rendement Annualisé | {metrics.get('annualized_return', 0):.2%} |
| Meilleur Jour | +{best_day:.2f}% |
| Pire Jour | {worst_day:.2f}% |
| Gain Moyen (jours +) | +{avg_positive:.2f}% |
| Perte Moyenne (jours -) | {avg_negative:.2f}% |

#### Risque
| Indicateur | Valeur |
|:-----------|-------:|
| Volatilité Annualisée | {metrics.get('annualized_volatility', 0):.2%} |
| Maximum Drawdown | {max_dd_value:.2%} |
| Durée Max Drawdown | {max_dd_duration} jours |
| Début Drawdown | {peak_date_str} |
| Point Bas | {trough_date_str} |

#### Ratios Ajustés au Risque
| Ratio | Valeur | Interprétation |
|:------|-------:|:---------------|
| **Sharpe** | {metrics.get('sharpe_ratio', 0):.3f} | {sharpe_eval} |
| **Sortino** | {metrics.get('sortino_ratio', 0):.3f} | {'Bon' if metrics.get('sortino_ratio', 0) > 1 else 'Acceptable' if metrics.get('sortino_ratio', 0) > 0.5 else 'Faible'} |
| **Calmar** | {metrics.get('calmar_ratio', 0):.3f} | {'Bon' if metrics.get('calmar_ratio', 0) > 1 else 'Acceptable' if metrics.get('calmar_ratio', 0) > 0.5 else 'Faible'} |
| **Omega** | {metrics.get('omega_ratio', 0):.3f} | {'Bon' if metrics.get('omega_ratio', 0) > 1.5 else 'Acceptable'} |

---

### 📈 Statistiques de Trading

| Statistique | Valeur |
|:------------|-------:|
| **Hit Ratio** | {metrics.get('hit_ratio', 0):.1f}% |
| Jours Positifs | {positive_days} ({positive_days/total_days*100:.1f}%) |
| Jours Négatifs | {negative_days} ({negative_days/total_days*100:.1f}%) |
| Total Observations | {total_days} |
| Nombre de Rebalancings | {backtest.get('n_rebalances', 0)} |
| Ratio Gain/Perte | {metrics.get('gain_loss_ratio', 0):.2f} |

---

### 💡 Analyse Qualitative

""")
            
            # Analyse qualitative dynamique
            analyses = []
            
            ann_return = metrics.get('annualized_return', 0)
            if ann_return > 0.15:
                analyses.append("✅ **Performance exceptionnelle**: Le rendement annualisé dépasse 15%, indiquant une stratégie très performante.")
            elif ann_return > 0.08:
                analyses.append("✅ **Bonne performance**: Le rendement annualisé entre 8% et 15% est satisfaisant pour un portefeuille diversifié.")
            elif ann_return > 0:
                analyses.append("⚠️ **Performance modeste**: Le rendement positif mais inférieur à 8% suggère un potentiel d'amélioration.")
            else:
                analyses.append("❌ **Performance négative**: La stratégie a généré des pertes sur la période - révision nécessaire.")
            
            if sharpe > 1:
                analyses.append("✅ **Excellent rapport rendement/risque**: Un Sharpe > 1 indique que le rendement compense largement le risque pris.")
            elif sharpe > 0.5:
                analyses.append("👍 **Rapport rendement/risque acceptable**: Le Sharpe entre 0.5 et 1 est dans la moyenne du marché.")
            else:
                analyses.append("⚠️ **Rapport rendement/risque à améliorer**: Un Sharpe < 0.5 suggère une prise de risque insuffisamment rémunérée.")
            
            if abs(max_dd_value) > 0.25:
                analyses.append("⚠️ **Attention au risque de perte**: Le drawdown maximum dépasse 25%, ce qui peut être difficile à supporter psychologiquement.")
            elif abs(max_dd_value) < 0.10:
                analyses.append("✅ **Bonne maîtrise du risque**: Le drawdown maximum inférieur à 10% témoigne d'une gestion prudente.")
            
            if metrics.get('hit_ratio', 0) > 55:
                analyses.append("✅ **Consistance positive**: Plus de 55% de jours gagnants indique une stratégie régulière.")
            
            for analysis in analyses:
                st.markdown(analysis)
            
            st.markdown("---")
            st.markdown(f"*Rapport généré par PortfoliOptimiz*")
        
        # Boutons d'export
        col_export1, col_export2, col_export3 = st.columns(3)
        
        # Générer le rapport texte pour export
        report_txt = backtest_summary_report(backtest)
        
        # Générer le rapport Markdown pour export
        report_md = f"""# Rapport de Backtest - {backtest['strategy'].upper()}

## Résumé
- **Stratégie**: {backtest['strategy'].upper()}
- **Rendement Total**: {backtest['total_return']:.2%}
- **Rendement Annualisé**: {metrics.get('annualized_return', 0):.2%}
- **Volatilité**: {metrics.get('annualized_volatility', 0):.2%}
- **Ratio de Sharpe**: {metrics.get('sharpe_ratio', 0):.3f}
- **Max Drawdown**: {max_dd_value:.2%}
- **Valeur Finale**: {backtest.get('final_value', 0):,.0f} €

## Ratios de Performance
| Ratio | Valeur |
|-------|--------|
| Sharpe | {metrics.get('sharpe_ratio', 0):.3f} |
| Sortino | {metrics.get('sortino_ratio', 0):.3f} |
| Calmar | {metrics.get('calmar_ratio', 0):.3f} |
| Omega | {metrics.get('omega_ratio', 0):.3f} |
| Hit Ratio | {metrics.get('hit_ratio', 0):.1f}% |

## Statistiques
- Jours positifs: {positive_days} ({positive_days/max(total_days,1)*100:.1f}%)
- Jours négatifs: {negative_days} ({negative_days/max(total_days,1)*100:.1f}%)
- Meilleur jour: +{best_day:.2f}%
- Pire jour: {worst_day:.2f}%
- Rebalancings: {backtest.get('n_rebalances', 0)}

---
*Généré par PortfoliOptimiz*
"""
        
        with col_export1:
            st.download_button(
                label="📥 Export TXT",
                data=report_txt,
                file_name=f"rapport_backtest_{backtest['strategy']}.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        with col_export2:
            st.download_button(
                label="📥 Export Markdown",
                data=report_md,
                file_name=f"rapport_backtest_{backtest['strategy']}.md",
                mime="text/markdown",
                use_container_width=True
            )
        
        with col_export3:
            # Export CSV des métriques
            metrics_df = pd.DataFrame([{
                'Métrique': k,
                'Valeur': str(v) if isinstance(v, dict) else v
            } for k, v in metrics.items()])
            
            st.download_button(
                label="📥 Export CSV",
                data=metrics_df.to_csv(index=False),
                file_name=f"metriques_backtest_{backtest['strategy']}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        # ═══════════════════════════════════════════════════════════════
        # 11. COMPARAISON DE STRATÉGIES
        # ═══════════════════════════════════════════════════════════════
        st.markdown("---")
        st.markdown("### 🔄 Comparaison des Stratégies")
        
        if st.button("📊 Comparer toutes les stratégies"):
            with st.spinner("Exécution des backtests comparatifs..."):
                try:
                    # Récupérer les paramètres depuis params et session_state
                    benchmark_ticker = params.get('benchmark', 'SPY')
                    metadata = st.session_state.get('metadata', {})
                    allow_short_cmp = params.get('allow_short', False)
                    rf_cmp = params.get('rf', 0.03)
                    
                    # Charger le benchmark avec les dates des prix du portefeuille
                    start_date = prices.index.min()
                    end_date = prices.index.max()
                    
                    try:
                        benchmark_prices = load_benchmark(
                            benchmark_ticker,
                            start_date=start_date,
                            end_date=end_date
                        )
                        
                        # Vérifier que le benchmark a des données
                        if benchmark_prices is None or len(benchmark_prices) == 0:
                            raise ValueError("Benchmark vide")
                            
                        # S'assurer que c'est une Series
                        if isinstance(benchmark_prices, pd.DataFrame):
                            benchmark_prices = benchmark_prices.iloc[:, 0]
                        
                        # Aligner avec les dates des prix
                        benchmark_prices = benchmark_prices.dropna()
                        
                    except Exception as e:
                        st.warning(f"⚠️ Impossible de charger le benchmark {benchmark_ticker}. Comparaison sans benchmark.")
                        benchmark_prices = None
                    
                    # Comparer les stratégies
                    results = []
                    strategies_to_compare = ['mvp', 'max_sharpe', 'equal_weight']
                    
                    # Ajouter le benchmark si disponible
                    if benchmark_prices is not None and len(benchmark_prices) > 50:
                        benchmark_returns = benchmark_prices.pct_change().dropna()
                        if len(benchmark_returns) > 0:
                            from core.performance import calculate_all_performance_metrics
                            bench_metrics = calculate_all_performance_metrics(benchmark_returns)
                            
                            max_dd_bench = bench_metrics.get('max_drawdown', {})
                            if isinstance(max_dd_bench, dict):
                                max_dd_val = max_dd_bench.get('max_drawdown', 0)
                            else:
                                max_dd_val = float(max_dd_bench) if max_dd_bench else 0
                            
                            results.append({
                                'Strategy': f'Benchmark ({benchmark_ticker})',
                                'Return': bench_metrics.get('annualized_return', 0),
                                'Volatility': bench_metrics.get('annualized_volatility', 0),
                                'Sharpe': bench_metrics.get('sharpe_ratio', 0),
                                'Max DD': max_dd_val,
                                'Sortino': bench_metrics.get('sortino_ratio', 0)
                            })
                    
                    # Exécuter les backtests pour chaque stratégie
                    for strat in strategies_to_compare:
                        try:
                            bt_result = run_backtest(
                                prices=prices,
                                strategy=strat,
                                rebalance_freq=rebalance_freq,
                                estimation_window=estimation_window,
                                rf=rf_cmp,
                                allow_short=allow_short_cmp,
                                transaction_cost=transaction_cost,
                                initial_capital=initial_capital
                            )
                            
                            bt_metrics = bt_result['metrics']
                            max_dd = bt_metrics.get('max_drawdown', {})
                            if isinstance(max_dd, dict):
                                max_dd_val = max_dd.get('max_drawdown', 0)
                            else:
                                max_dd_val = float(max_dd) if max_dd else 0
                            
                            strategy_names = {
                                'mvp': '🛡️ MVP',
                                'max_sharpe': '📈 Max Sharpe',
                                'equal_weight': '⚖️ Équipondéré'
                            }
                            
                            results.append({
                                'Strategy': strategy_names.get(strat, strat.upper()),
                                'Return': bt_metrics.get('annualized_return', 0),
                                'Volatility': bt_metrics.get('annualized_volatility', 0),
                                'Sharpe': bt_metrics.get('sharpe_ratio', 0),
                                'Max DD': max_dd_val,
                                'Sortino': bt_metrics.get('sortino_ratio', 0)
                            })
                        except Exception as strat_error:
                            st.warning(f"⚠️ Erreur pour {strat}: {str(strat_error)}")
                    
                    if len(results) > 0:
                        comparison_df = pd.DataFrame(results)
                        
                        st.dataframe(
                            comparison_df.style.format({
                                'Return': '{:.2%}',
                                'Volatility': '{:.2%}',
                                'Sharpe': '{:.3f}',
                                'Max DD': '{:.2%}',
                                'Sortino': '{:.3f}'
                            }).background_gradient(subset=['Sharpe'], cmap='Greens'),
                            use_container_width=True,
                            hide_index=True
                        )
                        
                        # Identifier la meilleure stratégie
                        best_sharpe_idx = comparison_df['Sharpe'].idxmax()
                        best_strategy = comparison_df.loc[best_sharpe_idx, 'Strategy']
                        best_sharpe = comparison_df.loc[best_sharpe_idx, 'Sharpe']
                        
                        st.success(f"🏆 Meilleure stratégie (Sharpe): **{best_strategy}** avec un ratio de {best_sharpe:.3f}")
                    else:
                        st.error("❌ Aucune stratégie n'a pu être évaluée.")
                    
                except Exception as e:
                    st.error(f"Erreur lors de la comparaison: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())
        
        # ═══════════════════════════════════════════════════════════════
        # BOUTONS DE TÉLÉCHARGEMENT
        # ═══════════════════════════════════════════════════════════════
        from reporting.section_reports import render_download_buttons
        
        export_data = {
            'backtest_results': st.session_state.get('backtest_results', {})
        }
        render_download_buttons("Backtesting", export_data)

"""
PortfoliOptimiz - Onglet Accueil
Page d'accueil professionnelle avec présentation et théorie complète
"""

import streamlit as st
from assets.styles import entete_app

def render_accueil():
    """Affiche la page d'accueil de l'application."""
    
    # Hero Section
    entete_app()
    
    # Section Présentation
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.markdown("""
        <div style='background: white; border-radius: 16px; padding: 30px;
                    box-shadow: 0 8px 30px rgba(0,0,0,0.08); border: 1px solid #E3F2FD;'>
            <h3 style='color: #1565C0; margin-top: 0; display: flex; align-items: center; gap: 10px;'>
                <span style='font-size: 28px;'>🎯</span> Présentation
            </h3>
            <p style='color: #455A64; line-height: 1.8; font-size: 15px;'>
                <strong>PortfoliOptimiz v2.0</strong> est une application interactive dédiée à la 
                <strong style='color: #1E88E5;'>gestion quantitative de portefeuille</strong> selon la théorie moderne 
                du portefeuille de <strong>Harry Markowitz</strong> et ses extensions contemporaines.
            </p>
            <div style='margin-top: 20px;'>
                <div style='display: flex; align-items: center; margin: 12px 0; padding: 12px;
                            background: linear-gradient(135deg, #E3F2FD, #BBDEFB); border-radius: 10px;'>
                    <span style='background: #1E88E5; color: white; padding: 10px; border-radius: 10px; 
                                margin-right: 15px; font-size: 20px;'>📊</span>
                    <span style='color: #1565C0;'><strong>Charger et analyser</strong> des données (Yahoo Finance, CSV)</span>
                </div>
                <div style='display: flex; align-items: center; margin: 12px 0; padding: 12px;
                            background: linear-gradient(135deg, #E8F5E9, #C8E6C9); border-radius: 10px;'>
                    <span style='background: #4CAF50; color: white; padding: 10px; border-radius: 10px; 
                                margin-right: 15px; font-size: 20px;'>📈</span>
                    <span style='color: #2E7D32;'><strong>Optimiser</strong> des portefeuilles (MVP, Max Sharpe, Utilité)</span>
                </div>
                <div style='display: flex; align-items: center; margin: 12px 0; padding: 12px;
                            background: linear-gradient(135deg, #FFF3E0, #FFE0B2); border-radius: 10px;'>
                    <span style='background: #FF9800; color: white; padding: 10px; border-radius: 10px; 
                                margin-right: 15px; font-size: 20px;'>⚠️</span>
                    <span style='color: #E65100;'><strong>Évaluer le risque</strong> (VaR, CVaR, indicateurs avancés)</span>
                </div>
                <div style='display: flex; align-items: center; margin: 12px 0; padding: 12px;
                            background: linear-gradient(135deg, #F3E5F5, #E1BEE7); border-radius: 10px;'>
                    <span style='background: #9C27B0; color: white; padding: 10px; border-radius: 10px; 
                                margin-right: 15px; font-size: 20px;'>📉</span>
                    <span style='color: #6A1B9A;'><strong>Valider</strong> par backtest et exporter des rapports PDF</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style='background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                    border-radius: 16px; padding: 30px; color: white;
                    box-shadow: 0 8px 30px rgba(30, 136, 229, 0.3);'>
            <h3 style='color: white; margin-top: 0;'>👥 Public Cible</h3>
            <div style='background: rgba(255,255,255,0.15); padding: 15px; border-radius: 12px; margin: 12px 0;'>
                <div style='font-size: 28px; margin-bottom: 8px;'>📚</div>
                <div style='font-weight: 700;'>Étudiants en Finance</div>
                <div style='font-size: 12px; opacity: 0.9;'>Apprentissage de la théorie moderne</div>
            </div>
            <div style='background: rgba(255,255,255,0.15); padding: 15px; border-radius: 12px; margin: 12px 0;'>
                <div style='font-size: 28px; margin-bottom: 8px;'>💼</div>
                <div style='font-weight: 700;'>Analystes Quantitatifs</div>
                <div style='font-size: 12px; opacity: 0.9;'>Outils d'analyse avancés</div>
            </div>
            <div style='background: rgba(255,255,255,0.15); padding: 15px; border-radius: 12px; margin: 12px 0;'>
                <div style='font-size: 28px; margin-bottom: 8px;'>🏦</div>
                <div style='font-weight: 700;'>Gestionnaires</div>
                <div style='font-size: 12px; opacity: 0.9;'>Optimisation et suivi</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Workflow visuel
    st.markdown("""
    <div style='background: linear-gradient(135deg, #F8FAFF 0%, #E3F2FD 100%);
                border-radius: 20px; padding: 30px; margin: 20px 0;
                box-shadow: 0 4px 20px rgba(0,0,0,0.05);'>
        <h3 style='color: #1565C0; text-align: center; margin-bottom: 30px;'>
            📋 Workflow de l'Analyse Quantitative
        </h3>
        <div style='display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;'>
            <div style='text-align: center; flex: 1; min-width: 90px;'>
                <div style='background: linear-gradient(135deg, #1E88E5, #1565C0); width: 60px; height: 60px;
                            border-radius: 50%; display: flex; align-items: center; justify-content: center;
                            margin: 0 auto 10px; color: white; font-size: 24px;
                            box-shadow: 0 8px 25px rgba(30, 136, 229, 0.4);'>📊</div>
                <div style='font-weight: 600; color: #1565C0; font-size: 13px;'>Données</div>
            </div>
            <div style='color: #1E88E5; font-size: 24px;'>→</div>
            <div style='text-align: center; flex: 1; min-width: 90px;'>
                <div style='background: linear-gradient(135deg, #42A5F5, #1E88E5); width: 60px; height: 60px;
                            border-radius: 50%; display: flex; align-items: center; justify-content: center;
                            margin: 0 auto 10px; color: white; font-size: 24px;
                            box-shadow: 0 8px 25px rgba(66, 165, 245, 0.4);'>📈</div>
                <div style='font-weight: 600; color: #1565C0; font-size: 13px;'>Optimisation</div>
            </div>
            <div style='color: #42A5F5; font-size: 24px;'>→</div>
            <div style='text-align: center; flex: 1; min-width: 90px;'>
                <div style='background: linear-gradient(135deg, #FF9800, #F57C00); width: 60px; height: 60px;
                            border-radius: 50%; display: flex; align-items: center; justify-content: center;
                            margin: 0 auto 10px; color: white; font-size: 24px;
                            box-shadow: 0 8px 25px rgba(255, 152, 0, 0.4);'>⚠️</div>
                <div style='font-weight: 600; color: #1565C0; font-size: 13px;'>Risque</div>
            </div>
            <div style='color: #FF9800; font-size: 24px;'>→</div>
            <div style='text-align: center; flex: 1; min-width: 90px;'>
                <div style='background: linear-gradient(135deg, #66BB6A, #43A047); width: 60px; height: 60px;
                            border-radius: 50%; display: flex; align-items: center; justify-content: center;
                            margin: 0 auto 10px; color: white; font-size: 24px;
                            box-shadow: 0 8px 25px rgba(102, 187, 106, 0.4);'>📉</div>
                <div style='font-weight: 600; color: #1565C0; font-size: 13px;'>Backtest</div>
            </div>
            <div style='color: #66BB6A; font-size: 24px;'>→</div>
            <div style='text-align: center; flex: 1; min-width: 90px;'>
                <div style='background: linear-gradient(135deg, #AB47BC, #7B1FA2); width: 60px; height: 60px;
                            border-radius: 50%; display: flex; align-items: center; justify-content: center;
                            margin: 0 auto 10px; color: white; font-size: 24px;
                            box-shadow: 0 8px 25px rgba(171, 71, 188, 0.4);'>📑</div>
                <div style='font-weight: 600; color: #1565C0; font-size: 13px;'>Rapport</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # État du système
    st.markdown("### 📊 État du Système")
    
    col1, col2, col3, col4 = st.columns(4)
    
    data_loaded = st.session_state.get('data_loaded', False)
    params_estimated = st.session_state.get('parameters_estimated', False)
    portfolio_optimized = st.session_state.get('portfolio_optimized', False)
    backtest_done = st.session_state.get('backtest_done', False)
    
    def status_card(title, done):
        status = "✅" if done else "⏳"
        if done:
            bg = "linear-gradient(135deg, #E8F5E9, #C8E6C9)"
            border = "#4CAF50"
            text_color = "#2E7D32"
        else:
            bg = "linear-gradient(135deg, #FFF3E0, #FFE0B2)"
            border = "#FF9800"
            text_color = "#E65100"
        
        return f"""
        <div style='background: {bg}; border-radius: 14px; padding: 20px 15px; text-align: center;
                    border-left: 5px solid {border};'>
            <div style='font-size: 32px; margin-bottom: 6px;'>{status}</div>
            <div style='font-weight: 600; font-size: 12px; color: {text_color};'>{title}</div>
        </div>
        """
    
    with col1:
        st.markdown(status_card("Données Chargées", data_loaded), unsafe_allow_html=True)
    with col2:
        st.markdown(status_card("Paramètres Estimés", params_estimated), unsafe_allow_html=True)
    with col3:
        st.markdown(status_card("Portefeuille Optimisé", portfolio_optimized), unsafe_allow_html=True)
    with col4:
        st.markdown(status_card("Backtest Effectué", backtest_done), unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Messages de guidance
    if not data_loaded:
        st.warning("👉 **Commencez** par sélectionner une source de données dans la barre latérale, puis cliquez sur **'Analyser'**.")
    elif not params_estimated:
        st.info("👉 Rendez-vous dans l'onglet **'📊 Données & Préparation'** pour estimer les paramètres statistiques.")
    elif not portfolio_optimized:
        st.info("👉 Rendez-vous dans l'onglet **'📈 Optimisation'** pour construire votre portefeuille optimal.")
    else:
        st.success("✅ **Système prêt !** Explorez les différents onglets pour analyser votre portefeuille.")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION FONDEMENTS THÉORIQUES COMPLÈTE
    # ═══════════════════════════════════════════════════════════════════════════
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; padding: 20px; background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                border-radius: 16px; margin: 20px 0;'>
        <h2 style='color: white; margin: 0;'>📐 Fondements Théoriques</h2>
        <p style='color: #B3E5FC; margin-top: 5px;'>Théorie Moderne du Portefeuille et Indicateurs de Performance</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Notations
    with st.expander("📝 Notations et Variables", expanded=False):
        st.markdown("""
        <div style='background: #F5F9FF; border-radius: 12px; padding: 20px; border-left: 4px solid #1E88E5;'>
            <table style='width: 100%; border-collapse: collapse;'>
                <tr style='border-bottom: 1px solid #E3F2FD;'>
                    <td style='padding: 8px; width: 120px;'><strong>R<sub>p</sub></strong></td>
                    <td style='padding: 8px;'>Rendement du portefeuille</td>
                </tr>
                <tr style='border-bottom: 1px solid #E3F2FD;'>
                    <td style='padding: 8px;'><strong>R<sub>b</sub></strong></td>
                    <td style='padding: 8px;'>Rendement du benchmark</td>
                </tr>
                <tr style='border-bottom: 1px solid #E3F2FD;'>
                    <td style='padding: 8px;'><strong>R<sub>m</sub></strong></td>
                    <td style='padding: 8px;'>Rendement du marché</td>
                </tr>
                <tr style='border-bottom: 1px solid #E3F2FD;'>
                    <td style='padding: 8px;'><strong>R<sub>f</sub></strong></td>
                    <td style='padding: 8px;'>Taux sans risque</td>
                </tr>
                <tr style='border-bottom: 1px solid #E3F2FD;'>
                    <td style='padding: 8px;'><strong>μ<sub>p</sub>, μ<sub>b</sub>, μ<sub>m</sub></strong></td>
                    <td style='padding: 8px;'>Rendements moyens (annualisés)</td>
                </tr>
                <tr style='border-bottom: 1px solid #E3F2FD;'>
                    <td style='padding: 8px;'><strong>σ<sub>p</sub></strong></td>
                    <td style='padding: 8px;'>Volatilité du portefeuille</td>
                </tr>
                <tr style='border-bottom: 1px solid #E3F2FD;'>
                    <td style='padding: 8px;'><strong>σ<sub>p-b</sub></strong></td>
                    <td style='padding: 8px;'>Volatilité de l'écart portefeuille–benchmark</td>
                </tr>
                <tr>
                    <td style='padding: 8px;'><strong>β<sub>p</sub></strong></td>
                    <td style='padding: 8px;'>Bêta du portefeuille vs marché</td>
                </tr>
            </table>
        </div>
        """, unsafe_allow_html=True)
    
    # Théorie de Markowitz
    with st.expander("📊 Théorie de Markowitz (Rendement et Risque)", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            <div style='background: #F5F9FF; border-left: 4px solid #1E88E5; padding: 20px; border-radius: 8px;'>
                <h4 style='color: #1565C0; margin-top: 0;'>📊 Rendement du Portefeuille</h4>
                <p style='color: #455A64;'>Le rendement espéré du portefeuille est la moyenne pondérée des rendements:</p>
                <div style='background: white; padding: 15px; border-radius: 8px; font-family: serif; font-size: 18px; text-align: center;'>
                    r<sub>P</sub> = π<sup>T</sup> · r = Σ π<sub>i</sub> · r<sub>i</sub>
                </div>
                <p style='color: #78909C; font-size: 13px; margin-top: 10px;'>
                    Où π = vecteur des poids, r = vecteur des rendements espérés
                </p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div style='background: #F5F9FF; border-left: 4px solid #42A5F5; padding: 20px; border-radius: 8px;'>
                <h4 style='color: #1565C0; margin-top: 0;'>📉 Risque du Portefeuille</h4>
                <p style='color: #455A64;'>La variance du portefeuille capture les corrélations:</p>
                <div style='background: white; padding: 15px; border-radius: 8px; font-family: serif; font-size: 18px; text-align: center;'>
                    σ<sub>P</sub>² = π<sup>T</sup> · Σ · π
                </div>
                <p style='color: #78909C; font-size: 13px; margin-top: 10px;'>
                    Où Σ = matrice de covariance des rendements
                </p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style='background: #E8F5E9; border-radius: 10px; padding: 15px; margin-top: 15px; border-left: 4px solid #4CAF50;'>
            <strong>💡 Diversification:</strong> La combinaison d'actifs faiblement corrélés réduit le risque spécifique 
            sans sacrifier le rendement espéré. C'est le principe fondamental de la gestion de portefeuille moderne.
        </div>
        """, unsafe_allow_html=True)
    
    # Optimisation d'Utilité
    with st.expander("⚖️ Optimisation d'Utilité Quadratique", expanded=False):
        st.markdown("""
        <div style='background: #F5F9FF; border-left: 4px solid #FF9800; padding: 20px; border-radius: 8px;'>
            <h4 style='color: #E65100; margin-top: 0;'>Fonction d'Utilité</h4>
            <p style='color: #455A64;'>L'investisseur maximise son utilité espérée en arbitrant rendement et risque:</p>
            <div style='background: white; padding: 15px; border-radius: 8px; font-family: serif; font-size: 18px; text-align: center;'>
                max U(π) = π<sup>T</sup>r - (φ/2) · π<sup>T</sup>Σπ
            </div>
            <p style='color: #78909C; font-size: 13px; margin-top: 10px;'>
                Où φ = coefficient d'aversion au risque
            </p>
        </div>
        
        <div style='margin-top: 15px;'>
            <h5 style='color: #1565C0;'>Interprétation du coefficient φ :</h5>
            <table style='width: 100%; border-collapse: collapse; margin-top: 10px;'>
                <tr style='background: linear-gradient(135deg, #1E88E5, #1565C0); color: white;'>
                    <th style='padding: 10px; text-align: left;'>Valeur de φ</th>
                    <th style='padding: 10px; text-align: left;'>Profil Investisseur</th>
                    <th style='padding: 10px; text-align: left;'>Comportement</th>
                </tr>
                <tr style='background: #FFEBEE;'>
                    <td style='padding: 10px;'><strong>φ < 2</strong></td>
                    <td style='padding: 10px;'>🔥 Agressif</td>
                    <td style='padding: 10px;'>Privilégie le rendement, accepte forte volatilité</td>
                </tr>
                <tr style='background: #FFF3E0;'>
                    <td style='padding: 10px;'><strong>2 ≤ φ < 4</strong></td>
                    <td style='padding: 10px;'>⚖️ Équilibré</td>
                    <td style='padding: 10px;'>Arbitrage rendement/risque modéré</td>
                </tr>
                <tr style='background: #E3F2FD;'>
                    <td style='padding: 10px;'><strong>4 ≤ φ < 6</strong></td>
                    <td style='padding: 10px;'>🔵 Prudent</td>
                    <td style='padding: 10px;'>Privilégie la stabilité</td>
                </tr>
                <tr style='background: #E8F5E9;'>
                    <td style='padding: 10px;'><strong>φ ≥ 6</strong></td>
                    <td style='padding: 10px;'>🛡️ Très Prudent</td>
                    <td style='padding: 10px;'>Minimisation du risque prioritaire</td>
                </tr>
            </table>
        </div>
        """, unsafe_allow_html=True)
    
    # Beta du portefeuille
    with st.expander("📈 Bêta (β) du Portefeuille vs Benchmark", expanded=False):
        st.markdown("""
        <div style='background: #F5F9FF; border-left: 4px solid #1E88E5; padding: 20px; border-radius: 8px;'>
            <h4 style='color: #1565C0; margin-top: 0;'>Définition</h4>
            <div style='background: white; padding: 15px; border-radius: 8px; font-family: serif; font-size: 18px; text-align: center;'>
                β<sub>p,b</sub> = Cov(R<sub>p</sub>, R<sub>b</sub>) / Var(R<sub>b</sub>)
            </div>
        </div>
        
        <div style='margin-top: 15px;'>
            <h5 style='color: #1565C0;'>Interprétation :</h5>
            <table style='width: 100%; border-collapse: collapse; margin-top: 10px;'>
                <tr style='background: linear-gradient(135deg, #1E88E5, #1565C0); color: white;'>
                    <th style='padding: 10px; text-align: left;'>Valeur β</th>
                    <th style='padding: 10px; text-align: left;'>Profil</th>
                    <th style='padding: 10px; text-align: left;'>Interprétation</th>
                </tr>
                <tr style='background: #F3E5F5;'>
                    <td style='padding: 10px;'><strong>β < 0</strong></td>
                    <td style='padding: 10px;'>🔄 Inverse</td>
                    <td style='padding: 10px;'>Comportement inverse au benchmark (couverture)</td>
                </tr>
                <tr style='background: #E8F5E9;'>
                    <td style='padding: 10px;'><strong>0 ≤ β < 0.5</strong></td>
                    <td style='padding: 10px;'>🛡️ Très défensif</td>
                    <td style='padding: 10px;'>Réagit peu aux mouvements du marché</td>
                </tr>
                <tr style='background: #E3F2FD;'>
                    <td style='padding: 10px;'><strong>0.5 ≤ β < 0.8</strong></td>
                    <td style='padding: 10px;'>🔵 Défensif</td>
                    <td style='padding: 10px;'>Bonne protection en phase de baisse</td>
                </tr>
                <tr style='background: #F5F5F5;'>
                    <td style='padding: 10px;'><strong>0.8 ≤ β < 1.0</strong></td>
                    <td style='padding: 10px;'>⚖️ Légèrement défensif</td>
                    <td style='padding: 10px;'>Proche du benchmark mais moins sensible</td>
                </tr>
                <tr style='background: #FFFDE7;'>
                    <td style='padding: 10px;'><strong>β ≈ 1</strong></td>
                    <td style='padding: 10px;'>📊 Neutre</td>
                    <td style='padding: 10px;'>Exposition similaire au benchmark</td>
                </tr>
                <tr style='background: #FFF3E0;'>
                    <td style='padding: 10px;'><strong>1.0 < β ≤ 1.2</strong></td>
                    <td style='padding: 10px;'>📈 Légèrement agressif</td>
                    <td style='padding: 10px;'>Amplifie un peu les mouvements</td>
                </tr>
                <tr style='background: #FFEBEE;'>
                    <td style='padding: 10px;'><strong>β > 1.2</strong></td>
                    <td style='padding: 10px;'>🔥 Agressif</td>
                    <td style='padding: 10px;'>Fort potentiel mais pertes amplifiées en baisse</td>
                </tr>
            </table>
        </div>
        """, unsafe_allow_html=True)
    
    # Ratio de Sharpe
    with st.expander("📊 Ratio de Sharpe", expanded=False):
        st.markdown("""
        <div style='background: #F5F9FF; border-left: 4px solid #4CAF50; padding: 20px; border-radius: 8px;'>
            <h4 style='color: #2E7D32; margin-top: 0;'>Définition</h4>
            <div style='background: white; padding: 15px; border-radius: 8px; font-family: serif; font-size: 18px; text-align: center;'>
                Sharpe = (μ<sub>p</sub> - R<sub>f</sub>) / σ<sub>p</sub>
            </div>
            <p style='color: #78909C; font-size: 13px; margin-top: 10px;'>
                Mesure le rendement excédentaire par unité de risque total
            </p>
        </div>
        
        <div style='margin-top: 15px;'>
            <table style='width: 100%; border-collapse: collapse;'>
                <tr style='background: linear-gradient(135deg, #4CAF50, #43A047); color: white;'>
                    <th style='padding: 10px;'>Sharpe</th>
                    <th style='padding: 10px;'>Évaluation</th>
                    <th style='padding: 10px;'>Interprétation</th>
                </tr>
                <tr style='background: #FFEBEE;'>
                    <td style='padding: 10px; text-align: center;'><strong>< 0</strong></td>
                    <td style='padding: 10px;'>⚠️ Insuffisant</td>
                    <td style='padding: 10px;'>Moins bien que le sans risque</td>
                </tr>
                <tr style='background: #FFF3E0;'>
                    <td style='padding: 10px; text-align: center;'><strong>0 – 0.5</strong></td>
                    <td style='padding: 10px;'>📊 Faible</td>
                    <td style='padding: 10px;'>Rendement excédentaire faible vs risque</td>
                </tr>
                <tr style='background: #FFFDE7;'>
                    <td style='padding: 10px; text-align: center;'><strong>0.5 – 1</strong></td>
                    <td style='padding: 10px;'>👍 Acceptable</td>
                    <td style='padding: 10px;'>Compromis risque/rendement correct</td>
                </tr>
                <tr style='background: #E8F5E9;'>
                    <td style='padding: 10px; text-align: center;'><strong>1 – 2</strong></td>
                    <td style='padding: 10px;'>✅ Bon</td>
                    <td style='padding: 10px;'>Bonne efficacité de gestion</td>
                </tr>
                <tr style='background: #C8E6C9;'>
                    <td style='padding: 10px; text-align: center;'><strong>> 2</strong></td>
                    <td style='padding: 10px;'>🌟 Excellent</td>
                    <td style='padding: 10px;'>Performance exceptionnelle (rare à maintenir)</td>
                </tr>
            </table>
        </div>
        """, unsafe_allow_html=True)
    
    # Ratio de Treynor
    with st.expander("📈 Ratio de Treynor", expanded=False):
        st.markdown("""
        <div style='background: #F5F9FF; border-left: 4px solid #FF9800; padding: 20px; border-radius: 8px;'>
            <h4 style='color: #E65100; margin-top: 0;'>Définition</h4>
            <div style='background: white; padding: 15px; border-radius: 8px; font-family: serif; font-size: 18px; text-align: center;'>
                Treynor = (μ<sub>p</sub> - R<sub>f</sub>) / β
            </div>
            <p style='color: #78909C; font-size: 13px; margin-top: 10px;'>
                Mesure le rendement excédentaire par unité de risque systématique (β)
            </p>
        </div>
        
        <div style='margin-top: 15px;'>
            <table style='width: 100%; border-collapse: collapse;'>
                <tr style='background: linear-gradient(135deg, #FF9800, #F57C00); color: white;'>
                    <th style='padding: 10px;'>Treynor</th>
                    <th style='padding: 10px;'>Interprétation</th>
                </tr>
                <tr style='background: #FFEBEE;'>
                    <td style='padding: 10px; text-align: center;'><strong>< 0</strong></td>
                    <td style='padding: 10px;'>Rendement excédentaire négatif par unité de risque de marché</td>
                </tr>
                <tr style='background: #FFF3E0;'>
                    <td style='padding: 10px; text-align: center;'><strong>≈ 0</strong></td>
                    <td style='padding: 10px;'>Le portefeuille ne rémunère pas son exposition systématique</td>
                </tr>
                <tr style='background: #E8F5E9;'>
                    <td style='padding: 10px; text-align: center;'><strong>> 0</strong></td>
                    <td style='padding: 10px;'>Rémunération positive du risque de marché</td>
                </tr>
            </table>
            <p style='color: #546E7A; margin-top: 10px; font-style: italic;'>
                💡 Si Treynor(portefeuille) > Treynor(benchmark) → meilleure efficacité vis-à-vis du risque systématique
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # Alpha de Jensen
    with st.expander("🎯 Alpha de Jensen", expanded=False):
        st.markdown("""
        <div style='background: #F5F9FF; border-left: 4px solid #9C27B0; padding: 20px; border-radius: 8px;'>
            <h4 style='color: #6A1B9A; margin-top: 0;'>Définition</h4>
            <div style='background: white; padding: 15px; border-radius: 8px; font-family: serif; font-size: 18px; text-align: center;'>
                α<sub>p</sub> = μ<sub>p</sub> - [R<sub>f</sub> + β(μ<sub>m</sub> - R<sub>f</sub>)]
            </div>
            <p style='color: #78909C; font-size: 13px; margin-top: 10px;'>
                Mesure la performance au-delà de ce que le risque systématique justifie (CAPM)
            </p>
        </div>
        
        <div style='margin-top: 15px;'>
            <table style='width: 100%; border-collapse: collapse;'>
                <tr style='background: linear-gradient(135deg, #9C27B0, #7B1FA2); color: white;'>
                    <th style='padding: 10px;'>Alpha</th>
                    <th style='padding: 10px;'>Évaluation</th>
                    <th style='padding: 10px;'>Interprétation</th>
                </tr>
                <tr style='background: #FFEBEE;'>
                    <td style='padding: 10px; text-align: center;'><strong>< 0</strong></td>
                    <td style='padding: 10px;'>📉 Destruction de valeur</td>
                    <td style='padding: 10px;'>Performance inférieure au risque pris</td>
                </tr>
                <tr style='background: #F5F5F5;'>
                    <td style='padding: 10px; text-align: center;'><strong>≈ 0</strong></td>
                    <td style='padding: 10px;'>📊 Neutre</td>
                    <td style='padding: 10px;'>Performance expliquée par l'exposition au marché</td>
                </tr>
                <tr style='background: #E8F5E9;'>
                    <td style='padding: 10px; text-align: center;'><strong>> 0</strong></td>
                    <td style='padding: 10px;'>📈 Création de valeur</td>
                    <td style='padding: 10px;'>Gestion efficace au-delà du risque de marché</td>
                </tr>
            </table>
        </div>
        """, unsafe_allow_html=True)
    
    # Tracking Error et Information Ratio
    with st.expander("📐 Tracking Error (TE) et Ratio d'Information (IR)", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div style='background: #F5F9FF; border-left: 4px solid #1E88E5; padding: 20px; border-radius: 8px;'>
                <h4 style='color: #1565C0; margin-top: 0;'>Tracking Error</h4>
                <div style='background: white; padding: 12px; border-radius: 8px; font-family: serif; font-size: 16px; text-align: center;'>
                    TE = σ(R<sub>p</sub> - R<sub>b</sub>)
                </div>
                <div style='margin-top: 15px;'>
                    <div style='padding: 5px 0;'><strong>< 2%</strong> → Gestion quasi passive</div>
                    <div style='padding: 5px 0;'><strong>2-6%</strong> → Gestion active prudente</div>
                    <div style='padding: 5px 0;'><strong>> 6%</strong> → Gestion fortement active</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div style='background: #F5F9FF; border-left: 4px solid #4CAF50; padding: 20px; border-radius: 8px;'>
                <h4 style='color: #2E7D32; margin-top: 0;'>Ratio d'Information</h4>
                <div style='background: white; padding: 12px; border-radius: 8px; font-family: serif; font-size: 16px; text-align: center;'>
                    IR = (μ<sub>p</sub> - μ<sub>b</sub>) / TE
                </div>
                <div style='margin-top: 15px;'>
                    <div style='padding: 5px 0;'><strong>< 0</strong> → Gestion active contre-productive</div>
                    <div style='padding: 5px 0;'><strong>0-0.5</strong> → Surperformance faible</div>
                    <div style='padding: 5px 0;'><strong>0.5-1</strong> → Bonne gestion active</div>
                    <div style='padding: 5px 0;'><strong>> 1</strong> → Excellente (rare)</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Calmar et Omega
    with st.expander("📉 Ratio de Calmar et Ratio d'Omega", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div style='background: #F5F9FF; border-left: 4px solid #F44336; padding: 20px; border-radius: 8px;'>
                <h4 style='color: #C62828; margin-top: 0;'>Ratio de Calmar</h4>
                <div style='background: white; padding: 12px; border-radius: 8px; font-family: serif; font-size: 16px; text-align: center;'>
                    Calmar = R<sub>annuel</sub> / |MDD|
                </div>
                <div style='margin-top: 15px;'>
                    <div style='padding: 5px 0;'><strong>< 0.5</strong> → Rendement insuffisant vs drawdown</div>
                    <div style='padding: 5px 0;'><strong>0.5-1</strong> → Équilibre moyen</div>
                    <div style='padding: 5px 0;'><strong>1-3</strong> → Bon profil</div>
                    <div style='padding: 5px 0;'><strong>> 3</strong> → Excellent profil défensif</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div style='background: #F5F9FF; border-left: 4px solid #FF9800; padding: 20px; border-radius: 8px;'>
                <h4 style='color: #E65100; margin-top: 0;'>Ratio d'Omega</h4>
                <div style='background: white; padding: 12px; border-radius: 8px; font-family: serif; font-size: 16px; text-align: center;'>
                    Ω(L) = Σmax(R<sub>t</sub>-L,0) / Σmax(L-R<sub>t</sub>,0)
                </div>
                <div style='margin-top: 15px;'>
                    <div style='padding: 5px 0;'><strong>< 1</strong> → Pertes dominent les gains</div>
                    <div style='padding: 5px 0;'><strong>1-1.5</strong> → Profil correct</div>
                    <div style='padding: 5px 0;'><strong>1.5-2</strong> → Bon profil</div>
                    <div style='padding: 5px 0;'><strong>> 2</strong> → Très bon profil</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Max Drawdown et Hit Ratios
    with st.expander("📉 Max Drawdown et Hit Ratios", expanded=False):
        st.markdown("""
        <h4 style='color: #1565C0;'>Max Drawdown (MDD)</h4>
        <p style='color: #546E7A;'>La pire chute entre un pic et un creux</p>
        
        <table style='width: 100%; border-collapse: collapse; margin-bottom: 20px;'>
            <tr style='background: linear-gradient(135deg, #F44336, #D32F2F); color: white;'>
                <th style='padding: 10px;'>MDD</th>
                <th style='padding: 10px;'>Évaluation</th>
                <th style='padding: 10px;'>Commentaire</th>
            </tr>
            <tr style='background: #E8F5E9;'>
                <td style='padding: 10px; text-align: center;'><strong>0-10%</strong></td>
                <td style='padding: 10px;'>✅ Faible</td>
                <td style='padding: 10px;'>Très bonne stabilité</td>
            </tr>
            <tr style='background: #FFFDE7;'>
                <td style='padding: 10px; text-align: center;'><strong>10-20%</strong></td>
                <td style='padding: 10px;'>📊 Modéré</td>
                <td style='padding: 10px;'>Acceptable selon stratégie</td>
            </tr>
            <tr style='background: #FFF3E0;'>
                <td style='padding: 10px; text-align: center;'><strong>20-40%</strong></td>
                <td style='padding: 10px;'>⚠️ Élevé</td>
                <td style='padding: 10px;'>Profil plus risqué</td>
            </tr>
            <tr style='background: #FFEBEE;'>
                <td style='padding: 10px; text-align: center;'><strong>> 40%</strong></td>
                <td style='padding: 10px;'>🔴 Très élevé</td>
                <td style='padding: 10px;'>Forte tolérance au risque requise</td>
            </tr>
        </table>
        
        <h4 style='color: #1565C0; margin-top: 20px;'>Hit Ratios</h4>
        
        <div style='display: flex; gap: 15px; flex-wrap: wrap;'>
            <div style='flex: 1; min-width: 280px; background: #E3F2FD; padding: 15px; border-radius: 10px;'>
                <h5 style='color: #1565C0; margin-top: 0;'>Hit Ratio (périodes positives)</h5>
                <p style='font-size: 13px; color: #546E7A;'>% de périodes avec rendement > 0</p>
                <div style='font-size: 13px;'>
                    <div>< 50% → Régularité faible</div>
                    <div>50-60% → Acceptable</div>
                    <div>60-70% → Bonne</div>
                    <div>> 70% → Très forte</div>
                </div>
            </div>
            <div style='flex: 1; min-width: 280px; background: #E8F5E9; padding: 15px; border-radius: 10px;'>
                <h5 style='color: #2E7D32; margin-top: 0;'>Hit Ratio (Outperformance)</h5>
                <p style='font-size: 13px; color: #546E7A;'>% de périodes battant le benchmark</p>
                <div style='font-size: 13px;'>
                    <div>< 50% → Capacité faible</div>
                    <div>50-60% → Modérée</div>
                    <div>60-70% → Bonne</div>
                    <div>> 70% → Très bonne</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # VaR et CVaR
    with st.expander("⚠️ Value-at-Risk (VaR) et CVaR", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div style='background: #FFF3E0; border-left: 4px solid #FF9800; padding: 20px; border-radius: 8px;'>
                <h4 style='color: #E65100; margin-top: 0;'>Value-at-Risk (VaR)</h4>
                <p style='color: #546E7A;'>Perte maximale attendue sur un horizon donné avec un niveau de confiance α</p>
                <div style='background: white; padding: 12px; border-radius: 8px; margin: 10px 0;'>
                    <strong>VaR Paramétrique:</strong><br>
                    VaR<sub>α</sub> = μ - z<sub>α</sub> × σ
                </div>
                <div style='background: white; padding: 12px; border-radius: 8px;'>
                    <strong>VaR Historique:</strong><br>
                    Percentile (1-α) des rendements
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div style='background: #FFEBEE; border-left: 4px solid #F44336; padding: 20px; border-radius: 8px;'>
                <h4 style='color: #C62828; margin-top: 0;'>CVaR (Expected Shortfall)</h4>
                <p style='color: #546E7A;'>Perte moyenne conditionnelle au-delà de la VaR</p>
                <div style='background: white; padding: 12px; border-radius: 8px; margin: 10px 0;'>
                    CVaR<sub>α</sub> = E[R | R < VaR<sub>α</sub>]
                </div>
                <p style='color: #78909C; font-size: 12px;'>
                    💡 La CVaR capture mieux le risque de queue (événements extrêmes) que la VaR
                </p>
            </div>
            """, unsafe_allow_html=True)
    
    # Synthèse portefeuille défensif
    with st.expander("🛡️ Synthèse : Profil d'un Portefeuille Défensif", expanded=False):
        st.markdown("""
        <div style='background: linear-gradient(135deg, #E8F5E9, #C8E6C9);
                    border-radius: 16px; padding: 25px; border: 2px solid #4CAF50;'>
            <h4 style='color: #2E7D32; margin-top: 0; text-align: center;'>
                🛡️ Caractéristiques d'un Portefeuille Défensif Idéal
            </h4>
            <div style='display: flex; flex-wrap: wrap; gap: 15px; margin-top: 20px;'>
                <div style='flex: 1; min-width: 150px; background: white; padding: 15px; border-radius: 10px; text-align: center;'>
                    <div style='font-size: 24px;'>📊</div>
                    <div style='font-weight: 700; color: #1565C0;'>β < 1</div>
                    <div style='font-size: 12px; color: #78909C;'>Idéalement 0.6-0.9</div>
                </div>
                <div style='flex: 1; min-width: 150px; background: white; padding: 15px; border-radius: 10px; text-align: center;'>
                    <div style='font-size: 24px;'>📉</div>
                    <div style='font-weight: 700; color: #1565C0;'>MDD faible</div>
                    <div style='font-size: 12px; color: #78909C;'>< 15-20%</div>
                </div>
                <div style='flex: 1; min-width: 150px; background: white; padding: 15px; border-radius: 10px; text-align: center;'>
                    <div style='font-size: 24px;'>⚖️</div>
                    <div style='font-weight: 700; color: #1565C0;'>Calmar ≥ 1</div>
                    <div style='font-size: 12px; color: #78909C;'>Bon ratio rend/DD</div>
                </div>
                <div style='flex: 1; min-width: 150px; background: white; padding: 15px; border-radius: 10px; text-align: center;'>
                    <div style='font-size: 24px;'>✅</div>
                    <div style='font-weight: 700; color: #1565C0;'>Sharpe ≥ 0.5</div>
                    <div style='font-size: 12px; color: #78909C;'>Performance ajustée</div>
                </div>
                <div style='flex: 1; min-width: 150px; background: white; padding: 15px; border-radius: 10px; text-align: center;'>
                    <div style='font-size: 24px;'>🎯</div>
                    <div style='font-weight: 700; color: #1565C0;'>IR positif</div>
                    <div style='font-size: 12px; color: #78909C;'>Gestion active efficace</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Section FinBAK Applications
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style='background: linear-gradient(135deg, #37474F 0%, #263238 100%);
                border-radius: 16px; padding: 25px; margin-top: 20px;
                box-shadow: 0 8px 30px rgba(0,0,0,0.2);'>
        <div style='display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap;'>
            <div>
                <div style='color: #B0BEC5; font-size: 12px; text-transform: uppercase; letter-spacing: 2px;'>
                    Développé par
                </div>
                <div style='color: white; font-size: 24px; font-weight: 700; margin-top: 5px;'>
                    FinBAK Applications
                </div>
                <div style='color: #78909C; font-size: 14px; margin-top: 5px;'>
                    Suite d'applications quantitatives et mathématiques
                </div>
            </div>
            <div style='display: flex; gap: 15px; margin-top: 15px;'>
                <a href='https://www.linkedin.com/in/mohamed-bak-006893245/' target='_blank' 
                   style='background: #0077B5; color: white; padding: 10px 20px; border-radius: 8px;
                          text-decoration: none; font-weight: 600; font-size: 14px;'>
                    LinkedIn
                </a>
                <a href='https://github.com/Mohamed-bak' target='_blank'
                   style='background: #333; color: white; padding: 10px 20px; border-radius: 8px;
                          text-decoration: none; font-weight: 600; font-size: 14px;'>
                    GitHub
                </a>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

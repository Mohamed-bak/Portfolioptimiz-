"""
PortfoliOptimiz - Onglet Export & Reporting
Génération de rapports professionnels (TXT, MD, PDF) - Versions Complète et Exécutive
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from pathlib import Path
import tempfile
import os


def render_export_reporting(params: dict):
    """Affiche l'interface d'export et reporting."""
    
    # En-tête de section
    st.markdown("""
    <div style='background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                padding: 20px 25px; border-radius: 12px; margin-bottom: 20px;
                box-shadow: 0 4px 20px rgba(30, 136, 229, 0.3);'>
        <div style='display: flex; align-items: center;'>
            <span style='font-size: 28px; margin-right: 15px;'>📑</span>
            <div>
                <h3 style='color: white; margin: 0;'>Export & Reporting</h3>
                <p style='color: #B0BEC5; margin: 5px 0 0 0; font-size: 14px;'>
                    Générez des rapports professionnels en plusieurs formats
                </p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Vérification des données
    if not st.session_state.get('portfolio_optimized', False):
        st.warning("⚠️ Veuillez d'abord optimiser un portefeuille dans l'onglet 'Optimisation'.")
        
        st.markdown("""
        <div style='background: #F5F9FF; border-radius: 12px; padding: 20px; margin-top: 20px;'>
            <h4 style='color: #1565C0;'>📋 Étapes requises:</h4>
            <ol style='color: #37474F;'>
                <li>Charger des données dans l'onglet <strong>Données & Préparation</strong></li>
                <li>Estimer les paramètres statistiques</li>
                <li>Optimiser le portefeuille dans l'onglet <strong>Optimisation</strong></li>
                <li>Revenir ici pour générer vos rapports</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Récupération des données
    optimization_results = st.session_state.get('optimization_results', {})
    risk_results = st.session_state.get('risk_results', {})
    backtest_results = st.session_state.get('backtest_results', None)
    metadata = st.session_state.get('metadata', {})
    estimated_params = st.session_state.get('estimated_params', {})
    
    # Configuration du rapport
    st.markdown("### ⚙️ Configuration du Rapport")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style='background: white; border-radius: 10px; padding: 15px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.05);'>
            <h4 style='color: #1565C0; margin-top: 0;'>👤 Informations Auteur</h4>
        </div>
        """, unsafe_allow_html=True)
        
        author_name = st.text_input(
            "Nom de l'auteur",
            value="BAK Mohamed",
            help="Nom qui apparaîtra sur le rapport"
        )
        
        author_title = st.text_input(
            "Titre/Fonction",
            value="Ingénieur en Finance et Ingénierie Décisionnelle",
            help="Votre titre professionnel"
        )
    
    with col2:
        st.markdown("""
        <div style='background: white; border-radius: 10px; padding: 15px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.05);'>
            <h4 style='color: #1565C0; margin-top: 0;'>📄 Type de Rapport</h4>
        </div>
        """, unsafe_allow_html=True)
        
        report_version = st.radio(
            "Version du rapport",
            options=["complete", "executive"],
            format_func=lambda x: "📚 Version Complète (Détaillée)" if x == "complete" else "📋 Version Exécutive (Résumé)",
            horizontal=True,
            help="Complète: rapport détaillé avec toutes les analyses. Exécutive: résumé des points clés."
        )
        
        # Description de la version
        if report_version == "complete":
            st.info("📚 **Version Complète**: Rapport détaillé incluant toutes les statistiques, "
                   "analyses, interprétations et recommandations.")
        else:
            st.info("📋 **Version Exécutive**: Résumé concis des métriques clés, "
                   "allocation et principales recommandations.")
    
    st.markdown("---")
    
    # Préparation des données pour le rapport
    data_info = {
        'source': metadata.get('source', 'N/A'),
        'start_date': str(metadata.get('start_date', 'N/A')),
        'end_date': str(metadata.get('end_date', 'N/A')),
        'n_observations': metadata.get('n_observations', 0),
        'n_assets': metadata.get('n_assets', 0),
        'assets': metadata.get('assets', [])
    }
    
    statistics = {
        'r': estimated_params.get('r', {}),
        'sigma': estimated_params.get('sigma', None)
    }
    
    # Aperçu du rapport
    st.markdown("### 👁️ Aperçu du Contenu")
    
    with st.expander("📊 Voir l'aperçu des données du rapport", expanded=True):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            <div style='background: linear-gradient(135deg, #E3F2FD, #BBDEFB);
                        border-radius: 10px; padding: 15px; text-align: center;'>
                <div style='font-size: 11px; color: #78909C; text-transform: uppercase;'>Rendement</div>
                <div style='font-size: 24px; font-weight: 700; color: #1565C0;'>
            """ + f"{optimization_results.get('expected_return', 0):.2%}" + """
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div style='background: linear-gradient(135deg, #FFF3E0, #FFE0B2);
                        border-radius: 10px; padding: 15px; text-align: center;'>
                <div style='font-size: 11px; color: #78909C; text-transform: uppercase;'>Volatilité</div>
                <div style='font-size: 24px; font-weight: 700; color: #E65100;'>
            """ + f"{optimization_results.get('volatility', 0):.2%}" + """
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            sharpe = optimization_results.get('sharpe_ratio', 0)
            color = "#4CAF50" if sharpe > 1 else "#FF9800" if sharpe > 0.5 else "#F44336"
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, {color}22, {color}11);
                        border-radius: 10px; padding: 15px; text-align: center;'>
                <div style='font-size: 11px; color: #78909C; text-transform: uppercase;'>Sharpe</div>
                <div style='font-size: 24px; font-weight: 700; color: {color};'>
                    {sharpe:.3f}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Allocation
        if 'weights' in optimization_results:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("**📊 Allocation du portefeuille:**")
            weights = optimization_results['weights']
            if isinstance(weights, pd.Series):
                weights_df = pd.DataFrame({
                    'Actif': weights.index,
                    'Poids': weights.values
                })
                weights_df['Poids'] = weights_df['Poids'].apply(lambda x: f"{x:.2%}")
                st.dataframe(weights_df.set_index('Actif').T, use_container_width=True)
    
    st.markdown("---")
    
    # Génération des rapports
    st.markdown("### 📥 Télécharger les Rapports")
    
    st.markdown("""
    <div style='background: #E8F5E9; border-radius: 10px; padding: 15px; margin-bottom: 20px;
                border-left: 4px solid #4CAF50;'>
        <strong>💡 Conseil:</strong> Les trois formats (TXT, Markdown, PDF) contiennent le même contenu
        pour assurer la cohérence de vos documents.
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    # Import des générateurs
    try:
        from reporting.report_generator_v2 import generate_report
        from reporting.pdf_generator_v2 import generate_pdf_report
        generators_available = True
    except ImportError:
        generators_available = False
        st.error("❌ Erreur: modules de génération non disponibles.")
    
    if generators_available:
        version_label = "Exécutif" if report_version == "executive" else "Complet"
        
        with col1:
            st.markdown("""
            <div style='background: white; border-radius: 12px; padding: 20px; text-align: center;
                        box-shadow: 0 4px 15px rgba(0,0,0,0.08); border-top: 4px solid #1E88E5;'>
                <div style='font-size: 36px; margin-bottom: 10px;'>📄</div>
                <h4 style='color: #1565C0; margin: 0;'>Format TXT</h4>
                <p style='color: #78909C; font-size: 12px;'>Texte brut</p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("📄 Générer TXT", key="btn_txt", use_container_width=True):
                with st.spinner("Génération en cours..."):
                    try:
                        report_txt = generate_report(
                            data_info, statistics, optimization_results, risk_results,
                            backtest_results, version=report_version, format="txt",
                            author_name=author_name, author_title=author_title
                        )
                        
                        filename = f"rapport_{report_version}_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
                        st.download_button(
                            label="⬇️ Télécharger TXT",
                            data=report_txt,
                            file_name=filename,
                            mime="text/plain",
                            use_container_width=True
                        )
                        st.success("✅ Rapport TXT généré!")
                    except Exception as e:
                        st.error(f"Erreur: {str(e)}")
        
        with col2:
            st.markdown("""
            <div style='background: white; border-radius: 12px; padding: 20px; text-align: center;
                        box-shadow: 0 4px 15px rgba(0,0,0,0.08); border-top: 4px solid #42A5F5;'>
                <div style='font-size: 36px; margin-bottom: 10px;'>📝</div>
                <h4 style='color: #1565C0; margin: 0;'>Format Markdown</h4>
                <p style='color: #78909C; font-size: 12px;'>Documentation</p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("📝 Générer MD", key="btn_md", use_container_width=True):
                with st.spinner("Génération en cours..."):
                    try:
                        report_md = generate_report(
                            data_info, statistics, optimization_results, risk_results,
                            backtest_results, version=report_version, format="md",
                            author_name=author_name, author_title=author_title
                        )
                        
                        filename = f"rapport_{report_version}_{datetime.now().strftime('%Y%m%d_%H%M')}.md"
                        st.download_button(
                            label="⬇️ Télécharger MD",
                            data=report_md,
                            file_name=filename,
                            mime="text/markdown",
                            use_container_width=True
                        )
                        st.success("✅ Rapport Markdown généré!")
                    except Exception as e:
                        st.error(f"Erreur: {str(e)}")
        
        with col3:
            st.markdown("""
            <div style='background: white; border-radius: 12px; padding: 20px; text-align: center;
                        box-shadow: 0 4px 15px rgba(0,0,0,0.08); border-top: 4px solid #F44336;'>
                <div style='font-size: 36px; margin-bottom: 10px;'>📕</div>
                <h4 style='color: #1565C0; margin: 0;'>Format PDF</h4>
                <p style='color: #78909C; font-size: 12px;'>Professionnel</p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("📕 Générer PDF", key="btn_pdf", use_container_width=True):
                with st.spinner("Génération du PDF..."):
                    try:
                        # Créer fichier temporaire
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
                            tmp_path = tmp.name
                        
                        generate_pdf_report(
                            data_info, statistics, optimization_results, risk_results,
                            backtest_results, output_path=tmp_path, version=report_version,
                            author_name=author_name, author_title=author_title
                        )
                        
                        with open(tmp_path, 'rb') as f:
                            pdf_data = f.read()
                        
                        os.unlink(tmp_path)
                        
                        filename = f"rapport_{report_version}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
                        st.download_button(
                            label="⬇️ Télécharger PDF",
                            data=pdf_data,
                            file_name=filename,
                            mime="application/pdf",
                            use_container_width=True
                        )
                        st.success("✅ Rapport PDF généré!")
                    except Exception as e:
                        st.error(f"Erreur PDF: {str(e)}")
    
    # Section d'export des données brutes
    st.markdown("---")
    st.markdown("### 📊 Export des Données Brutes")
    
    with st.expander("💾 Exporter les données en CSV/Excel"):
        col1, col2 = st.columns(2)
        
        with col1:
            if 'weights' in optimization_results:
                weights = optimization_results['weights']
                if isinstance(weights, pd.Series):
                    weights_df = weights.to_frame(name='Poids')
                    csv = weights_df.to_csv()
                    st.download_button(
                        "📊 Allocation (CSV)",
                        data=csv,
                        file_name="allocation_portefeuille.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
        
        with col2:
            # Export des métriques
            metrics_dict = {
                'Rendement Espéré': [optimization_results.get('expected_return', 0)],
                'Volatilité': [optimization_results.get('volatility', 0)],
                'Ratio de Sharpe': [optimization_results.get('sharpe_ratio', 0)]
            }
            
            if 'var_parametric' in risk_results:
                metrics_dict['VaR (95%)'] = [risk_results['var_parametric'].get('var_pct', 0)]
            
            if 'cvar' in risk_results:
                metrics_dict['CVaR'] = [risk_results['cvar'].get('cvar_pct', 0)]
            
            metrics_df = pd.DataFrame(metrics_dict)
            csv_metrics = metrics_df.to_csv(index=False)
            st.download_button(
                "📈 Métriques (CSV)",
                data=csv_metrics,
                file_name="metriques_portefeuille.csv",
                mime="text/csv",
                use_container_width=True
            )
    
    # Informations sur les rapports
    st.markdown("---")
    st.markdown("""
    <div style='background: #F5F9FF; border-radius: 12px; padding: 20px;'>
        <h4 style='color: #1565C0; margin-top: 0;'>📚 Contenu des Rapports</h4>
        <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 20px;'>
            <div>
                <h5 style='color: #1E88E5;'>📚 Version Complète</h5>
                <ul style='color: #37474F; font-size: 14px;'>
                    <li>Résumé exécutif</li>
                    <li>Données et paramètres détaillés</li>
                    <li>Statistiques descriptives complètes</li>
                    <li>Optimisation et allocation</li>
                    <li>Analyse du risque (VaR, CVaR, contributions)</li>
                    <li>Backtest et performance historique</li>
                    <li>Interprétations détaillées</li>
                    <li>Recommandations complètes</li>
                    <li>Conclusions</li>
                </ul>
            </div>
            <div>
                <h5 style='color: #1E88E5;'>📋 Version Exécutive</h5>
                <ul style='color: #37474F; font-size: 14px;'>
                    <li>Métriques clés</li>
                    <li>Allocation optimale</li>
                    <li>Alertes principales</li>
                    <li>Recommandations prioritaires</li>
                    <li>Synthèse concise</li>
                </ul>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

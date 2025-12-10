"""
PortfoliOptimiz - Onglet À propos
Portfolio professionnel de Mohamed BAK
"""

import streamlit as st


def render_a_propos():
    """Affiche la page À propos avec le portfolio de l'auteur."""
    
    # En-tête principal
    st.markdown("""
    <div style='text-align: center; padding: 30px 20px; 
                background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                border-radius: 16px; margin-bottom: 25px;
                box-shadow: 0 10px 40px rgba(30, 136, 229, 0.3);'>
        <h2 style='color: white; margin: 0; font-size: 28px;'>👤 Portfolio — Mohamed BAK</h2>
        <p style='color: #B3E5FC; margin-top: 10px;'>Ingénieur Finance & Ingénierie Décisionnelle</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Section profil avec photo et infos
    col1, col2 = st.columns([1, 3])
    
    with col1:
        try:
            st.image("assets/image_Mohamed_BAK.png", width=180, use_container_width=True)
        except:
            st.markdown("""
            <div style='background: linear-gradient(135deg, #1E88E5, #1565C0);
                        width: 150px; height: 150px; border-radius: 50%;
                        display: flex; align-items: center; justify-content: center;
                        margin: 0 auto; font-size: 60px;'>👤</div>
            """, unsafe_allow_html=True)
    
    with col2:
        # Logo FinBAK
        try:
            st.image("assets/logo.png", width=120)
        except:
            st.markdown("### **FinBAK Applications**")
        
        st.markdown("""
        ### **Mohamed BAK**
        📍 **Agadir, Maroc**  
        📞 **+212 660 049 310**  
        ✉️ **[ahmedamb2001@gmail.com](mailto:ahmedamb2001@gmail.com)**
        """)
        
        # Badges réseaux sociaux
        st.markdown("""
        <div style='margin-top: 15px; display: flex; gap: 10px; flex-wrap: wrap;'>
            <a href='https://www.linkedin.com/in/mohamed-bak-006893245/' target='_blank'>
                <img src='https://img.shields.io/badge/LinkedIn-Profile-blue?logo=linkedin&style=for-the-badge' alt='LinkedIn' style='height: 28px;'>
            </a>
            <a href='https://github.com/Mohamed-bak' target='_blank'>
                <img src='https://img.shields.io/badge/GitHub-Profile-black?logo=github&style=for-the-badge' alt='GitHub' style='height: 28px;'>
            </a>
            <a href='https://share.streamlit.io/user/mohamed-bak' target='_blank'>
                <img src='https://img.shields.io/badge/Streamlit-Apps-FF4B4B?logo=streamlit&style=for-the-badge' alt='Streamlit' style='height: 28px;'>
            </a>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # À propos de moi
    st.markdown("""
    <div style='background: linear-gradient(135deg, #E3F2FD, #BBDEFB);
                border-radius: 12px; padding: 25px; margin: 20px 0;
                border-left: 5px solid #1E88E5;'>
        <h3 style='color: #1565C0; margin-top: 0;'>🌟 À propos de moi</h3>
        <p style='color: #37474F; line-height: 1.8; font-size: 15px;'>
            Je suis <strong>élève-ingénieur à l'ENSA d'Agadir</strong>, spécialité 
            <em>Finance et Ingénierie Décisionnelle</em>, avec un fort intérêt pour la 
            <strong style='color: #1E88E5;'>finance quantitative</strong>, la 
            <strong style='color: #1E88E5;'>modélisation mathématique</strong> et 
            l'<strong style='color: #1E88E5;'>analyse de données financières</strong>.
        </p>
        <p style='color: #37474F; line-height: 1.8; font-size: 15px; margin-top: 15px;'>
            Créateur de <strong>FinBAK Applications</strong>, une suite complète d'outils quantitatifs 
            et mathématiques, je conçois des solutions professionnelles alliant 
            <strong>rigueur analytique</strong> et <strong>innovation technologique</strong> 
            au service de la finance et des mathématiques appliquées.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Formation et Centres d'intérêt
    st.markdown("### 🎓 Formation et Centres d'Intérêt")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style='background: white; border-radius: 12px; padding: 20px;
                    box-shadow: 0 4px 15px rgba(0,0,0,0.08);'>
            <h4 style='color: #1565C0; margin-top: 0;'>📚 Formation Actuelle</h4>
            <p style='color: #37474F;'>
                <strong>Élève-ingénieur</strong> à l'<strong>ENSA d'Agadir</strong><br>
                <em>2023 – En cours</em><br>
                Spécialité : <strong>Finance et Ingénierie Décisionnelle</strong>
            </p>
            <h4 style='color: #1565C0; margin-top: 20px;'>🎯 Domaines de Passion</h4>
            <ul style='color: #37474F;'>
                <li>Finance quantitative</li>
                <li>Modélisation mathématique</li>
                <li>Analyse de données financières</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style='background: white; border-radius: 12px; padding: 20px;
                    box-shadow: 0 4px 15px rgba(0,0,0,0.08);'>
            <h4 style='color: #1565C0; margin-top: 0;'>🚀 Distribution d'Applications</h4>
            <p style='color: #37474F;'>
                <strong>FinBAK Applications</strong><br>
                Suite d'applications quantitatives
            </p>
            <ul style='color: #37474F;'>
                <li>Applications Finance Quantitative</li>
                <li>Applications Mathématiques Avancées</li>
                <li>Outils d'analyse et de modélisation</li>
                <li>Solutions sur mesure pour professionnels</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Parcours académique (Timeline)
    st.markdown("### 📅 Parcours Académique")
    
    timeline_data = [
        {"période": "2023 – En cours", "formation": "Cycle Ingénieur", 
         "établissement": "ENSA Agadir", "spécialité": "Finance et Ingénierie Décisionnelle", "icône": "🎓"},
        {"période": "2022 – 2023", "formation": "Licence en Éducation – Mathématiques",
         "établissement": "ESEF Béni Mellal", "spécialité": "Mathématiques et Pédagogie", "icône": "📚"},
        {"période": "2020 – 2021", "formation": "Bac Libre – Sciences Physiques",
         "établissement": "AREF Souss-Massa", "spécialité": "Sciences Physiques et Chimie", "icône": "🔬"},
        {"période": "2019 – 2020", "formation": "Bac Pro – Sciences Mathématiques B",
         "établissement": "Lycée Technique", "spécialité": "Mathématiques et Sciences", "icône": "🧮"}
    ]
    
    for i, item in enumerate(timeline_data):
        col1, col2, col3 = st.columns([1, 8, 2])
        with col1:
            st.markdown(f"<h3 style='text-align: center; color: #1E88E5;'>{item['icône']}</h3>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            **{item['formation']}**  
            *{item['établissement']}*  
            {item['spécialité']}
            """)
        with col3:
            st.markdown(f"<div style='text-align: right; color: #78909C; font-size: 13px;'>{item['période']}</div>", unsafe_allow_html=True)
        
        if i < len(timeline_data) - 1:
            st.markdown("<div style='border-left: 3px solid #E3F2FD; height: 25px; margin-left: 48px;'></div>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Compétences techniques
    st.markdown("### 🛠️ Compétences Techniques")
    
    tech_col1, tech_col2, tech_col3 = st.columns(3)
    
    with tech_col1:
        st.markdown("""
        <div style='background: linear-gradient(135deg, #E8F5E9, #C8E6C9);
                    border-radius: 12px; padding: 20px; height: 100%;'>
            <h4 style='color: #2E7D32; margin-top: 0;'>💹 Finance Quantitative</h4>
            <ul style='color: #37474F; font-size: 14px;'>
                <li>Modèle de Merton</li>
                <li>Value-at-Risk (VaR)</li>
                <li>Stress testing</li>
                <li>Pricing d'options</li>
                <li>Scoring de crédit</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with tech_col2:
        st.markdown("""
        <div style='background: linear-gradient(135deg, #E3F2FD, #BBDEFB);
                    border-radius: 12px; padding: 20px; height: 100%;'>
            <h4 style='color: #1565C0; margin-top: 0;'>🐍 Data Science</h4>
            <ul style='color: #37474F; font-size: 14px;'>
                <li>Python (Avancé)</li>
                <li>Pandas, NumPy</li>
                <li>Scikit-learn</li>
                <li>Streamlit</li>
                <li>Analyse statistique</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with tech_col3:
        st.markdown("""
        <div style='background: linear-gradient(135deg, #FFF3E0, #FFE0B2);
                    border-radius: 12px; padding: 20px; height: 100%;'>
            <h4 style='color: #E65100; margin-top: 0;'>📊 Assurance & Gestion</h4>
            <ul style='color: #37474F; font-size: 14px;'>
                <li>Tarification assurance non-vie</li>
                <li>Provisionnement</li>
                <li>Gestion de portefeuille</li>
                <li>Optimisation financière</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Applications FinBAK
    st.markdown("### 🚀 Distribution d'Applications - FinBAK applications")
    
    # Header de la distribution
    col1, col2 = st.columns([1, 4])
    with col1:
        try:
            st.image("assets/logo.png", width=120, use_container_width=True)
        except:
            st.markdown("#### 🎯")
    with col2:
     st.markdown("""
    <div style='background: linear-gradient(135deg, #37474F, #263238);
                border-radius: 12px; padding: 20px; margin-bottom: 20px;'>
        <p style='color: #B0BEC5; margin: 0;'>
            <strong style='color: white; font-size: 18px;'>Suite complète d'applications quantitatives et mathématiques</strong><br>
            <em>Développement professionnel d'outils spécialisés pour la finance et les mathématiques appliquées</em>
        </p>
    </div>
    """, unsafe_allow_html=True)



    
    # Applications Finance Quantitative
    st.markdown("#### 💰 Applications Finance Quantitative")
    
    fin_col1, fin_col2 = st.columns(2)
    
    with fin_col1:
        with st.expander("🏆 **SwaptionPricer Pro** - Modélisation des Taux d'Intérêt", expanded=False):
            st.markdown("""
            **🌟 Application Phare de la Suite**
            
            Application dédiée au **pricing** et à la **calibration** des swaptions européennes 
            sous le modèle **Hull-White 1-facteur**.
            
            **🚀 Fonctionnalités:**
            - Calibration robuste du modèle Hull-White
            - Pricing précis des swaptions européennes
            - Visualisations interactives des courbes
            - Analyse de sensibilité et grecques
            - Génération automatique de rapports
            
            **🛠 Stack:** Python, Streamlit, NumPy, SciPy, QuantLib, Plotly
            """)
        
        with st.expander("🎲 **MertonRisk** - Modélisation du Risque de Crédit", expanded=False):
            st.markdown("""
            Application complète de modélisation du risque de crédit basée sur le **modèle de Merton**.
            
            **🚀 Fonctionnalités:**
            - Estimation robuste V & σₐ via Newton-Raphson
            - Calcul Distance to Default et probabilité de défaut
            - Visualisations interactives des indicateurs
            - Génération automatique de rapports PDF/Markdown
            - Fallback pseudo-inverse pour convergence garantie
            
            **🛠 Stack:** Python, Streamlit, NumPy, SciPy, Matplotlib, ReportLab
            """)
        
        with st.expander("📈 **OptionPricer Pro** - Pricing d'Options Financières"):
            st.markdown("""
            **Modèles de Pricing Avancés:**
            - ⚫ **Black-Scholes-Merton**: Options européennes
            - 🟢 **Arbres Binomiaux**: Flexibilité
            - 🔵 **Arbres Trinomiaux**: Meilleure précision
            - 🎲 **Monte Carlo**: Scénarios stochastiques
            - 📊 **Grecques**: Delta, Gamma, Vega, Theta, Rho
            """)
    
    with fin_col2:
        with st.expander("🎯 **CreditScorer** - Modèles de Scoring"):
            st.markdown("""
            **Approches Statistiques Avancées:**
            - 📉 **Régression Logistique**: Score probability default
            - 🎯 **Analyse Discriminante**: Classification risque
            - 🤖 **Machine Learning**: Random Forest, XGBoost
            - 📊 **Validation**: ROC, AUC, KS test
            
            **Applications:** Scoring entreprise/particulier, Conformité Bâle III/IV
            """)
        
        with st.expander("💼 **PortfolioOptimizer v2.0** - Gestion Quantitative", expanded=False):
         st.markdown("""
    **Optimisation Moderne:**
    - 🎯 **Données Multi-Sources** : Import depuis CSV, Excel et API financières
    - 🔧 **Nettoyage Automatique** : Gestion des valeurs manquantes et anomalies
    - ⚡ **Calculs Rapides** : Frontière efficiente et métriques de performance
    - 🛡️ **Analyse de Risque** : VaR, CVaR et stress tests intégrés
    
    **Fonctionnalités Clés:** 
    - 📈 **Backtesting Complet** : Validation sur données historiques
    - 🔄 **Optimisation Multi-Critères** : Sharpe Ratio, Variance, Rendement
    - 📊 **Visualisations Professionnelles** : Graphiques interactifs et rapports
    - 💾 **Export Flexible** : Formats PDF, Excel et CSV
    """)

        with st.expander("📊 **PortfolioOptimizer Pro- Gestion Quantitative**"):
            st.markdown("""
            **Optimisation Moderne :**
            - 🎯 **Markowitz** : Frontière efficiente
            - 🔧 **Black-Litterman** : Vues subjectives
            - ⚡ **Risk Parity** : Allocation risque
            - 🛡️ **CVaR Optimization** : Risk management
            
            **Fonctionnalités :**
            - Simulation Monte Carlo
            - Backtesting stratégies
            - Analyse performance risk-adjusted
            - Rapports réglementaires
            """)

        with st.expander("🏥 **ActuarialSuite** - Tarification & Provisionnement"):
            st.markdown("""
            **Méthodes Actuarielles:**
            - 📊 **Chain Ladder**: Provisionnement IBNR
            - 🎯 **Bornhuetter-Ferguson**: Approche bayésienne
            - 📈 **GLM**: Tarification segmentation
            - 🔍 **Stress Testing**: Scénarios défavorables
            
            **Applications:** Assurance auto/habitation, Solvabilité II
            """)
    
    # Applications Mathématiques
    st.markdown("#### 🧮 Applications Mathématiques Avancées")
    
    math_col1, math_col2 = st.columns(2)
    
    with math_col1:
        with st.expander("🔢 **EquationSolver** - Résolution Numérique"):
            st.markdown("""
            **Systèmes Linéaires:**
            - ⚡ Gauss & Gauss-Jordan
            - 🏗️ Décomposition LU
            - 🔺 Cholesky
            
            **Équations Non-Linéaires:**
            - 🎯 Newton-Raphson
            - 🔄 Point Fixe
            - 📐 Sécante & Regula Falsi
            """)
        
        with st.expander("📐 **LinearAlgebra Pro** - Calcul Matriciel"):
            st.markdown("""
            **Décompositions Avancées:**
            - 🎯 SVD: Valeurs singulières
            - 🔷 Valeurs Propres: Diagonalisation
            - 📊 Déterminants
            - 🏗️ Rang & Noyau
            """)
    
    with math_col2:
        with st.expander("📈 **OptimizationLab** - Optimisation Numérique"):
            st.markdown("""
            **Algorithmes:**
            - 🎯 Gradient Descent
            - 🔍 Newton Method
            - 🐝 Evolutionary Algorithms
            - 🎲 Simulated Annealing
            """)
        
        with st.expander("🔬 **ScientificCompute** - Calcul Haute Performance"):
            st.markdown("""
            **Méthodes Numériques:**
            - 📊 Intégration Numérique
            - 📈 Dérivation Numérique
            - 🎯 EDO/EDP
            - 🎲 Monte Carlo
            """)
    
    st.markdown("---")
    
    # Features de la distribution
    st.markdown("#### 🌟 Features de la Distribution")
    
    feat_col1, feat_col2, feat_col3 = st.columns(3)
    
    with feat_col1:
        st.markdown("""
        <div style='background: #E3F2FD; border-radius: 10px; padding: 15px; text-align: center;'>
            <div style='font-size: 32px; margin-bottom: 10px;'>🎯</div>
            <strong style='color: #1565C0;'>Professionnalisme</strong>
            <p style='font-size: 13px; color: #546E7A; margin-top: 10px;'>
                Code production-ready<br>Documentation complète<br>Tests unitaires
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with feat_col2:
        st.markdown("""
        <div style='background: #E8F5E9; border-radius: 10px; padding: 15px; text-align: center;'>
            <div style='font-size: 32px; margin-bottom: 10px;'>⚡</div>
            <strong style='color: #2E7D32;'>Performance</strong>
            <p style='font-size: 13px; color: #546E7A; margin-top: 10px;'>
                Algorithmes optimisés<br>Calcul parallèle<br>Temps réel
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with feat_col3:
        st.markdown("""
        <div style='background: #FFF3E0; border-radius: 10px; padding: 15px; text-align: center;'>
            <div style='font-size: 32px; margin-bottom: 10px;'>💡</div>
            <strong style='color: #E65100;'>Innovation</strong>
            <p style='font-size: 13px; color: #546E7A; margin-top: 10px;'>
                Méthodes avancées<br>UI/UX soignée<br>Rapports professionnels
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Contact
    st.markdown("### 📞 Contact & Collaboration")
    
    contact_col1, contact_col2, contact_col3, contact_col4 = st.columns(4)
    
    with contact_col1:
        st.markdown("""
        **📧 Email**  
        [ahmedamb2001@gmail.com](mailto:ahmedamb2001@gmail.com)
        """)
    
    with contact_col2:
        st.markdown("""
        **💼 LinkedIn**  
        [Mohamed BAK](https://www.linkedin.com/in/mohamed-bak-006893245/)
        """)
    
    with contact_col3:
        st.markdown("""
        **🐙 GitHub**  
        [Mohamed-bak](https://github.com/Mohamed-bak)
        """)
    
    with contact_col4:
        st.markdown("""
        **🌐 Streamlit**  
        [FinBAK Apps](https://share.streamlit.io/user/mohamed-bak)
        """)
    
    # Disponibilité
    st.markdown("""
    <div style='background: linear-gradient(135deg, #E8F5E9, #C8E6C9);
                padding: 25px; border-radius: 12px; margin-top: 25px;
                border-left: 5px solid #4CAF50;'>
        <h4 style='color: #2E7D32; margin-top: 0;'>💡 Disponible pour</h4>
        <p style='color: #37474F; margin-bottom: 10px;'>
            <strong>Stages en finance quantitative</strong> • 
            <strong>Développement applications financières</strong> • 
            <strong>Projets recherche</strong> • 
            <strong>Collaboration mathématiques appliquées</strong> • 
            <strong>Consulting quantitatif</strong>
        </p>
        <p style='color: #546E7A; font-style: italic; margin: 0;'>
            Distribution professionnelle d'applications quantitatives sur mesure pour institutions 
            financières, fonds d'investissement, et sociétés de gestion.
        </p>
    </div>
    """, unsafe_allow_html=True)

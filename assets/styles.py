"""
PortfoliOptimiz - Styles CSS
Design professionnel avec dégradé de bleu clair
"""

def get_custom_css():
    """Retourne le CSS personnalisé pour l'application."""
    return """
    <style>
    /* Thème principal - Dégradé bleu professionnel */
    :root {
        --primary-blue: #1E88E5;
        --secondary-blue: #42A5F5;
        --light-blue: #BBDEFB;
        --dark-blue: #1565C0;
        --accent-blue: #64B5F6;
        --background-light: #F5F9FF;
        --text-dark: #1A237E;
        --text-gray: #546E7A;
        --success-green: #4CAF50;
        --warning-orange: #FF9800;
        --error-red: #F44336;
    }
    
    /* Corps principal */
    .main {
        background: linear-gradient(135deg, #F5F9FF 0%, #E3F2FD 100%);
    }
    
    /* En-têtes */
    h1, h2, h3 {
        color: var(--text-dark);
        font-weight: 600;
    }
    
    h1 {
        background: linear-gradient(90deg, var(--primary-blue), var(--secondary-blue));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Cartes métriques */
    .metric-card {
        background: linear-gradient(135deg, #FFFFFF 0%, #F5F9FF 100%);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 15px rgba(30, 136, 229, 0.1);
        border-left: 4px solid var(--primary-blue);
        margin-bottom: 15px;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 25px rgba(30, 136, 229, 0.2);
    }
    
    .metric-value {
        font-size: 28px;
        font-weight: 700;
        color: var(--primary-blue);
    }
    
    .metric-label {
        font-size: 14px;
        color: var(--text-gray);
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Boutons personnalisés */
    .stButton > button {
        background: linear-gradient(90deg, var(--primary-blue), var(--secondary-blue));
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 25px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(30, 136, 229, 0.3);
    }
    
    .stButton > button:hover {
        background: linear-gradient(90deg, var(--dark-blue), var(--primary-blue));
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(30, 136, 229, 0.4);
    }
    
    /* Sidebar amélioré */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0D1B2A 0%, #1B3A4B 50%, #1565C0 100%);
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: white;
    }
    
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: white !important;
        -webkit-text-fill-color: white !important;
    }
    
    [data-testid="stSidebar"] label {
        color: #BBDEFB !important;
    }
    
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stSlider label,
    [data-testid="stSidebar"] .stNumberInput label {
        color: #E3F2FD !important;
        font-weight: 500;
    }
    
    /* Tables */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
    }
    
    .dataframe thead th {
        background: linear-gradient(90deg, var(--primary-blue), var(--secondary-blue));
        color: white;
        font-weight: 600;
        padding: 12px;
    }
    
    .dataframe tbody tr:nth-child(even) {
        background-color: #F5F9FF;
    }
    
    .dataframe tbody tr:hover {
        background-color: #E3F2FD;
    }
    
    /* Alertes et messages */
    .success-box {
        background: linear-gradient(135deg, #E8F5E9 0%, #C8E6C9 100%);
        border-left: 4px solid var(--success-green);
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
    }
    
    .warning-box {
        background: linear-gradient(135deg, #FFF3E0 0%, #FFE0B2 100%);
        border-left: 4px solid var(--warning-orange);
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
    }
    
    .error-box {
        background: linear-gradient(135deg, #FFEBEE 0%, #FFCDD2 100%);
        border-left: 4px solid var(--error-red);
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
    }
    
    .info-box {
        background: linear-gradient(135deg, #E3F2FD 0%, #BBDEFB 100%);
        border-left: 4px solid var(--primary-blue);
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
    }
    
    /* Onglets améliorés */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background: linear-gradient(135deg, #E3F2FD 0%, #BBDEFB 100%);
        padding: 8px;
        border-radius: 12px;
        box-shadow: inset 0 2px 4px rgba(0,0,0,0.05);
    }
    
    .stTabs [data-baseweb="tab"] {
        background: white;
        border-radius: 8px;
        padding: 10px 16px;
        font-weight: 500;
        color: var(--text-dark);
        border: none;
        transition: all 0.3s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: #F5F9FF;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, var(--primary-blue), var(--secondary-blue)) !important;
        color: white !important;
        border: none;
        box-shadow: 0 4px 12px rgba(30, 136, 229, 0.3);
    }
    
    /* Expanders */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #FFFFFF 0%, #F5F9FF 100%);
        border-radius: 8px;
        border: 1px solid #E3F2FD;
        transition: all 0.3s ease;
    }
    
    .streamlit-expanderHeader:hover {
        background: linear-gradient(135deg, #F5F9FF 0%, #E3F2FD 100%);
        border-color: var(--primary-blue);
    }
    
    /* Inputs */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div {
        border-radius: 8px;
        border: 2px solid #E3F2FD;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus {
        border-color: var(--primary-blue);
        box-shadow: 0 0 0 3px rgba(30, 136, 229, 0.1);
    }
    
    /* Slider */
    .stSlider > div > div > div > div {
        background: linear-gradient(90deg, var(--primary-blue), var(--secondary-blue));
    }
    
    /* Progress bar */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, var(--primary-blue), var(--secondary-blue));
    }
    
    /* Divider */
    hr {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, var(--light-blue), transparent);
        margin: 25px 0;
    }
    
    /* Cards améliorées */
    .card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 20px rgba(30, 136, 229, 0.08);
        margin-bottom: 20px;
        border: 1px solid #E3F2FD;
        transition: all 0.3s ease;
    }
    
    .card:hover {
        box-shadow: 0 8px 30px rgba(30, 136, 229, 0.15);
        border-color: var(--primary-blue);
    }
    
    .card-header {
        font-size: 18px;
        font-weight: 600;
        color: var(--text-dark);
        margin-bottom: 15px;
        padding-bottom: 10px;
        border-bottom: 2px solid var(--light-blue);
    }
    
    /* Status indicators */
    .status-active {
        display: inline-block;
        width: 10px;
        height: 10px;
        background: var(--success-green);
        border-radius: 50%;
        margin-right: 8px;
        animation: pulse 2s infinite;
    }
    
    .status-inactive {
        display: inline-block;
        width: 10px;
        height: 10px;
        background: var(--text-gray);
        border-radius: 50%;
        margin-right: 8px;
    }
    
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    
    /* Animation d'entrée */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .animate-fade-in {
        animation: fadeInUp 0.5s ease-out;
    }
    
    /* Footer */
    .app-footer {
        position: fixed;
        bottom: 0;
        left: 0;
        width: 100%;
        background: linear-gradient(90deg, #0D1B2A 0%, #1565C0 100%);
        color: white;
        text-align: center;
        padding: 12px 0;
        font-size: 14px;
        z-index: 999;
        box-shadow: 0 -4px 20px rgba(0,0,0,0.1);
    }
    
    .app-footer a {
        color: #64B5F6;
        text-decoration: none;
    }
    
    /* Ajouter du padding en bas pour éviter que le footer cache le contenu */
    .main .block-container {
        padding-bottom: 80px;
    }
    
    /* Badge */
    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
    }
    
    .badge-success {
        background: #E8F5E9;
        color: #2E7D32;
    }
    
    .badge-warning {
        background: #FFF3E0;
        color: #EF6C00;
    }
    
    .badge-danger {
        background: #FFEBEE;
        color: #C62828;
    }
    
    .badge-info {
        background: #E3F2FD;
        color: #1565C0;
    }
    
    /* Section header */
    .section-header {
        background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
        color: white;
        padding: 20px 25px;
        border-radius: 12px;
        margin: 20px 0;
        box-shadow: 0 4px 15px rgba(30, 136, 229, 0.3);
    }
    
    .section-header h3 {
        color: white !important;
        margin: 0;
        font-size: 20px;
    }
    
    .section-header p {
        color: #BBDEFB;
        margin: 5px 0 0 0;
        font-size: 14px;
    }
    
    /* Stat box */
    .stat-box {
        background: white;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        border-top: 4px solid var(--primary-blue);
        transition: all 0.3s ease;
    }
    
    .stat-box:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 25px rgba(30, 136, 229, 0.15);
    }
    
    .stat-box .value {
        font-size: 32px;
        font-weight: 700;
        color: var(--primary-blue);
    }
    
    .stat-box .label {
        font-size: 13px;
        color: var(--text-gray);
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-top: 8px;
    }
    
    /* Workflow steps */
    .workflow-step {
        display: flex;
        align-items: center;
        padding: 15px;
        background: white;
        border-radius: 10px;
        margin: 10px 0;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        transition: all 0.3s ease;
    }
    
    .workflow-step:hover {
        box-shadow: 0 4px 15px rgba(30, 136, 229, 0.15);
        transform: translateX(5px);
    }
    
    .workflow-step .step-number {
        width: 40px;
        height: 40px;
        background: linear-gradient(135deg, var(--primary-blue), var(--secondary-blue));
        color: white;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        margin-right: 15px;
    }
    
    .workflow-step .step-content {
        flex: 1;
    }
    
    .workflow-step .step-title {
        font-weight: 600;
        color: var(--text-dark);
    }
    
    .workflow-step .step-desc {
        font-size: 13px;
        color: var(--text-gray);
    }
    </style>
    """


def get_footer():
    """Retourne le HTML du footer."""
    return """
    <div class="app-footer">
        💼 <strong>PortfoliOptimiz</strong> v2+.0 &nbsp;|&nbsp; 
        © 2025 — Développé par <strong>Mohamed BAK</strong>
    </div>
    """


def apply_custom_css():
    """Applique le CSS personnalisé via st.markdown."""
    import streamlit as st
    st.markdown(get_custom_css(), unsafe_allow_html=True)


def metric_card(label, value, delta=None, delta_color="normal"):
    """Génère le HTML pour une carte métrique stylisée."""
    delta_html = ""
    if delta is not None:
        color = "#4CAF50" if delta_color == "normal" and delta >= 0 else "#F44336"
        if delta_color == "inverse":
            color = "#F44336" if delta >= 0 else "#4CAF50"
        arrow = "↑" if delta >= 0 else "↓"
        delta_html = f'<span style="color: {color}; font-size: 14px;">{arrow} {abs(delta):.2%}</span>'
    
    return f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {delta_html}
    </div>
    """


def info_box(message, box_type="info"):
    """Génère une boîte d'information stylisée."""
    return f'<div class="{box_type}-box">{message}</div>'


def status_indicator(is_active, label):
    """Génère un indicateur de statut."""
    status_class = "status-active" if is_active else "status-inactive"
    return f'<span class="{status_class}"></span>{label}'


def progress_card(title, value, max_value=100, color="primary"):
    """
    Génère une carte avec barre de progression.
    
    Parameters
    ----------
    title : str
        Titre de la carte
    value : float
        Valeur actuelle
    max_value : float
        Valeur maximale
    color : str
        Couleur (primary, success, warning, danger)
    """
    percentage = (value / max_value) * 100
    
    colors = {
        'primary': '#1E88E5',
        'success': '#4CAF50',
        'warning': '#FF9800',
        'danger': '#F44336'
    }
    bar_color = colors.get(color, colors['primary'])
    
    return f"""
    <div style="background: white; border-radius: 10px; padding: 15px; 
                box-shadow: 0 2px 10px rgba(0,0,0,0.05); margin: 10px 0;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
            <span style="font-weight: 600; color: #1A237E;">{title}</span>
            <span style="color: {bar_color}; font-weight: 600;">{value:.1f}%</span>
        </div>
        <div style="background: #E3F2FD; border-radius: 5px; height: 8px; overflow: hidden;">
            <div style="background: linear-gradient(90deg, {bar_color}, {bar_color}aa); 
                        width: {percentage}%; height: 100%; border-radius: 5px;
                        transition: width 0.5s ease;"></div>
        </div>
    </div>
    """


def comparison_badge(value, threshold, labels=("Bon", "Mauvais"), inverse=False):
    """
    Génère un badge de comparaison.
    
    Parameters
    ----------
    value : float
        Valeur à comparer
    threshold : float
        Seuil de comparaison
    labels : tuple
        Labels (positif, négatif)
    inverse : bool
        Si True, inverse la logique
    """
    is_good = value >= threshold if not inverse else value <= threshold
    
    if is_good:
        bg_color = "#E8F5E9"
        text_color = "#2E7D32"
        icon = "✓"
        label = labels[0]
    else:
        bg_color = "#FFEBEE"
        text_color = "#C62828"
        icon = "✗"
        label = labels[1]
    
    return f"""
    <span style="background: {bg_color}; color: {text_color}; 
                 padding: 4px 12px; border-radius: 12px; font-size: 12px;
                 font-weight: 600;">
        {icon} {label}
    </span>
    """


def kpi_row(kpis):
    """
    Génère une ligne de KPIs.
    
    Parameters
    ----------
    kpis : list of dict
        Liste de dictionnaires avec 'label', 'value', 'format' (optional)
    """
    n = len(kpis)
    width = 100 / n
    
    html = '<div style="display: flex; gap: 15px; margin: 15px 0;">'
    
    for kpi in kpis:
        label = kpi.get('label', '')
        value = kpi.get('value', 0)
        fmt = kpi.get('format', '.2f')
        color = kpi.get('color', '#1E88E5')
        
        if fmt == '%':
            formatted = f"{value:.2%}"
        elif fmt == 'int':
            formatted = f"{int(value):,}"
        elif fmt == 'currency':
            formatted = f"€{value:,.0f}"
        else:
            formatted = f"{value:{fmt}}"
        
        html += f"""
        <div style="flex: 1; background: white; border-radius: 10px; padding: 15px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.05); text-align: center;
                    border-top: 3px solid {color};">
            <div style="font-size: 24px; font-weight: 700; color: {color};">{formatted}</div>
            <div style="font-size: 12px; color: #546E7A; text-transform: uppercase; 
                        letter-spacing: 0.5px; margin-top: 5px;">{label}</div>
        </div>
        """
    
    html += '</div>'
    return html


def gradient_header(title, subtitle=None, icon=None):
    """
    Génère un en-tête avec dégradé.
    
    Parameters
    ----------
    title : str
        Titre principal
    subtitle : str, optional
        Sous-titre
    icon : str, optional
        Emoji ou icône
    """
    icon_html = f'<span style="font-size: 1.5em; margin-right: 10px;">{icon}</span>' if icon else ''
    subtitle_html = f'<p style="color: #BBDEFB; font-size: 14px; margin: 5px 0 0 0;">{subtitle}</p>' if subtitle else ''
    
    return f"""
    <div style="background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                padding: 25px; border-radius: 12px; margin-bottom: 20px;
                box-shadow: 0 4px 20px rgba(30, 136, 229, 0.3);">
        <h2 style="color: white; margin: 0; display: flex; align-items: center;">
            {icon_html}{title}
        </h2>
        {subtitle_html}
    </div>
    """


def stat_comparison_table(data, highlight_best=True):
    """
    Génère un tableau de comparaison stylisé.
    
    Parameters
    ----------
    data : list of dict
        Données à afficher
    highlight_best : bool
        Mettre en évidence les meilleures valeurs
    """
    if not data:
        return ""
    
    headers = list(data[0].keys())
    
    html = """
    <table style="width: 100%; border-collapse: collapse; border-radius: 10px; overflow: hidden;">
        <thead>
            <tr style="background: linear-gradient(90deg, #1E88E5, #42A5F5);">
    """
    
    for header in headers:
        html += f'<th style="color: white; padding: 12px; text-align: left;">{header}</th>'
    
    html += '</tr></thead><tbody>'
    
    for i, row in enumerate(data):
        bg_color = '#F5F9FF' if i % 2 == 0 else 'white'
        html += f'<tr style="background: {bg_color};">'
        
        for header in headers:
            value = row.get(header, '')
            html += f'<td style="padding: 10px; border-bottom: 1px solid #E3F2FD;">{value}</td>'
        
        html += '</tr>'
    
    html += '</tbody></table>'
    return html


def tooltip_icon(text, tooltip):
    """
    Génère une icône avec tooltip.
    
    Parameters
    ----------
    text : str
        Texte ou icône à afficher
    tooltip : str
        Texte du tooltip
    """
    return f"""
    <span style="cursor: help; position: relative;" title="{tooltip}">
        {text}
    </span>
    """


def section_divider(title=None):
    """
    Génère un séparateur de section.
    
    Parameters
    ----------
    title : str, optional
        Titre de la section
    """
    if title:
        return f"""
        <div style="display: flex; align-items: center; margin: 30px 0;">
            <div style="flex: 1; height: 2px; background: linear-gradient(90deg, transparent, #BBDEFB);"></div>
            <span style="padding: 0 15px; color: #1565C0; font-weight: 600; font-size: 14px;
                         text-transform: uppercase; letter-spacing: 1px;">{title}</span>
            <div style="flex: 1; height: 2px; background: linear-gradient(90deg, #BBDEFB, transparent);"></div>
        </div>
        """
    else:
        return '<hr style="border: none; height: 2px; background: linear-gradient(90deg, transparent, #BBDEFB, transparent); margin: 25px 0;">'


def alert_banner(message, alert_type="info", dismissable=False):
    """
    Génère une bannière d'alerte.
    
    Parameters
    ----------
    message : str
        Message à afficher
    alert_type : str
        Type d'alerte (info, success, warning, danger)
    dismissable : bool
        Si l'alerte peut être fermée
    """
    styles = {
        'info': {'bg': '#E3F2FD', 'border': '#1E88E5', 'icon': 'ℹ️'},
        'success': {'bg': '#E8F5E9', 'border': '#4CAF50', 'icon': '✅'},
        'warning': {'bg': '#FFF3E0', 'border': '#FF9800', 'icon': '⚠️'},
        'danger': {'bg': '#FFEBEE', 'border': '#F44336', 'icon': '❌'}
    }
    
    style = styles.get(alert_type, styles['info'])
    
    return f"""
    <div style="background: {style['bg']}; border-left: 4px solid {style['border']};
                padding: 15px 20px; border-radius: 8px; margin: 15px 0;
                display: flex; align-items: center; gap: 12px;">
        <span style="font-size: 20px;">{style['icon']}</span>
        <span style="flex: 1; color: #1A237E;">{message}</span>
    </div>
    """


def portfolio_summary_card(name, return_val, volatility, sharpe, weights_count):
    """
    Génère une carte récapitulative de portefeuille.
    
    Parameters
    ----------
    name : str
        Nom du portefeuille
    return_val : float
        Rendement espéré
    volatility : float
        Volatilité
    sharpe : float
        Ratio de Sharpe
    weights_count : int
        Nombre d'actifs
    """
    sharpe_color = '#4CAF50' if sharpe > 1 else '#FF9800' if sharpe > 0.5 else '#F44336'
    
    return f"""
    <div style="background: linear-gradient(135deg, white, #F5F9FF);
                border-radius: 12px; padding: 20px; margin: 10px 0;
                box-shadow: 0 4px 15px rgba(30, 136, 229, 0.1);
                border: 1px solid #E3F2FD;">
        <div style="font-size: 18px; font-weight: 700; color: #1565C0; margin-bottom: 15px;">
            📊 {name}
        </div>
        <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px;">
            <div>
                <div style="font-size: 11px; color: #546E7A; text-transform: uppercase;">Rendement</div>
                <div style="font-size: 18px; font-weight: 600; color: #1E88E5;">{return_val:.2%}</div>
            </div>
            <div>
                <div style="font-size: 11px; color: #546E7A; text-transform: uppercase;">Volatilité</div>
                <div style="font-size: 18px; font-weight: 600; color: #FF9800;">{volatility:.2%}</div>
            </div>
            <div>
                <div style="font-size: 11px; color: #546E7A; text-transform: uppercase;">Sharpe</div>
                <div style="font-size: 18px; font-weight: 600; color: {sharpe_color};">{sharpe:.3f}</div>
            </div>
            <div>
                <div style="font-size: 11px; color: #546E7A; text-transform: uppercase;">Actifs</div>
                <div style="font-size: 18px; font-weight: 600; color: #1A237E;">{weights_count}</div>
            </div>
        </div>
    </div>
    """


def risk_gauge(value, label, min_val=0, max_val=100, thresholds=None):
    """
    Génère une jauge de risque visuelle.
    
    Parameters
    ----------
    value : float
        Valeur actuelle
    label : str
        Label de la métrique
    min_val : float
        Valeur minimale
    max_val : float
        Valeur maximale
    thresholds : dict
        Seuils {low: x, medium: y}
    """
    if thresholds is None:
        thresholds = {'low': 30, 'medium': 60}
    
    percentage = ((value - min_val) / (max_val - min_val)) * 100
    
    if percentage <= thresholds['low']:
        color = '#4CAF50'
        status = 'Faible'
    elif percentage <= thresholds['medium']:
        color = '#FF9800'
        status = 'Modéré'
    else:
        color = '#F44336'
        status = 'Élevé'
    
    return f"""
    <div style="background: white; border-radius: 10px; padding: 15px; 
                box-shadow: 0 2px 10px rgba(0,0,0,0.05); margin: 10px 0;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
            <span style="font-weight: 600; color: #1A237E;">{label}</span>
            <span style="background: {color}22; color: {color}; padding: 2px 10px;
                         border-radius: 10px; font-size: 12px; font-weight: 600;">{status}</span>
        </div>
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="flex: 1; background: #E3F2FD; border-radius: 10px; height: 12px; overflow: hidden;">
                <div style="background: {color}; width: {percentage}%; height: 100%; border-radius: 10px;
                            transition: width 0.5s ease;"></div>
            </div>
            <span style="font-size: 16px; font-weight: 700; color: {color}; min-width: 60px; text-align: right;">
                {value:.1f}%
            </span>
        </div>
    </div>
    """

import streamlit as st

def entete_app():
    st.markdown("""
    <style>
    @keyframes goldenGlow {
        0% { text-shadow: 0 0 10px #FFD700, 0 0 20px #FFD700, 0 0 30px #FFA000; }
        50% { text-shadow: 0 0 15px #FFD700, 0 0 30px #FFD700, 0 0 45px #FFA000, 0 0 60px #FFA000; }
        100% { text-shadow: 0 0 10px #FFD700, 0 0 20px #FFD700, 0 0 30px #FFA000; }
    }
    
    .portfolio-text {
        background: linear-gradient(45deg, #FFD700 30%, #FFF8DC 50%, #FFD700 70%);
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        font-weight: 800;
        display: inline-block;
    }
    
    .optimiz-text {
        background: linear-gradient(45deg, #FFD700 30%, #FFF8DC 50%, #FFD700 70%);
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        animation: goldenGlow 3s ease-in-out infinite;
        font-weight: 800;
        display: inline-block;
    }
    </style>
    
    <div style='text-align: center; padding: 50px 20px; 
                background: linear-gradient(135deg, #1E88E5 0%, #1565C0 50%, #0D47A1 100%);
                border-radius: 20px; margin-bottom: 30px;
                box-shadow: 0 15px 50px rgba(30, 136, 229, 0.4);
                position: relative; overflow: hidden;'>
        <div style='position: absolute; top: -50px; right: -50px; width: 200px; height: 200px;
                    background: rgba(255,255,255,0.1); border-radius: 50%;'></div>
        <div style='position: absolute; bottom: -30px; left: -30px; width: 150px; height: 150px;
                    background: rgba(255,255,255,0.05); border-radius: 50%;'></div>
        <div style='font-size: 70px; margin-bottom: 15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));'>💼</div>
        <h1 style='font-size: 3.2em; margin: 0; font-weight: 800;
                   text-shadow: 2px 2px 8px rgba(0,0,0,0.3);'>
            <span class='portfolio-text'>Portfoli</span><span class='optimiz-text'>Optimiz</span>
        </h1>
        <p style='color: #B3E5FC; font-size: 1.2em; margin-top: 8px; letter-spacing: 2px;'>
            VERSION 2.0
        </p>
        <p style='color: #B3E5FC; font-size: 1.1em; margin-top: 5px; letter-spacing: 3px; font-weight: 300;'>
            GESTION QUANTITATIVE DE PORTEFEUILLE
        </p>
        <div style='margin-top: 25px; display: flex; justify-content: center; gap: 15px; flex-wrap: wrap;'>
            <span style='background: rgba(255,255,255,0.2); color: white; padding: 10px 20px; 
                         border-radius: 25px; font-size: 0.95em; backdrop-filter: blur(5px);
                         border: 1px solid rgba(255,255,255,0.3);'>📊 Markowitz</span>
            <span style='background: rgba(255,255,255,0.2); color: white; padding: 10px 20px; 
                         border-radius: 25px; font-size: 0.95em; backdrop-filter: blur(5px);
                         border: 1px solid rgba(255,255,255,0.3);'>📈 CAPM</span>
            <span style='background: rgba(255,255,255,0.2); color: white; padding: 10px 20px; 
                         border-radius: 25px; font-size: 0.95em; backdrop-filter: blur(5px);
                         border: 1px solid rgba(255,255,255,0.3);'>⚠️ VaR/CVaR</span>
            <span style='background: rgba(255,255,255,0.2); color: white; padding: 10px 20px; 
                         border-radius: 25px; font-size: 0.95em; backdrop-filter: blur(5px);
                         border: 1px solid rgba(255,255,255,0.3);'>📉 Backtest</span>
        </div>
    </div>
    """, unsafe_allow_html=True)




def entete_compacte():
    st.markdown("""
    <style>
    @keyframes goldenGlow {
        0% { text-shadow: 0 0 10px #FFD700, 0 0 20px #FFD700, 0 0 30px #FFA000; }
        50% { text-shadow: 0 0 15px #FFD700, 0 0 30px #FFD700, 0 0 45px #FFA000, 0 0 60px #FFA000; }
        100% { text-shadow: 0 0 10px #FFD700, 0 0 20px #FFD700, 0 0 30px #FFA000; }
    }
    
    .golden-gradient {
        background: linear-gradient(45deg, #FFD700 30%, #FFF8DC 50%, #FFD700 70%);
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        font-weight: 900;
        display: inline-block;
    }
    
    .golden-text {
        background: linear-gradient(45deg, #FFD700 30%, #FFF8DC 50%, #FFD700 70%);
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        animation: goldenGlow 3s ease-in-out infinite;
        font-weight: 900;
        display: inline-block;
    }
    </style>
    
    <div style='text-align: center; padding: 20px; 
                background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                border-radius: 12px; margin-bottom: 20px;
                box-shadow: 0 8px 25px rgba(30, 136, 229, 0.25);'>
        <h1 style='font-size: 2.5em; margin: 0; font-weight: 800;'>
            <span class='golden-gradient'>Portfoli</span><span class='golden-text'>Optimiz</span>
        </h1>
        <p style='color: #B3E5FC; font-size: 0.9em; margin: 5px 0; letter-spacing: 1px;'>v2.0 - GESTION QUANTITATIVE</p>
        <div style='margin-top: 12px; display: flex; justify-content: center; gap: 8px;'>
            <span style='background: rgba(255, 255, 255, 0.15); color: white; padding: 5px 12px; 
                         border-radius: 20px; font-size: 0.8em; border: 1px solid rgba(255, 255, 255, 0.2);'>📊 Markowitz</span>
            <span style='background: rgba(255, 255, 255, 0.15); color: white; padding: 5px 12px; 
                         border-radius: 20px; font-size: 0.8em; border: 1px solid rgba(255, 255, 255, 0.2);'>📈 CAPM</span>
            <span style='background: rgba(255, 255, 255, 0.15); color: white; padding: 5px 12px; 
                         border-radius: 20px; font-size: 0.8em; border: 1px solid rgba(255, 255, 255, 0.2);'>📉 Backtest</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
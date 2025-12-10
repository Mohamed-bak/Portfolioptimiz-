"""
PortfoliOptimiz - Module d'affichage interactif
Composants UI professionnels pour interprétations et recommandations
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any


def display_metric_card(label: str, value: Any, delta: Optional[str] = None, 
                        color: str = "blue", icon: str = "📊", 
                        help_text: Optional[str] = None):
    """
    Affiche une carte métrique stylisée.
    """
    colors = {
        "blue": ("#1E88E5", "#E3F2FD"),
        "green": ("#4CAF50", "#E8F5E9"),
        "orange": ("#FF9800", "#FFF3E0"),
        "red": ("#F44336", "#FFEBEE"),
        "purple": ("#7B1FA2", "#F3E5F5")
    }
    
    primary, bg = colors.get(color, colors["blue"])
    delta_html = f"<div style='font-size: 12px; color: {primary}; margin-top: 5px;'>{delta}</div>" if delta else ""
    
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, white, {bg}); border-radius: 12px; padding: 20px;
                border-left: 4px solid {primary}; box-shadow: 0 4px 15px rgba(0,0,0,0.08);
                transition: transform 0.3s ease;' 
         title='{help_text or ""}'>
        <div style='display: flex; align-items: center; margin-bottom: 10px;'>
            <span style='font-size: 24px; margin-right: 10px;'>{icon}</span>
            <span style='color: #78909C; font-size: 13px; text-transform: uppercase;'>{label}</span>
        </div>
        <div style='font-size: 28px; font-weight: 700; color: {primary};'>{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


def display_interpretation_box(title: str, interpretations: List[str], 
                               box_type: str = "info", icon: str = "📊"):
    """
    Affiche une boîte d'interprétation stylisée.
    """
    styles = {
        "info": {"bg": "linear-gradient(135deg, #E3F2FD, #BBDEFB)", "border": "#1E88E5", "text": "#1565C0"},
        "success": {"bg": "linear-gradient(135deg, #E8F5E9, #C8E6C9)", "border": "#4CAF50", "text": "#2E7D32"},
        "warning": {"bg": "linear-gradient(135deg, #FFF3E0, #FFE0B2)", "border": "#FF9800", "text": "#E65100"},
        "danger": {"bg": "linear-gradient(135deg, #FFEBEE, #FFCDD2)", "border": "#F44336", "text": "#C62828"}
    }
    
    style = styles.get(box_type, styles["info"])
    
    items_html = "".join([f"<li style='margin: 8px 0; line-height: 1.5;'>{item}</li>" for item in interpretations])
    
    st.markdown(f"""
    <div style='background: {style["bg"]}; border-radius: 12px; padding: 20px;
                border-left: 5px solid {style["border"]}; margin: 15px 0;
                box-shadow: 0 4px 15px rgba(0,0,0,0.05);'>
        <div style='display: flex; align-items: center; margin-bottom: 12px;'>
            <span style='font-size: 24px; margin-right: 10px;'>{icon}</span>
            <span style='font-size: 16px; font-weight: 600; color: {style["text"]};'>{title}</span>
        </div>
        <ul style='margin: 0; padding-left: 20px; color: #37474F;'>
            {items_html}
        </ul>
    </div>
    """, unsafe_allow_html=True)


def display_recommendation_card(recommendations: List[Dict], title: str = "💡 Recommandations"):
    """
    Affiche des recommandations avec priorité.
    """
    priority_styles = {
        "HIGH": {"color": "#F44336", "bg": "#FFEBEE", "icon": "🔴"},
        "MEDIUM": {"color": "#FF9800", "bg": "#FFF3E0", "icon": "🟠"},
        "LOW": {"color": "#4CAF50", "bg": "#E8F5E9", "icon": "🟢"}
    }
    
    st.markdown(f"""
    <div style='background: white; border-radius: 15px; padding: 20px;
                box-shadow: 0 4px 20px rgba(0,0,0,0.08); margin: 15px 0;'>
        <h4 style='color: #1565C0; margin: 0 0 15px 0;'>{title}</h4>
    """, unsafe_allow_html=True)
    
    for rec in recommendations:
        priority = rec.get('priority', 'MEDIUM')
        style = priority_styles.get(priority, priority_styles["MEDIUM"])
        
        st.markdown(f"""
        <div style='background: {style["bg"]}; border-radius: 10px; padding: 15px; margin: 10px 0;
                    border-left: 4px solid {style["color"]};'>
            <div style='display: flex; align-items: center; margin-bottom: 8px;'>
                <span style='margin-right: 10px;'>{style["icon"]}</span>
                <span style='font-weight: 600; color: {style["color"]};'>{rec.get('category', 'Action')}</span>
            </div>
            <div style='color: #37474F; font-weight: 500;'>{rec.get('action', '')}</div>
            <div style='color: #78909C; font-size: 12px; margin-top: 5px;'>{rec.get('justification', '')}</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)


def display_alert_banner(message: str, alert_type: str = "warning"):
    """
    Affiche une bannière d'alerte.
    """
    styles = {
        "info": {"bg": "#E3F2FD", "border": "#1E88E5", "icon": "ℹ️"},
        "success": {"bg": "#E8F5E9", "border": "#4CAF50", "icon": "✅"},
        "warning": {"bg": "#FFF3E0", "border": "#FF9800", "icon": "⚠️"},
        "danger": {"bg": "#FFEBEE", "border": "#F44336", "icon": "🚨"}
    }
    
    style = styles.get(alert_type, styles["warning"])
    
    st.markdown(f"""
    <div style='background: {style["bg"]}; border-left: 5px solid {style["border"]};
                padding: 15px 20px; border-radius: 8px; margin: 15px 0;
                display: flex; align-items: center; gap: 15px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.05);'>
        <span style='font-size: 24px;'>{style["icon"]}</span>
        <span style='color: #37474F; flex: 1;'>{message}</span>
    </div>
    """, unsafe_allow_html=True)


def display_analysis_section(title: str, icon: str = "📊", 
                            description: Optional[str] = None):
    """
    Affiche un header de section d'analyse.
    """
    desc_html = f"<p style='color: #B0BEC5; margin: 5px 0 0 0; font-size: 14px;'>{description}</p>" if description else ""
    
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                padding: 20px 25px; border-radius: 12px; margin: 20px 0 15px 0;
                box-shadow: 0 4px 20px rgba(30, 136, 229, 0.3);'>
        <div style='display: flex; align-items: center;'>
            <span style='font-size: 28px; margin-right: 15px;'>{icon}</span>
            <div>
                <h3 style='color: white; margin: 0; font-size: 20px;'>{title}</h3>
                {desc_html}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def display_score_gauge(score: float, label: str, max_score: float = 100,
                       thresholds: Dict = None):
    """
    Affiche une jauge de score.
    """
    if thresholds is None:
        thresholds = {"low": 33, "medium": 66}
    
    percentage = (score / max_score) * 100
    
    if percentage <= thresholds["low"]:
        color = "#F44336"
        status = "Faible"
    elif percentage <= thresholds["medium"]:
        color = "#FF9800"
        status = "Modéré"
    else:
        color = "#4CAF50"
        status = "Bon"
    
    st.markdown(f"""
    <div style='background: white; border-radius: 12px; padding: 20px;
                box-shadow: 0 4px 15px rgba(0,0,0,0.08); margin: 10px 0;'>
        <div style='display: flex; justify-content: space-between; margin-bottom: 10px;'>
            <span style='font-weight: 600; color: #1A237E;'>{label}</span>
            <span style='background: {color}22; color: {color}; padding: 4px 12px;
                         border-radius: 15px; font-size: 12px; font-weight: 600;'>{status}</span>
        </div>
        <div style='display: flex; align-items: center; gap: 15px;'>
            <div style='flex: 1; background: #E0E0E0; border-radius: 10px; height: 12px; overflow: hidden;'>
                <div style='background: linear-gradient(90deg, {color}, {color}CC); width: {percentage}%; 
                            height: 100%; border-radius: 10px; transition: width 0.5s ease;'></div>
            </div>
            <span style='font-size: 18px; font-weight: 700; color: {color}; min-width: 50px;'>
                {score:.1f}
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def display_comparison_table(data: pd.DataFrame, highlight_col: str = None,
                            highlight_best: str = "max"):
    """
    Affiche un tableau de comparaison stylisé.
    """
    html = """
    <div style='overflow-x: auto;'>
    <table style='width: 100%; border-collapse: collapse; border-radius: 12px; overflow: hidden;
                  box-shadow: 0 4px 15px rgba(0,0,0,0.08);'>
        <thead>
            <tr style='background: linear-gradient(90deg, #1E88E5, #42A5F5);'>
    """
    
    for col in data.columns:
        html += f"<th style='color: white; padding: 15px; text-align: left; font-weight: 600;'>{col}</th>"
    
    html += "</tr></thead><tbody>"
    
    # Trouver la meilleure valeur si highlight
    best_idx = None
    if highlight_col and highlight_col in data.columns:
        if highlight_best == "max":
            best_idx = data[highlight_col].idxmax()
        else:
            best_idx = data[highlight_col].idxmin()
    
    for idx, row in data.iterrows():
        bg = "#F5F9FF" if idx % 2 == 0 else "white"
        if idx == best_idx:
            bg = "#E8F5E9"
        
        html += f"<tr style='background: {bg};'>"
        for col in data.columns:
            val = row[col]
            if isinstance(val, float):
                val = f"{val:.4f}"
            
            style = "padding: 12px; border-bottom: 1px solid #E3F2FD;"
            if idx == best_idx and col == highlight_col:
                style += " font-weight: 700; color: #2E7D32;"
            
            html += f"<td style='{style}'>{val}</td>"
        html += "</tr>"
    
    html += "</tbody></table></div>"
    st.markdown(html, unsafe_allow_html=True)


def display_summary_dashboard(metrics: Dict[str, Any]):
    """
    Affiche un dashboard résumé avec les métriques clés.
    """
    st.markdown("""
    <div style='background: linear-gradient(135deg, #1E88E5 0%, #0D47A1 100%);
                border-radius: 15px; padding: 25px; margin: 20px 0;
                box-shadow: 0 8px 30px rgba(30, 136, 229, 0.3);'>
        <h3 style='color: white; margin: 0 0 20px 0; text-align: center;'>📊 Résumé Exécutif</h3>
    """, unsafe_allow_html=True)
    
    cols = st.columns(len(metrics))
    
    for i, (key, data) in enumerate(metrics.items()):
        with cols[i]:
            st.markdown(f"""
            <div style='background: rgba(255,255,255,0.15); border-radius: 10px; padding: 15px; text-align: center;'>
                <div style='color: #B3E5FC; font-size: 12px; text-transform: uppercase;'>{data.get('label', key)}</div>
                <div style='color: white; font-size: 24px; font-weight: 700; margin: 8px 0;'>{data.get('value', '-')}</div>
                <div style='color: #81D4FA; font-size: 11px;'>{data.get('delta', '')}</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)


def display_expandable_analysis(title: str, content_func, icon: str = "📊", 
                               default_expanded: bool = False):
    """
    Crée une section d'analyse extensible.
    """
    with st.expander(f"{icon} {title}", expanded=default_expanded):
        content_func()


def display_action_buttons(buttons: List[Dict]):
    """
    Affiche des boutons d'action stylisés.
    """
    cols = st.columns(len(buttons))
    
    results = {}
    for i, btn in enumerate(buttons):
        with cols[i]:
            if st.button(
                f"{btn.get('icon', '')} {btn.get('label', 'Action')}",
                key=btn.get('key', f'btn_{i}'),
                use_container_width=True,
                type=btn.get('type', 'secondary')
            ):
                results[btn.get('key', f'btn_{i}')] = True
    
    return results


def display_risk_traffic_light(var_pct: float, cvar_pct: float, max_dd: float):
    """
    Affiche un feu tricolore du risque.
    """
    # Évaluation du risque
    risk_score = 0
    
    if var_pct > 0.05:
        risk_score += 2
    elif var_pct > 0.03:
        risk_score += 1
    
    if cvar_pct > 0.07:
        risk_score += 2
    elif cvar_pct > 0.04:
        risk_score += 1
    
    if abs(max_dd) > 0.25:
        risk_score += 2
    elif abs(max_dd) > 0.15:
        risk_score += 1
    
    if risk_score >= 4:
        color = "#F44336"
        status = "RISQUE ÉLEVÉ"
        icon = "🔴"
    elif risk_score >= 2:
        color = "#FF9800"
        status = "RISQUE MODÉRÉ"
        icon = "🟠"
    else:
        color = "#4CAF50"
        status = "RISQUE FAIBLE"
        icon = "🟢"
    
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, {color}15, {color}05);
                border: 2px solid {color}; border-radius: 15px; padding: 20px;
                text-align: center; margin: 15px 0;'>
        <div style='font-size: 48px; margin-bottom: 10px;'>{icon}</div>
        <div style='font-size: 18px; font-weight: 700; color: {color};'>{status}</div>
        <div style='margin-top: 15px; display: flex; justify-content: space-around;'>
            <div>
                <div style='color: #78909C; font-size: 11px;'>VaR</div>
                <div style='font-weight: 600; color: #37474F;'>{var_pct:.2%}</div>
            </div>
            <div>
                <div style='color: #78909C; font-size: 11px;'>CVaR</div>
                <div style='font-weight: 600; color: #37474F;'>{cvar_pct:.2%}</div>
            </div>
            <div>
                <div style='color: #78909C; font-size: 11px;'>Max DD</div>
                <div style='font-weight: 600; color: #37474F;'>{max_dd:.2%}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def display_portfolio_allocation_visual(weights: pd.Series, colors: List[str] = None):
    """
    Affiche une visualisation horizontale de l'allocation.
    """
    if colors is None:
        colors = ['#1E88E5', '#42A5F5', '#64B5F6', '#90CAF9', '#BBDEFB',
                  '#4CAF50', '#66BB6A', '#81C784', '#A5D6A7', '#C8E6C9']
    
    weights_sorted = weights.sort_values(ascending=False)
    
    html = "<div style='background: white; border-radius: 12px; padding: 20px; box-shadow: 0 4px 15px rgba(0,0,0,0.08);'>"
    html += "<h4 style='color: #1565C0; margin: 0 0 15px 0;'>📊 Allocation du Portefeuille</h4>"
    
    # Barre horizontale
    html += "<div style='display: flex; height: 30px; border-radius: 8px; overflow: hidden; margin-bottom: 15px;'>"
    for i, (asset, weight) in enumerate(weights_sorted.items()):
        if weight > 0.01:
            color = colors[i % len(colors)]
            html += f"<div style='background: {color}; width: {weight*100}%; ' title='{asset}: {weight:.1%}'></div>"
    html += "</div>"
    
    # Légende
    html += "<div style='display: flex; flex-wrap: wrap; gap: 10px;'>"
    for i, (asset, weight) in enumerate(weights_sorted.items()):
        if weight > 0.01:
            color = colors[i % len(colors)]
            html += f"""
            <div style='display: flex; align-items: center; padding: 5px 10px; 
                        background: {color}22; border-radius: 15px;'>
                <div style='width: 12px; height: 12px; background: {color}; 
                            border-radius: 50%; margin-right: 8px;'></div>
                <span style='font-size: 12px;'><strong>{asset}</strong>: {weight:.1%}</span>
            </div>
            """
    html += "</div></div>"
    
    st.markdown(html, unsafe_allow_html=True)


def display_performance_summary(metrics: Dict):
    """
    Affiche un résumé de performance avec indicateurs visuels.
    """
    sharpe = metrics.get('sharpe_ratio', 0)
    ret = metrics.get('total_return', 0)
    vol = metrics.get('volatility', 0)
    max_dd = metrics.get('max_drawdown', 0)
    if isinstance(max_dd, dict):
        max_dd = max_dd.get('max_drawdown', 0)
    
    # Évaluation Sharpe
    if sharpe > 1.5:
        sharpe_eval = ("Excellent", "#4CAF50", "🌟")
    elif sharpe > 1.0:
        sharpe_eval = ("Très bon", "#8BC34A", "✅")
    elif sharpe > 0.5:
        sharpe_eval = ("Bon", "#FF9800", "👍")
    elif sharpe > 0:
        sharpe_eval = ("Modéré", "#FFC107", "📊")
    else:
        sharpe_eval = ("Faible", "#F44336", "⚠️")
    
    st.markdown(f"""
    <div style='background: white; border-radius: 15px; padding: 25px;
                box-shadow: 0 4px 20px rgba(0,0,0,0.08); margin: 15px 0;'>
        <h4 style='color: #1565C0; margin: 0 0 20px 0;'>📈 Résumé de Performance</h4>
        <div style='display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px;'>
            <div style='text-align: center; padding: 15px; background: #E3F2FD; border-radius: 10px;'>
                <div style='font-size: 11px; color: #78909C; text-transform: uppercase;'>Rendement Total</div>
                <div style='font-size: 24px; font-weight: 700; color: {"#4CAF50" if ret > 0 else "#F44336"};'>
                    {ret:+.2%}
                </div>
            </div>
            <div style='text-align: center; padding: 15px; background: #FFF3E0; border-radius: 10px;'>
                <div style='font-size: 11px; color: #78909C; text-transform: uppercase;'>Volatilité</div>
                <div style='font-size: 24px; font-weight: 700; color: #FF9800;'>{vol:.2%}</div>
            </div>
            <div style='text-align: center; padding: 15px; background: {sharpe_eval[1]}22; border-radius: 10px;'>
                <div style='font-size: 11px; color: #78909C; text-transform: uppercase;'>Sharpe {sharpe_eval[2]}</div>
                <div style='font-size: 24px; font-weight: 700; color: {sharpe_eval[1]};'>{sharpe:.3f}</div>
                <div style='font-size: 10px; color: {sharpe_eval[1]};'>{sharpe_eval[0]}</div>
            </div>
            <div style='text-align: center; padding: 15px; background: #FFEBEE; border-radius: 10px;'>
                <div style='font-size: 11px; color: #78909C; text-transform: uppercase;'>Max Drawdown</div>
                <div style='font-size: 24px; font-weight: 700; color: #F44336;'>{max_dd:.2%}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

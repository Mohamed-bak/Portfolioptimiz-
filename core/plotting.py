"""
PortfoliOptimiz - Module de visualisation
Graphiques et visualisations interactives
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Dict, Optional, List


# Palette de couleurs professionnelle
COLORS = {
    'primary': '#1E88E5',
    'secondary': '#42A5F5',
    'accent': '#64B5F6',
    'success': '#4CAF50',
    'warning': '#FF9800',
    'danger': '#F44336',
    'dark': '#1A237E',
    'light': '#BBDEFB',
    'gradient': ['#1A237E', '#1565C0', '#1E88E5', '#42A5F5', '#64B5F6', '#BBDEFB']
}


def plot_price_evolution(
    prices: pd.DataFrame,
    title: str = "Évolution des Prix (Base 100)",
    normalize: bool = True
) -> go.Figure:
    """
    Trace l'évolution des prix des actifs.
    """
    if normalize:
        data = prices / prices.iloc[0] * 100
    else:
        data = prices
    
    fig = go.Figure()
    
    colors = px.colors.qualitative.Set2
    
    for i, col in enumerate(data.columns):
        fig.add_trace(go.Scatter(
            x=data.index,
            y=data[col],
            name=col,
            mode='lines',
            line=dict(color=colors[i % len(colors)], width=2)
        ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Valeur" if not normalize else "Valeur (Base 100)",
        template='plotly_white',
        hovermode='x unified',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    return fig


def plot_returns_distribution(
    returns: pd.DataFrame,
    asset: Optional[str] = None,
    title: str = "Distribution des Rendements"
) -> go.Figure:
    """
    Trace la distribution des rendements avec courbe normale.
    """
    if asset and asset in returns.columns:
        data = returns[asset].dropna()
        title = f"Distribution des Rendements - {asset}"
    else:
        data = returns.stack().dropna() if isinstance(returns, pd.DataFrame) else returns.dropna()
    
    fig = go.Figure()
    
    # Histogramme
    fig.add_trace(go.Histogram(
        x=data,
        nbinsx=50,
        name='Rendements',
        marker_color=COLORS['primary'],
        opacity=0.7,
        histnorm='probability density'
    ))
    
    # Courbe normale théorique
    x_range = np.linspace(data.min(), data.max(), 100)
    from scipy import stats
    normal_pdf = stats.norm.pdf(x_range, data.mean(), data.std())
    
    fig.add_trace(go.Scatter(
        x=x_range,
        y=normal_pdf,
        mode='lines',
        name='Distribution Normale',
        line=dict(color=COLORS['danger'], width=2, dash='dash')
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Rendement",
        yaxis_title="Densité",
        template='plotly_white',
        showlegend=True
    )
    
    return fig


def plot_correlation_heatmap(
    correlation_matrix: pd.DataFrame,
    title: str = "Matrice de Corrélation"
) -> go.Figure:
    """
    Trace une heatmap de corrélation.
    """
    fig = go.Figure(data=go.Heatmap(
        z=correlation_matrix.values,
        x=correlation_matrix.columns,
        y=correlation_matrix.index,
        colorscale='RdBu_r',
        zmid=0,
        text=correlation_matrix.round(2).values,
        texttemplate='%{text}',
        textfont={"size": 10},
        colorbar=dict(title="Corrélation")
    ))
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=500,
        width=600
    )
    
    return fig


def plot_efficient_frontier(
    frontier_data: pd.DataFrame,
    portfolios: Optional[Dict] = None,
    individual_assets: Optional[Dict] = None,
    title: str = "Frontière Efficiente"
) -> go.Figure:
    """
    Trace la frontière efficiente avec les portefeuilles spéciaux.
    """
    fig = go.Figure()
    
    # Frontière efficiente
    fig.add_trace(go.Scatter(
        x=frontier_data['volatility'],
        y=frontier_data['return'],
        mode='lines',
        name='Frontière Efficiente',
        line=dict(color=COLORS['primary'], width=3),
        hovertemplate='Volatilité: %{x:.2%}<br>Rendement: %{y:.2%}<extra></extra>'
    ))
    
    # Coloration par Sharpe
    if 'sharpe' in frontier_data.columns:
        fig.add_trace(go.Scatter(
            x=frontier_data['volatility'],
            y=frontier_data['return'],
            mode='markers',
            marker=dict(
                size=8,
                color=frontier_data['sharpe'],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="Sharpe")
            ),
            name='Sharpe Ratio',
            hovertemplate='Volatilité: %{x:.2%}<br>Rendement: %{y:.2%}<br>Sharpe: %{marker.color:.2f}<extra></extra>'
        ))
    
    # Portefeuilles spéciaux
    if portfolios:
        markers = {'MVP': 'star', 'Max Sharpe': 'diamond', 'Utility': 'square'}
        colors = {'MVP': COLORS['success'], 'Max Sharpe': COLORS['warning'], 'Utility': COLORS['danger']}
        
        for name, port in portfolios.items():
            fig.add_trace(go.Scatter(
                x=[port['volatility']],
                y=[port['expected_return']],
                mode='markers+text',
                name=name,
                marker=dict(
                    size=15,
                    symbol=markers.get(name, 'circle'),
                    color=colors.get(name, COLORS['accent'])
                ),
                text=[name],
                textposition='top center',
                hovertemplate=f'{name}<br>Volatilité: %{{x:.2%}}<br>Rendement: %{{y:.2%}}<extra></extra>'
            ))
    
    # Actifs individuels
    if individual_assets:
        fig.add_trace(go.Scatter(
            x=individual_assets['volatility'],
            y=individual_assets['return'],
            mode='markers+text',
            name='Actifs Individuels',
            marker=dict(size=10, color=COLORS['dark'], symbol='circle-open'),
            text=individual_assets.get('names', []),
            textposition='top center',
            hovertemplate='%{text}<br>Volatilité: %{x:.2%}<br>Rendement: %{y:.2%}<extra></extra>'
        ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Volatilité (σ)",
        yaxis_title="Rendement Espéré (E[R])",
        template='plotly_white',
        hovermode='closest',
        legend=dict(orientation="h", yanchor="bottom", y=1.02)
    )
    
    return fig


def plot_portfolio_weights(
    weights: pd.Series,
    title: str = "Allocation du Portefeuille"
) -> go.Figure:
    """
    Trace les poids du portefeuille en bar chart.
    """
    colors = [COLORS['primary'] if w >= 0 else COLORS['danger'] for w in weights]
    
    fig = go.Figure(data=[
        go.Bar(
            x=weights.index,
            y=weights.values,
            marker_color=colors,
            text=[f'{w:.1%}' for w in weights],
            textposition='outside'
        )
    ])
    
    fig.update_layout(
        title=title,
        xaxis_title="Actif",
        yaxis_title="Poids (%)",
        yaxis_tickformat='.0%',
        template='plotly_white'
    )
    
    return fig


def plot_weights_comparison(
    portfolios: Dict[str, pd.Series],
    title: str = "Comparaison des Allocations"
) -> go.Figure:
    """
    Compare les allocations de plusieurs portefeuilles.
    """
    fig = go.Figure()
    
    colors = px.colors.qualitative.Set2
    
    for i, (name, weights) in enumerate(portfolios.items()):
        fig.add_trace(go.Bar(
            name=name,
            x=weights.index,
            y=weights.values,
            marker_color=colors[i % len(colors)]
        ))
    
    fig.update_layout(
        title=title,
        barmode='group',
        xaxis_title="Actif",
        yaxis_title="Poids (%)",
        yaxis_tickformat='.0%',
        template='plotly_white',
        legend=dict(orientation="h", yanchor="bottom", y=1.02)
    )
    
    return fig


def plot_risk_contributions(
    contributions: pd.Series,
    weights: pd.Series,
    title: str = "Contributions au Risque vs Poids"
) -> go.Figure:
    """
    Compare les contributions au risque avec les poids.
    """
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Poids',
        x=weights.index,
        y=weights.values,
        marker_color=COLORS['primary'],
        opacity=0.7
    ))
    
    fig.add_trace(go.Bar(
        name='Contribution au Risque',
        x=contributions.index,
        y=contributions.values,
        marker_color=COLORS['danger'],
        opacity=0.7
    ))
    
    fig.update_layout(
        title=title,
        barmode='group',
        xaxis_title="Actif",
        yaxis_title="Proportion",
        yaxis_tickformat='.0%',
        template='plotly_white',
        legend=dict(orientation="h", yanchor="bottom", y=1.02)
    )
    
    return fig


def plot_var_histogram(
    returns: pd.Series,
    var_value: float,
    cvar_value: float,
    confidence: float = 0.95,
    title: str = "Distribution des Rendements avec VaR/CVaR"
) -> go.Figure:
    """
    Trace l'histogramme des rendements avec VaR et CVaR.
    """
    fig = go.Figure()
    
    # Histogramme
    fig.add_trace(go.Histogram(
        x=returns,
        nbinsx=50,
        marker_color=COLORS['primary'],
        opacity=0.7,
        name='Rendements'
    ))
    
    # Ligne VaR
    fig.add_vline(
        x=-var_value,
        line_dash="dash",
        line_color=COLORS['warning'],
        annotation_text=f"VaR {confidence:.0%}: {var_value:.2%}",
        annotation_position="top"
    )
    
    # Ligne CVaR
    fig.add_vline(
        x=-cvar_value,
        line_dash="dot",
        line_color=COLORS['danger'],
        annotation_text=f"CVaR: {cvar_value:.2%}",
        annotation_position="top left"
    )
    
    fig.update_layout(
        title=title,
        xaxis_title="Rendement",
        yaxis_title="Fréquence",
        template='plotly_white',
        showlegend=True
    )
    
    return fig


def plot_drawdown(
    cumulative_returns: pd.Series,
    title: str = "Drawdown Historique"
) -> go.Figure:
    """
    Trace le drawdown historique.
    """
    running_max = cumulative_returns.cummax()
    drawdown = (cumulative_returns - running_max) / running_max
    
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.1,
        row_heights=[0.6, 0.4],
        subplot_titles=('Valeur du Portefeuille', 'Drawdown')
    )
    
    # Valeur du portefeuille
    fig.add_trace(
        go.Scatter(
            x=cumulative_returns.index,
            y=cumulative_returns,
            mode='lines',
            name='Valeur',
            line=dict(color=COLORS['primary'], width=2)
        ),
        row=1, col=1
    )
    
    # Drawdown
    fig.add_trace(
        go.Scatter(
            x=drawdown.index,
            y=drawdown,
            mode='lines',
            fill='tozeroy',
            name='Drawdown',
            line=dict(color=COLORS['danger'], width=1),
            fillcolor='rgba(244, 67, 54, 0.3)'
        ),
        row=2, col=1
    )
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        hovermode='x unified',
        showlegend=False,
        height=500
    )
    
    fig.update_yaxes(tickformat='.0%', row=2, col=1)
    
    return fig


def plot_backtest_results(
    portfolio_values: pd.Series,
    benchmark_values: Optional[pd.Series] = None,
    title: str = "Performance du Backtest"
) -> go.Figure:
    """
    Trace les résultats du backtest vs benchmark.
    """
    fig = go.Figure()
    
    # Normaliser à 100
    portfolio_norm = portfolio_values / portfolio_values.iloc[0] * 100
    
    fig.add_trace(go.Scatter(
        x=portfolio_norm.index,
        y=portfolio_norm,
        mode='lines',
        name='Portefeuille',
        line=dict(color=COLORS['primary'], width=2)
    ))
    
    if benchmark_values is not None:
        benchmark_norm = benchmark_values / benchmark_values.iloc[0] * 100
        fig.add_trace(go.Scatter(
            x=benchmark_norm.index,
            y=benchmark_norm,
            mode='lines',
            name='Benchmark',
            line=dict(color=COLORS['dark'], width=2, dash='dash')
        ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Valeur (Base 100)",
        template='plotly_white',
        hovermode='x unified',
        legend=dict(orientation="h", yanchor="bottom", y=1.02)
    )
    
    return fig


def plot_qq_plot(
    returns: pd.Series,
    title: str = "QQ-Plot (Normalité)"
) -> go.Figure:
    """
    Trace un QQ-plot pour évaluer la normalité.
    """
    from scipy import stats
    
    sorted_returns = np.sort(returns.dropna())
    n = len(sorted_returns)
    theoretical_quantiles = stats.norm.ppf(np.linspace(0.01, 0.99, n))
    
    fig = go.Figure()
    
    # Points
    fig.add_trace(go.Scatter(
        x=theoretical_quantiles,
        y=sorted_returns,
        mode='markers',
        name='Données',
        marker=dict(color=COLORS['primary'], size=5)
    ))
    
    # Ligne de référence
    min_val = min(theoretical_quantiles.min(), sorted_returns.min())
    max_val = max(theoretical_quantiles.max(), sorted_returns.max())
    
    fig.add_trace(go.Scatter(
        x=[min_val, max_val],
        y=[min_val * returns.std() + returns.mean(), max_val * returns.std() + returns.mean()],
        mode='lines',
        name='Référence Normale',
        line=dict(color=COLORS['danger'], dash='dash')
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Quantiles Théoriques (Normal)",
        yaxis_title="Quantiles Empiriques",
        template='plotly_white'
    )
    
    return fig


def plot_rolling_metrics(
    returns: pd.Series,
    window: int = 60,
    title: str = "Métriques Roulantes"
) -> go.Figure:
    """
    Trace les métriques roulantes (rendement, volatilité, Sharpe).
    """
    rolling_return = returns.rolling(window).mean() * 252
    rolling_vol = returns.rolling(window).std() * np.sqrt(252)
    rolling_sharpe = rolling_return / rolling_vol
    
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=('Rendement Annualisé', 'Volatilité Annualisée', 'Ratio de Sharpe')
    )
    
    fig.add_trace(
        go.Scatter(x=rolling_return.index, y=rolling_return, name='Rendement',
                   line=dict(color=COLORS['success'])),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(x=rolling_vol.index, y=rolling_vol, name='Volatilité',
                   line=dict(color=COLORS['warning'])),
        row=2, col=1
    )
    
    fig.add_trace(
        go.Scatter(x=rolling_sharpe.index, y=rolling_sharpe, name='Sharpe',
                   line=dict(color=COLORS['primary'])),
        row=3, col=1
    )
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=600,
        showlegend=False
    )
    
    fig.update_yaxes(tickformat='.1%', row=1, col=1)
    fig.update_yaxes(tickformat='.1%', row=2, col=1)
    
    return fig


def plot_capital_market_line(
    rf: float,
    market_return: float,
    market_vol: float,
    frontier_data: pd.DataFrame,
    portfolios: Optional[Dict] = None,
    title: str = "Capital Market Line"
) -> go.Figure:
    """
    Trace la Capital Market Line avec la frontière efficiente.
    """
    fig = plot_efficient_frontier(frontier_data, portfolios, title=title)
    
    # CML
    max_vol = frontier_data['volatility'].max() * 1.2
    cml_vols = np.linspace(0, max_vol, 50)
    cml_returns = rf + (market_return - rf) / market_vol * cml_vols
    
    fig.add_trace(go.Scatter(
        x=cml_vols,
        y=cml_returns,
        mode='lines',
        name='Capital Market Line',
        line=dict(color=COLORS['success'], width=2, dash='dot')
    ))
    
    # Point sans risque
    fig.add_trace(go.Scatter(
        x=[0],
        y=[rf],
        mode='markers+text',
        name='Taux sans risque',
        marker=dict(size=12, color=COLORS['dark'], symbol='diamond'),
        text=['rf'],
        textposition='top right'
    ))
    
    return fig


def create_metric_card(label: str, value: str, delta: Optional[str] = None) -> str:
    """
    Crée une carte métrique HTML.
    """
    delta_html = f'<span style="color: {"green" if delta and delta.startswith("+") else "red"}">{delta}</span>' if delta else ''
    
    return f"""
    <div style="background: linear-gradient(135deg, #fff 0%, #f5f9ff 100%); 
                border-radius: 10px; padding: 15px; text-align: center;
                border-left: 4px solid #1E88E5; margin: 5px;">
        <div style="font-size: 12px; color: #546E7A; text-transform: uppercase;">{label}</div>
        <div style="font-size: 24px; font-weight: bold; color: #1E88E5;">{value}</div>
        {delta_html}
    </div>
    """


def plot_scatter_matrix(
    returns: pd.DataFrame,
    title: str = "Matrice de Dispersion"
) -> go.Figure:
    """
    Trace une matrice de dispersion des rendements.
    """
    fig = px.scatter_matrix(
        returns,
        dimensions=returns.columns,
        color_discrete_sequence=[COLORS['primary']],
        title=title
    )
    
    fig.update_traces(diagonal_visible=False, marker=dict(size=3, opacity=0.5))
    fig.update_layout(template='plotly_white', height=700, width=700)
    
    return fig


def plot_returns_heatmap(
    returns: pd.DataFrame,
    title: str = "Heatmap des Rendements Mensuels"
) -> go.Figure:
    """
    Trace une heatmap des rendements mensuels.
    """
    # Calculer les rendements mensuels
    monthly = returns.resample('M').apply(lambda x: (1 + x).prod() - 1)
    
    fig = go.Figure(data=go.Heatmap(
        z=monthly.values.T,
        x=monthly.index.strftime('%Y-%m'),
        y=monthly.columns,
        colorscale='RdYlGn',
        zmid=0,
        text=np.round(monthly.values.T * 100, 1),
        texttemplate='%{text:.1f}%',
        textfont={"size": 8},
        colorbar=dict(title="Rendement (%)", tickformat='.1%')
    ))
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=400
    )
    
    return fig


def plot_stress_test_results(
    stress_results: pd.DataFrame,
    title: str = "Résultats des Stress Tests"
) -> go.Figure:
    """
    Visualise les résultats des stress tests.
    """
    fig = go.Figure()
    
    colors = [COLORS['danger'] if v < 0 else COLORS['success'] 
              for v in stress_results['Impact'].values]
    
    fig.add_trace(go.Bar(
        x=stress_results['Scénario'],
        y=stress_results['Impact'],
        marker_color=colors,
        text=[f'{v:.1%}' for v in stress_results['Impact']],
        textposition='outside'
    ))
    
    fig.add_hline(y=0, line_dash="dash", line_color="gray")
    
    fig.update_layout(
        title=title,
        xaxis_title="Scénario",
        yaxis_title="Impact sur le Rendement",
        yaxis_tickformat='.1%',
        template='plotly_white'
    )
    
    return fig


def plot_risk_return_scatter(
    assets_data: Dict,
    portfolios: Optional[Dict] = None,
    title: str = "Risque vs Rendement"
) -> go.Figure:
    """
    Scatter plot risque/rendement des actifs.
    """
    fig = go.Figure()
    
    # Actifs individuels
    fig.add_trace(go.Scatter(
        x=assets_data['volatility'],
        y=assets_data['returns'],
        mode='markers+text',
        name='Actifs',
        marker=dict(size=12, color=COLORS['primary'], opacity=0.7),
        text=assets_data['names'],
        textposition='top center',
        hovertemplate='%{text}<br>Vol: %{x:.2%}<br>Rend: %{y:.2%}<extra></extra>'
    ))
    
    # Portefeuilles
    if portfolios:
        for name, port in portfolios.items():
            fig.add_trace(go.Scatter(
                x=[port['volatility']],
                y=[port['expected_return']],
                mode='markers',
                name=name,
                marker=dict(size=15, symbol='star', line=dict(width=2, color='white')),
                hovertemplate=f'{name}<br>Vol: %{{x:.2%}}<br>Rend: %{{y:.2%}}<extra></extra>'
            ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Volatilité",
        yaxis_title="Rendement Espéré",
        xaxis_tickformat='.1%',
        yaxis_tickformat='.1%',
        template='plotly_white'
    )
    
    return fig


def plot_weights_pie(
    weights: pd.Series,
    title: str = "Répartition du Portefeuille"
) -> go.Figure:
    """
    Pie chart des allocations.
    """
    positive_weights = weights[weights > 0.01]
    
    fig = go.Figure(data=[go.Pie(
        labels=positive_weights.index,
        values=positive_weights.values,
        hole=0.4,
        textinfo='label+percent',
        textposition='outside',
        marker=dict(colors=px.colors.qualitative.Set2)
    )])
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        annotations=[dict(text='Allocation', x=0.5, y=0.5, font_size=16, showarrow=False)]
    )
    
    return fig


def plot_performance_attribution(
    contributions: pd.DataFrame,
    title: str = "Attribution de Performance"
) -> go.Figure:
    """
    Waterfall chart d'attribution de performance.
    """
    fig = go.Figure(go.Waterfall(
        name="Attribution",
        orientation="v",
        measure=["relative"] * (len(contributions) - 1) + ["total"],
        x=contributions.index,
        y=contributions['contribution'],
        connector={"line": {"color": COLORS['light']}},
        increasing={"marker": {"color": COLORS['success']}},
        decreasing={"marker": {"color": COLORS['danger']}},
        totals={"marker": {"color": COLORS['primary']}}
    ))
    
    fig.update_layout(
        title=title,
        yaxis_tickformat='.2%',
        template='plotly_white'
    )
    
    return fig


def plot_correlation_network(
    correlation_matrix: pd.DataFrame,
    threshold: float = 0.5,
    title: str = "Réseau de Corrélation"
) -> go.Figure:
    """
    Visualise les corrélations comme un réseau.
    """
    import networkx as nx
    
    # Créer le graphe
    G = nx.Graph()
    
    for asset in correlation_matrix.columns:
        G.add_node(asset)
    
    for i, asset1 in enumerate(correlation_matrix.columns):
        for j, asset2 in enumerate(correlation_matrix.columns):
            if i < j:
                corr = correlation_matrix.iloc[i, j]
                if abs(corr) >= threshold:
                    G.add_edge(asset1, asset2, weight=corr)
    
    pos = nx.spring_layout(G, k=2, iterations=50)
    
    # Edges
    edge_x = []
    edge_y = []
    edge_colors = []
    
    for edge in G.edges(data=True):
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
        edge_colors.append(edge[2]['weight'])
    
    fig = go.Figure()
    
    # Edges
    if edge_x:
        fig.add_trace(go.Scatter(
            x=edge_x, y=edge_y,
            mode='lines',
            line=dict(width=2, color=COLORS['light']),
            hoverinfo='none'
        ))
    
    # Nodes
    node_x = [pos[node][0] for node in G.nodes()]
    node_y = [pos[node][1] for node in G.nodes()]
    
    fig.add_trace(go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        marker=dict(size=30, color=COLORS['primary']),
        text=list(G.nodes()),
        textposition='middle center',
        textfont=dict(color='white', size=10),
        hoverinfo='text'
    ))
    
    fig.update_layout(
        title=title,
        showlegend=False,
        template='plotly_white',
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
    )
    
    return fig


def plot_var_breakdown(
    var_components: Dict,
    title: str = "Décomposition de la VaR"
) -> go.Figure:
    """
    Décompose la VaR par actif.
    """
    assets = list(var_components.keys())
    values = list(var_components.values())
    
    fig = go.Figure(data=[
        go.Bar(
            x=assets,
            y=values,
            marker_color=COLORS['gradient'][:len(assets)],
            text=[f'{v:.2%}' for v in values],
            textposition='outside'
        )
    ])
    
    fig.update_layout(
        title=title,
        xaxis_title="Actif",
        yaxis_title="Contribution à la VaR",
        yaxis_tickformat='.2%',
        template='plotly_white'
    )
    
    return fig


def plot_security_market_line(
    sml_data: pd.DataFrame,
    assets_data: Dict,
    title: str = "Security Market Line (SML)"
) -> go.Figure:
    """
    Trace la Security Market Line avec les actifs.
    """
    fig = go.Figure()
    
    # SML
    fig.add_trace(go.Scatter(
        x=sml_data['beta'],
        y=sml_data['expected_return'],
        mode='lines',
        name='SML',
        line=dict(color=COLORS['primary'], width=2)
    ))
    
    # Actifs
    fig.add_trace(go.Scatter(
        x=assets_data['betas'],
        y=assets_data['returns'],
        mode='markers+text',
        name='Actifs',
        marker=dict(
            size=12,
            color=[COLORS['success'] if r > sml else COLORS['danger'] 
                   for r, sml in zip(assets_data['returns'], assets_data['sml_returns'])]
        ),
        text=assets_data['names'],
        textposition='top center'
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Beta (β)",
        yaxis_title="Rendement Espéré",
        yaxis_tickformat='.1%',
        template='plotly_white'
    )
    
    return fig


def plot_characteristic_line(
    scatter_x: np.ndarray,
    scatter_y: np.ndarray,
    line_x: np.ndarray,
    line_y: np.ndarray,
    alpha: float,
    beta: float,
    r_squared: float,
    title: str = "Ligne Caractéristique"
) -> go.Figure:
    """
    Trace la ligne caractéristique (SCL).
    """
    fig = go.Figure()
    
    # Scatter des points
    fig.add_trace(go.Scatter(
        x=scatter_x,
        y=scatter_y,
        mode='markers',
        name='Observations',
        marker=dict(color=COLORS['primary'], size=5, opacity=0.5)
    ))
    
    # Ligne de régression
    fig.add_trace(go.Scatter(
        x=line_x,
        y=line_y,
        mode='lines',
        name=f'SCL: α={alpha:.2%}, β={beta:.2f}',
        line=dict(color=COLORS['danger'], width=2)
    ))
    
    # Annotation R²
    fig.add_annotation(
        x=0.05, y=0.95,
        xref='paper', yref='paper',
        text=f'R² = {r_squared:.2%}',
        showarrow=False,
        font=dict(size=14),
        bgcolor='white'
    )
    
    fig.update_layout(
        title=title,
        xaxis_title="Excès de rendement du marché",
        yaxis_title="Excès de rendement du portefeuille",
        xaxis_tickformat='.1%',
        yaxis_tickformat='.1%',
        template='plotly_white'
    )
    
    return fig


def plot_monte_carlo_distribution(
    simulated_returns: np.ndarray,
    var_95: float,
    var_99: float,
    title: str = "Distribution Monte Carlo"
) -> go.Figure:
    """
    Visualise la distribution des simulations Monte Carlo.
    """
    fig = go.Figure()
    
    fig.add_trace(go.Histogram(
        x=simulated_returns,
        nbinsx=100,
        marker_color=COLORS['primary'],
        opacity=0.7,
        name='Simulations'
    ))
    
    # VaR 95%
    fig.add_vline(
        x=var_95,
        line_dash="dash",
        line_color=COLORS['warning'],
        annotation_text=f"VaR 95%: {var_95:.1%}"
    )
    
    # VaR 99%
    fig.add_vline(
        x=var_99,
        line_dash="dot",
        line_color=COLORS['danger'],
        annotation_text=f"VaR 99%: {var_99:.1%}"
    )
    
    fig.update_layout(
        title=title,
        xaxis_title="Rendement",
        yaxis_title="Fréquence",
        xaxis_tickformat='.1%',
        template='plotly_white'
    )
    
    return fig


def plot_rolling_correlation(
    returns: pd.DataFrame,
    asset1: str,
    asset2: str,
    window: int = 60,
    title: str = None
) -> go.Figure:
    """
    Trace la corrélation roulante entre deux actifs.
    """
    rolling_corr = returns[asset1].rolling(window).corr(returns[asset2])
    
    if title is None:
        title = f"Corrélation Roulante: {asset1} vs {asset2}"
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=rolling_corr.index,
        y=rolling_corr,
        mode='lines',
        fill='tozeroy',
        line=dict(color=COLORS['primary'], width=2),
        fillcolor='rgba(30, 136, 229, 0.2)'
    ))
    
    fig.add_hline(y=0, line_dash="dash", line_color="gray")
    
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Corrélation",
        yaxis=dict(range=[-1, 1]),
        template='plotly_white'
    )
    
    return fig


def plot_regime_analysis(
    returns: pd.Series,
    regimes: pd.Series,
    title: str = "Analyse des Régimes de Marché"
) -> go.Figure:
    """
    Visualise les régimes de marché détectés.
    """
    cumulative = (1 + returns).cumprod()
    
    fig = go.Figure()
    
    # Zones de régime
    unique_regimes = regimes.unique()
    colors = {'Bull': 'rgba(76, 175, 80, 0.2)', 'Bear': 'rgba(244, 67, 54, 0.2)', 
              'Neutral': 'rgba(158, 158, 158, 0.2)'}
    
    for regime in unique_regimes:
        mask = regimes == regime
        regime_periods = cumulative[mask]
        
        for i, (start, end) in enumerate(_get_consecutive_ranges(regime_periods.index)):
            fig.add_vrect(
                x0=start, x1=end,
                fillcolor=colors.get(regime, 'rgba(200, 200, 200, 0.2)'),
                layer="below",
                line_width=0
            )
    
    # Courbe de performance
    fig.add_trace(go.Scatter(
        x=cumulative.index,
        y=cumulative,
        mode='lines',
        name='Performance',
        line=dict(color=COLORS['dark'], width=2)
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Performance Cumulative",
        template='plotly_white'
    )
    
    return fig


def _get_consecutive_ranges(index):
    """Helper pour trouver les plages consécutives."""
    if len(index) == 0:
        return []
    
    ranges = []
    start = index[0]
    prev = index[0]
    
    for current in index[1:]:
        if (current - prev).days > 5:  # Gap de plus de 5 jours
            ranges.append((start, prev))
            start = current
        prev = current
    
    ranges.append((start, prev))
    return ranges

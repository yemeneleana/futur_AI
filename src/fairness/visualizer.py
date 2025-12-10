"""
Fairness visualization utilities
"""
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List
import pandas as pd


class FairnessVisualizer:
    """
    Generate visualizations for fairness metrics
    """
    
    @staticmethod
    def plot_demographic_parity(rates: Dict[str, float], save_path: str = None):
        """
        Create bar chart for demographic parity
        
        Args:
            rates: Dictionary mapping groups to match rates
            save_path: Optional path to save HTML file
        """
        groups = list(rates.keys())
        values = [rates[g] * 100 for g in groups]
        
        fig = go.Figure(data=[
            go.Bar(
                x=groups,
                y=values,
                marker_color=['#1f77b4' if v < 80 else '#2ca02c' for v in values],
                text=[f'{v:.1f}%' for v in values],
                textposition='auto'
            )
        ])
        
        # Add 80% threshold line
        fig.add_hline(
            y=80,
            line_dash="dash",
            line_color="red",
            annotation_text="80% Rule Threshold"
        )
        
        fig.update_layout(
            title='Match Rates by Demographic Group',
            xaxis_title='Demographic Group',
            yaxis_title='Match Rate (%)',
            yaxis_range=[0, 100],
            showlegend=False
        )
        
        if save_path:
            fig.write_html(save_path)
            print(f"  📊 Saved chart to {save_path}")
        
        return fig
    
    @staticmethod
    def plot_score_distribution(
        records: List[Dict],
        protected_attribute: str,
        save_path: str = None
    ):
        """
        Create box plot showing score distribution by group
        
        Args:
            records: List of match records
            protected_attribute: Attribute to group by
            save_path: Optional path to save HTML file
        """
        # Prepare data
        groups = []
        scores = []
        
        for record in records:
            group = record.get(protected_attribute)
            score = record.get('match_score')
            if group and score is not None:
                groups.append(group)
                scores.append(score)
        
        df = pd.DataFrame({
            'Group': groups,
            'Match Score': scores
        })
        
        fig = px.box(
            df,
            x='Group',
            y='Match Score',
            title=f'Match Score Distribution by {protected_attribute.title()}',
            color='Group'
        )
        
        fig.update_layout(showlegend=False)
        
        if save_path:
            fig.write_html(save_path)
            print(f"  📊 Saved chart to {save_path}")
        
        return fig
    
    @staticmethod
    def plot_before_after_comparison(
        metrics_before: Dict,
        metrics_after: Dict,
        save_path: str = None
    ):
        """
        Create comparison chart for before/after mitigation
        
        Args:
            metrics_before: Metrics before mitigation
            metrics_after: Metrics after mitigation
            save_path: Optional path to save HTML file
        """
        metrics = ['Disparate Impact', 'Stat. Parity Diff', 'Individual Fairness']
        before = [
            metrics_before['disparate_impact_ratio'],
            metrics_before['statistical_parity_difference'],
            metrics_before['individual_fairness_score']
        ]
        after = [
            metrics_after['disparate_impact_ratio'],
            metrics_after['statistical_parity_difference'],
            metrics_after['individual_fairness_score']
        ]
        
        fig = go.Figure(data=[
            go.Bar(name='Before', x=metrics, y=before, marker_color='#d62728'),
            go.Bar(name='After', x=metrics, y=after, marker_color='#2ca02c')
        ])
        
        fig.update_layout(
            title='Fairness Metrics: Before vs After Mitigation',
            xaxis_title='Metric',
            yaxis_title='Value',
            barmode='group',
            yaxis_range=[0, 1]
        )
        
        if save_path:
            fig.write_html(save_path)
            print(f"  📊 Saved chart to {save_path}")
        
        return fig
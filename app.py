"""
PhonePe Pulse - Interactive Data Visualization Dashboard

This Streamlit application provides interactive visualizations and insights
for PhonePe transaction, user, and insurance data.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sqlite3
from pathlib import Path
import sys

# Add src directory to path
sys.path.append('.')
from src.business_queries import BUSINESS_QUERIES


# Page configuration
st.set_page_config(
    page_title="PhonePe Pulse Analytics",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #5f259f;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #6f42c1;
        padding: 0.5rem 0;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 4px solid #5f259f;
    }
    .stMetric {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_database_connection():
    """Create and cache database connection."""
    db_path = "./phonepe_pulse.db"
    if not Path(db_path).exists():
        st.error(f"Database not found at {db_path}. Please run data extraction first.")
        st.stop()
    return sqlite3.connect(db_path, check_same_thread=False)


@st.cache_data
def execute_query(query: str) -> pd.DataFrame:
    """Execute SQL query and return results as DataFrame."""
    conn = get_database_connection()
    return pd.read_sql_query(query, conn)


@st.cache_data
def get_available_years():
    """Get list of available years from database."""
    query = "SELECT DISTINCT year FROM aggregated_transaction ORDER BY year DESC"
    df = execute_query(query)
    return df['year'].tolist()


@st.cache_data
def get_available_states():
    """Get list of available states from database."""
    query = "SELECT DISTINCT state FROM aggregated_transaction WHERE state IS NOT NULL ORDER BY state"
    df = execute_query(query)
    return df['state'].tolist()


def format_currency(value):
    """Format currency values in Indian format (Crores/Lakhs)."""
    if value >= 1e7:
        return f"₹{value/1e7:.2f} Cr"
    elif value >= 1e5:
        return f"₹{value/1e5:.2f} L"
    elif value >= 1e3:
        return f"₹{value/1e3:.2f} K"
    else:
        return f"₹{value:.2f}"


def format_number(value):
    """Format large numbers."""
    if value >= 1e7:
        return f"{value/1e7:.2f} Cr"
    elif value >= 1e5:
        return f"{value/1e5:.2f} L"
    elif value >= 1e3:
        return f"{value/1e3:.2f} K"
    else:
        return f"{value:.0f}"


# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Main application function."""

    # Header
    st.markdown('<h1 class="main-header">📱 PhonePe Pulse Analytics Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("### Explore Transaction Insights, User Engagement, and Insurance Trends")
    st.markdown("---")

    # Sidebar
    with st.sidebar:
        st.image("https://www.phonepe.com/webstatic/4.1.0/static/media/logo.3d62adf0.svg", width=200)
        st.markdown("## Navigation")

        page = st.selectbox(
            "Select Analysis Page",
            [
                "🏠 Overview Dashboard",
                "💰 Transaction Analysis",
                "👥 User Analytics",
                "🛡️ Insurance Insights",
                "🗺️ Geographical Analysis",
                "📊 Comparative Analysis",
                "🔍 Custom Query"
            ]
        )

        st.markdown("---")
        st.markdown("### Filters")

        # Year filter
        available_years = get_available_years()
        selected_years = st.multiselect(
            "Select Years",
            options=available_years,
            default=available_years[:2] if len(available_years) >= 2 else available_years
        )

        # Quarter filter
        selected_quarters = st.multiselect(
            "Select Quarters",
            options=[1, 2, 3, 4],
            default=[1, 2, 3, 4]
        )

        st.markdown("---")
        st.markdown("### About")
        st.info(
            "This dashboard provides comprehensive analytics on PhonePe's "
            "digital payment ecosystem including transactions, user engagement, "
            "and insurance data across India."
        )

    # Route to appropriate page
    if page == "🏠 Overview Dashboard":
        show_overview_dashboard(selected_years, selected_quarters)
    elif page == "💰 Transaction Analysis":
        show_transaction_analysis(selected_years, selected_quarters)
    elif page == "👥 User Analytics":
        show_user_analytics(selected_years, selected_quarters)
    elif page == "🛡️ Insurance Insights":
        show_insurance_insights(selected_years, selected_quarters)
    elif page == "🗺️ Geographical Analysis":
        show_geographical_analysis(selected_years, selected_quarters)
    elif page == "📊 Comparative Analysis":
        show_comparative_analysis(selected_years, selected_quarters)
    elif page == "🔍 Custom Query":
        show_custom_query()


# ============================================================================
# PAGE FUNCTIONS
# ============================================================================

def show_overview_dashboard(years, quarters):
    """Display overview dashboard with key metrics."""
    st.markdown('<h2 class="sub-header">📊 Overview Dashboard</h2>', unsafe_allow_html=True)

    # Overall metrics
    col1, col2, col3, col4 = st.columns(4)

    # Total transactions
    query = f"""
    SELECT SUM(transaction_count) as total, SUM(transaction_amount) as amount
    FROM aggregated_transaction
    WHERE year IN ({','.join(map(str, years))})
      AND quarter IN ({','.join(map(str, quarters))})
      AND state IS NOT NULL
    """
    df = execute_query(query)

    with col1:
        st.metric(
            "Total Transactions",
            format_number(df['total'].iloc[0]),
            help="Total number of transactions"
        )

    with col2:
        st.metric(
            "Total Amount",
            format_currency(df['amount'].iloc[0]),
            help="Total transaction amount"
        )

    # Total users
    query = f"""
    SELECT SUM(registered_users) as total_users, SUM(app_opens) as total_opens
    FROM aggregated_user
    WHERE year IN ({','.join(map(str, years))})
      AND quarter IN ({','.join(map(str, quarters))})
      AND state IS NOT NULL
    """
    df = execute_query(query)

    with col3:
        st.metric(
            "Registered Users",
            format_number(df['total_users'].iloc[0]),
            help="Total registered users"
        )

    with col4:
        st.metric(
            "App Opens",
            format_number(df['total_opens'].iloc[0]),
            help="Total app opens"
        )

    st.markdown("---")

    # Charts
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📈 Quarterly Transaction Trends")
        df = execute_query(BUSINESS_QUERIES['transaction_trends_quarterly'])
        df = df[df['year'].isin(years) & df['quarter'].isin(quarters)]
        df['period'] = df['year'].astype(str) + '-Q' + df['quarter'].astype(str)

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df['period'],
            y=df['total_amount'],
            mode='lines+markers',
            name='Total Amount',
            line=dict(color='#5f259f', width=3),
            marker=dict(size=8)
        ))
        fig.update_layout(
            xaxis_title="Quarter",
            yaxis_title="Transaction Amount (₹)",
            hovermode='x unified',
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### 🎯 Payment Category Distribution")
        df = execute_query(BUSINESS_QUERIES['payment_category_distribution'])

        fig = px.pie(
            df,
            values='total_amount',
            names='transaction_type',
            title='',
            color_discrete_sequence=px.colors.sequential.Purples_r
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    # Top states
    st.markdown("#### 🏆 Top 10 States by Transaction Volume")

    df = execute_query(BUSINESS_QUERIES['top_states_by_volume'])

    fig = px.bar(
        df,
        x='state',
        y='total_amount',
        color='total_amount',
        color_continuous_scale='Purples',
        text='total_amount',
        labels={'total_amount': 'Transaction Amount (₹)', 'state': 'State'}
    )
    fig.update_traces(texttemplate='%{text:.2s}', textposition='outside')
    fig.update_layout(height=500, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)


def show_transaction_analysis(years, quarters):
    """Display detailed transaction analysis."""
    st.markdown('<h2 class="sub-header">💰 Transaction Analysis</h2>', unsafe_allow_html=True)

    # Transaction trends by category
    st.markdown("#### Transaction Trends by Payment Category")

    df = execute_query(BUSINESS_QUERIES['transaction_by_category'])
    df = df[df['year'].isin(years) & df['quarter'].isin(quarters)]
    df['period'] = df['year'].astype(str) + '-Q' + df['quarter'].astype(str)

    fig = px.line(
        df,
        x='period',
        y='total_amount',
        color='transaction_type',
        markers=True,
        labels={'total_amount': 'Transaction Amount (₹)', 'period': 'Quarter'},
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig.update_layout(height=500, hovermode='x unified')
    st.plotly_chart(fig, use_container_width=True)

    # Year-over-Year Growth
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📈 Year-over-Year Growth")
        df = execute_query(BUSINESS_QUERIES['yoy_growth'])
        df = df[df['year'].isin(years)]

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=df['year'],
            y=df['transaction_growth_pct'],
            name='Transaction Growth %',
            marker_color='#5f259f'
        ))
        fig.add_trace(go.Bar(
            x=df['year'],
            y=df['amount_growth_pct'],
            name='Amount Growth %',
            marker_color='#9d72c5'
        ))
        fig.update_layout(
            barmode='group',
            xaxis_title="Year",
            yaxis_title="Growth Percentage (%)",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### 🎯 Top States by Transaction Count")
        df = execute_query(BUSINESS_QUERIES['top_states_by_count'])

        fig = px.bar(
            df.head(10),
            y='state',
            x='total_transactions',
            orientation='h',
            color='total_transactions',
            color_continuous_scale='Purples',
            labels={'total_transactions': 'Total Transactions', 'state': 'State'}
        )
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    # Detailed data table
    with st.expander("📋 View Detailed Transaction Data"):
        st.dataframe(df, use_container_width=True)


def show_user_analytics(years, quarters):
    """Display user analytics."""
    st.markdown('<h2 class="sub-header">👥 User Analytics</h2>', unsafe_allow_html=True)

    # User growth trends
    st.markdown("#### User Growth Trends")

    df = execute_query(BUSINESS_QUERIES['user_growth_trends'])
    df = df[df['year'].isin(years) & df['quarter'].isin(quarters)]
    df['period'] = df['year'].astype(str) + '-Q' + df['quarter'].astype(str)

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(x=df['period'], y=df['total_registered_users'], name='Registered Users',
               marker_color='#5f259f'),
        secondary_y=False
    )

    fig.add_trace(
        go.Scatter(x=df['period'], y=df['avg_app_opens_per_user'], name='Avg App Opens/User',
                   mode='lines+markers', marker_color='#ff6b6b'),
        secondary_y=True
    )

    fig.update_xaxes(title_text="Quarter")
    fig.update_yaxes(title_text="Registered Users", secondary_y=False)
    fig.update_yaxes(title_text="Avg App Opens per User", secondary_y=True)
    fig.update_layout(height=500, hovermode='x unified')

    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📱 Device Brand Distribution")
        df = execute_query(BUSINESS_QUERIES['device_brand_analysis'])

        fig = px.treemap(
            df,
            path=['brand'],
            values='total_users',
            color='total_users',
            color_continuous_scale='Purples',
            title=''
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### 🏆 Top States by User Base")
        df = execute_query(BUSINESS_QUERIES['top_states_by_users'])

        fig = px.bar(
            df,
            y='state',
            x='total_users',
            orientation='h',
            color='avg_app_opens_per_user',
            color_continuous_scale='Purples',
            labels={'total_users': 'Total Users', 'state': 'State',
                    'avg_app_opens_per_user': 'Avg App Opens'}
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)


def show_insurance_insights(years, quarters):
    """Display insurance insights."""
    st.markdown('<h2 class="sub-header">🛡️ Insurance Insights</h2>', unsafe_allow_html=True)

    # Insurance trends
    st.markdown("#### Insurance Transaction Trends")

    df = execute_query(BUSINESS_QUERIES['insurance_trends'])
    df = df[df['year'].isin(years) & df['quarter'].isin(quarters)]
    df['period'] = df['year'].astype(str) + '-Q' + df['quarter'].astype(str)

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(x=df['period'], y=df['total_insurance_amount'], name='Total Premium',
               marker_color='#5f259f'),
        secondary_y=False
    )

    fig.add_trace(
        go.Scatter(x=df['period'], y=df['total_insurance_transactions'],
                   name='Total Policies', mode='lines+markers', marker_color='#ff6b6b'),
        secondary_y=True
    )

    fig.update_xaxes(title_text="Quarter")
    fig.update_yaxes(title_text="Total Premium (₹)", secondary_y=False)
    fig.update_yaxes(title_text="Total Policies", secondary_y=True)
    fig.update_layout(height=500, hovermode='x unified')

    st.plotly_chart(fig, use_container_width=True)

    # Top states
    st.markdown("#### 🏆 Top States for Insurance")

    df = execute_query(BUSINESS_QUERIES['top_states_insurance'])

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            df,
            x='state',
            y='total_premium_collected',
            color='total_premium_collected',
            color_continuous_scale='Purples',
            labels={'total_premium_collected': 'Total Premium (₹)', 'state': 'State'}
        )
        fig.update_layout(height=400, showlegend=False, xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.scatter(
            df,
            x='total_policies',
            y='avg_premium_per_policy',
            size='total_premium_collected',
            color='state',
            labels={
                'total_policies': 'Total Policies',
                'avg_premium_per_policy': 'Avg Premium per Policy (₹)',
                'state': 'State'
            }
        )
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)


def show_geographical_analysis(years, quarters):
    """Display geographical analysis."""
    st.markdown('<h2 class="sub-header">🗺️ Geographical Analysis</h2>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["Districts", "Pincodes", "State Comparison"])

    with tab1:
        st.markdown("#### Top 20 Districts by Transaction Volume")
        df = execute_query(BUSINESS_QUERIES['top_districts'])

        fig = px.bar(
            df,
            x='total_amount',
            y='district',
            color='state',
            orientation='h',
            labels={'total_amount': 'Transaction Amount (₹)', 'district': 'District'},
            hover_data=['total_transactions']
        )
        fig.update_layout(height=600)
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        st.markdown("#### Top 20 Pincodes by Transaction Volume")
        df = execute_query(BUSINESS_QUERIES['top_pincodes'])

        fig = px.bar(
            df,
            x='total_amount',
            y='pincode',
            color='state',
            orientation='h',
            labels={'total_amount': 'Transaction Amount (₹)', 'pincode': 'Pincode'},
            hover_data=['total_transactions']
        )
        fig.update_layout(height=600)
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.markdown("#### State-wise Transaction and User Comparison")
        # Use a simpler query for SQLite
        query = """
        SELECT
            t.state,
            SUM(t.transaction_count) as total_transactions,
            SUM(t.transaction_amount) as total_amount,
            u.total_users,
            ROUND(SUM(t.transaction_amount) * 1.0 / u.total_users, 2) as amount_per_user
        FROM aggregated_transaction t
        JOIN (
            SELECT state, SUM(registered_users) as total_users
            FROM aggregated_user
            WHERE state IS NOT NULL
            GROUP BY state
        ) u ON t.state = u.state
        WHERE t.state IS NOT NULL
        GROUP BY t.state, u.total_users
        ORDER BY total_amount DESC
        """
        df = execute_query(query)

        fig = px.scatter(
            df,
            x='total_users',
            y='total_amount',
            size='total_transactions',
            color='amount_per_user',
            hover_data=['state'],
            labels={
                'total_users': 'Total Users',
                'total_amount': 'Total Transaction Amount (₹)',
                'amount_per_user': 'Amount per User (₹)'
            },
            color_continuous_scale='Purples'
        )
        fig.update_layout(height=600)
        st.plotly_chart(fig, use_container_width=True)


def show_comparative_analysis(years, quarters):
    """Display comparative analysis."""
    st.markdown('<h2 class="sub-header">📊 Comparative Analysis</h2>', unsafe_allow_html=True)

    # Transaction type preference by state
    st.markdown("#### Transaction Type Preference by State")

    df = execute_query(BUSINESS_QUERIES['transaction_type_by_state'])

    # Select top states
    top_states = df.groupby('state')['amount'].sum().nlargest(10).index
    df_filtered = df[df['state'].isin(top_states)]

    fig = px.bar(
        df_filtered,
        x='state',
        y='amount',
        color='transaction_type',
        barmode='stack',
        labels={'amount': 'Transaction Amount (₹)', 'state': 'State'},
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig.update_layout(height=500, xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

    # High-value transaction states
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 💎 High Average Transaction Value States")
        df = execute_query(BUSINESS_QUERIES['high_value_states'])

        fig = px.bar(
            df.head(10),
            x='state',
            y='avg_transaction_value',
            color='avg_transaction_value',
            color_continuous_scale='Purples',
            labels={'avg_transaction_value': 'Avg Transaction Value (₹)', 'state': 'State'}
        )
        fig.update_layout(height=400, showlegend=False, xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### 📊 Quarterly Performance Comparison")
        df = execute_query(BUSINESS_QUERIES['quarterly_performance'])
        df = df[df['year'].isin(years) & df['quarter'].isin(quarters)]
        df['period'] = df['year'].astype(str) + '-Q' + df['quarter'].astype(str)

        fig = px.bar(
            df,
            x='period',
            y='value',
            color='category',
            barmode='group',
            labels={'value': 'Amount (₹)', 'period': 'Quarter'},
            color_discrete_map={'Transactions': '#5f259f', 'Insurance': '#9d72c5'}
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)


def show_custom_query():
    """Display custom query interface."""
    st.markdown('<h2 class="sub-header">🔍 Custom SQL Query</h2>', unsafe_allow_html=True)

    st.info("Write your own SQL query to explore the data. Available tables: "
            "aggregated_transaction, aggregated_user, aggregated_user_device, aggregated_insurance, "
            "map_transaction, map_user, map_insurance, top_transaction_district, top_transaction_pincode, "
            "top_user_district, top_user_pincode, top_insurance_district, top_insurance_pincode")

    # Sample queries
    sample_queries = {
        "Top 5 States - Latest Quarter": """
SELECT state, SUM(transaction_amount) as total_amount
FROM aggregated_transaction
WHERE year = (SELECT MAX(year) FROM aggregated_transaction)
  AND quarter = (SELECT MAX(quarter) FROM aggregated_transaction WHERE year = (SELECT MAX(year) FROM aggregated_transaction))
  AND state IS NOT NULL
GROUP BY state
ORDER BY total_amount DESC
LIMIT 5;
        """,
        "Monthly Active Users Trend": """
SELECT year, quarter, SUM(app_opens) as total_app_opens
FROM aggregated_user
WHERE state IS NOT NULL
GROUP BY year, quarter
ORDER BY year, quarter;
        """,
        "Device Brand Market Share": """
SELECT brand, SUM(user_count) as users, ROUND(AVG(user_percentage), 2) as avg_share
FROM aggregated_user_device
WHERE state IS NOT NULL
GROUP BY brand
ORDER BY users DESC
LIMIT 10;
        """
    }

    selected_sample = st.selectbox("Or select a sample query:", ["Custom"] + list(sample_queries.keys()))

    if selected_sample != "Custom":
        default_query = sample_queries[selected_sample]
    else:
        default_query = "SELECT * FROM aggregated_transaction LIMIT 10;"

    query = st.text_area("SQL Query:", value=default_query, height=200)

    if st.button("Execute Query"):
        try:
            df = execute_query(query)
            st.success(f"Query executed successfully! Returned {len(df)} rows.")
            st.dataframe(df, use_container_width=True)

            # Download option
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download as CSV",
                data=csv,
                file_name="query_results.csv",
                mime="text/csv"
            )
        except Exception as e:
            st.error(f"Error executing query: {e}")


if __name__ == "__main__":
    main()

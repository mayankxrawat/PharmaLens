"""
app.py
------
PharmaLens - Pharmaceutical Market Analytics Dashboard
Built with Streamlit, Pandas, and Plotly.

SaaS / Bold BI-inspired executive layout:
- Cool gray (#F4F5F8) canvas with crisp white (#FFFFFF) elevated cards
- Violet-indigo (#6F63F6) primary accent with semantic green/red KPI indicators
- Top floating header bar with selected period & transaction count
- Row 1: Regional Revenue chart + 2x2 KPI cards (with mini sparklines) + Styled Purple-Header Product Table
- Row 2: 3-column chart grid (Therapeutic Area Pie, Monthly Revenue Line, Monthly Regional Mix Stacked Bar)
- Row 3: Dynamic Business Insights cards + Beginner-friendly expandable guides
"""

import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# -----------------------------------------------------------------------------
# Page Configuration & SaaS BI Styling
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="PharmaLens | Pharmaceuticals Sales Performance",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded",
)

INDIGO = "#6F63F6"
CHARCOAL = "#1F2937"
SLATE = "#6B7280"
EMERALD = "#10B981"
CORAL_RED = "#EF4444"
MULTI_PALETTE = ["#7367F0", "#2196F3", "#17D4B6", "#FF6B3D", "#F59E0B"]

st.markdown(
    """
    <style>
    /* Canvas & full-width responsive container */
    .stApp {
        background-color: #F4F5F8;
        color: #1F2937;
    }
    .stMainBlockContainer,
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1.5rem;
        padding-left: 1.25rem;
        padding-right: 1.25rem;
        width: 100% !important;
        max-width: 100% !important;
        box-sizing: border-box;
    }

    /* Compact Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E5E7EB;
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 0.9rem;
        padding-left: 0.9rem;
        padding-right: 0.9rem;
    }

    /* Violet-indigo sidebar brand header */
    .sidebar-brand {
        background-color: #6F63F6;
        color: #FFFFFF;
        border-radius: 6px;
        padding: 12px 14px;
        margin-bottom: 12px;
        box-shadow: 0 1px 3px rgba(111, 99, 246, 0.25);
    }
    .sidebar-brand-title {
        font-size: 1.08rem;
        font-weight: 700;
        margin: 0;
        color: #FFFFFF;
    }
    .sidebar-brand-sub {
        font-size: 0.74rem;
        color: #E0E7FF;
        margin: 2px 0 0 0;
    }

    /* Style multiselect tags in soft violet-indigo */
    span[data-baseweb="tag"] {
        background-color: #EDE9FE !important;
        color: #4C1D95 !important;
        border: 1px solid #DDD6FE !important;
        border-radius: 4px !important;
    }
    span[data-baseweb="tag"] svg {
        fill: #4C1D95 !important;
    }

    /* Floating Dashboard Sub-Header Bar */
    .top-toolbar {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 4px;
        padding: 11px 16px;
        margin-bottom: 12px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
    }
    .toolbar-title {
        font-size: 1.08rem;
        font-weight: 700;
        color: #1F2937;
        margin: 0;
    }
    .toolbar-sub {
        font-size: 0.8rem;
        color: #6B7280;
        margin: 2px 0 0 0;
    }
    .toolbar-pill {
        background-color: #F5F3FF;
        color: #5B21B6;
        border: 1px solid #DDD6FE;
        border-radius: 4px;
        padding: 4px 10px;
        font-size: 0.78rem;
        font-weight: 600;
        white-space: nowrap;
    }

    /* White Elevated Card Wrapper */
    .bi-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 4px;
        padding: 12px 14px 8px 14px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
        margin-bottom: 12px;
    }
    .bi-card-header {
        font-size: 0.88rem;
        font-weight: 700;
        color: #1F2937;
        margin: 0 0 2px 0;
    }
    .bi-card-sub {
        font-size: 0.74rem;
        color: #6B7280;
        margin: 0 0 8px 0;
    }

    /* KPI Card with Sparkline Footer */
    .kpi-box {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 4px;
        padding: 12px 14px 0 14px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
        margin-bottom: 12px;
        overflow: hidden;
    }
    .kpi-title {
        font-size: 0.8rem;
        font-weight: 700;
        color: #1F2937;
        margin-bottom: 4px;
    }
    .kpi-hero {
        font-size: 1.32rem;
        font-weight: 700;
        color: #1F2937;
        line-height: 1.2;
        margin-bottom: 2px;
    }
    .kpi-delta-pos {
        font-size: 0.78rem;
        font-weight: 600;
        color: #10B981;
        margin-bottom: 6px;
    }
    .kpi-delta-neg {
        font-size: 0.78rem;
        font-weight: 600;
        color: #EF4444;
        margin-bottom: 6px;
    }
    .kpi-delta-neutral {
        font-size: 0.78rem;
        font-weight: 600;
        color: #6F63F6;
        margin-bottom: 6px;
    }
    .kpi-sub {
        font-size: 0.73rem;
        color: #6B7280;
        margin-bottom: 8px;
    }
    .kpi-spark {
        margin: 0 -14px;
        line-height: 0;
    }

    /* Styled Bold-BI Purple Header Table */
    .pharma-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.8rem;
    }
    .pharma-table th {
        background-color: #6F63F6;
        color: #FFFFFF;
        font-weight: 600;
        padding: 8px 10px;
        text-align: left;
        border: 1px solid #6F63F6;
    }
    .pharma-table th.num,
    .pharma-table td.num {
        text-align: right;
    }
    .pharma-table td {
        padding: 8px 10px;
        border-bottom: 1px solid #E5E7EB;
        color: #1F2937;
    }
    .pharma-table tr:hover td {
        background-color: #F9FAFB;
    }

    /* Business Insight Cards */
    .insight-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-left: 4px solid #6F63F6;
        border-radius: 4px;
        padding: 12px 14px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        margin-bottom: 10px;
        height: 100%;
    }
    .insight-tag {
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #6F63F6;
        margin-bottom: 4px;
    }
    .insight-headline {
        font-size: 0.95rem;
        font-weight: 700;
        color: #1F2937;
        margin-bottom: 5px;
    }
    .insight-text {
        font-size: 0.8rem;
        color: #4B5563;
        line-height: 1.45;
        margin: 0;
    }

    .section-label {
        font-size: 0.9rem;
        font-weight: 700;
        color: #374151;
        margin: 8px 0 8px 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Data Loading
# -----------------------------------------------------------------------------
@st.cache_data
def load_data(csv_path: str) -> pd.DataFrame:
    """Load the cleaned pharmaceutical dataset and parse dates."""
    df = pd.read_csv(csv_path)
    df["Date"] = pd.to_datetime(df["Date"])
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    return df


# -----------------------------------------------------------------------------
# Reusable UI & Chart Helpers
# -----------------------------------------------------------------------------
def render_kpi_card(
    title: str,
    value: str,
    delta_text: str,
    description: str,
    accent_color: str = EMERALD,
    delta_class: str = "kpi-delta-pos",
) -> None:
    """Render a Bold-BI-style KPI card with semantic delta and SVG area sparkline."""
    spark_svg = f"""
    <svg viewBox="0 0 220 34" preserveAspectRatio="none" style="width:100%;height:30px;display:block;">
      <defs>
        <linearGradient id="grad_{title.replace(' ', '_')}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="{accent_color}" stop-opacity="0.32"/>
          <stop offset="100%" stop-color="{accent_color}" stop-opacity="0.02"/>
        </linearGradient>
      </defs>
      <path d="M0,18 L35,10 L70,22 L105,14 L145,20 L185,8 L220,13 L220,34 L0,34 Z"
            fill="url(#grad_{title.replace(' ', '_')})"/>
      <polyline points="0,18 35,10 70,22 105,14 145,20 185,8 220,13"
                fill="none" stroke="{accent_color}" stroke-width="2"/>
    </svg>
    """
    st.markdown(
        f"""
        <div class="kpi-box">
            <div class="kpi-title">{title}</div>
            <div class="kpi-hero">{value}</div>
            <div class="{delta_class}">{delta_text}</div>
            <div class="kpi-sub">{description}</div>
            <div class="kpi-spark">{spark_svg}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_insight_card(tag: str, headline: str, explanation: str) -> None:
    """Render a structured business insight card."""
    st.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-tag">{tag}</div>
            <div class="insight-headline">{headline}</div>
            <p class="insight-text">{explanation}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly_card(fig: go.Figure, height: int = 285, show_legend: bool = False) -> go.Figure:
    """Apply clean SaaS BI styling to Plotly charts inside white cards."""
    fig.update_layout(
        height=height,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color="#374151", size=11),
        margin=dict(l=8, r=8, t=12, b=10),
        showlegend=show_legend,
        hovermode="closest",
        xaxis=dict(showgrid=False, linecolor="#E5E7EB"),
        yaxis=dict(gridcolor="#F3F4F6", zerolinecolor="#E5E7EB"),
    )
    return fig


def calculate_business_insights(df: pd.DataFrame) -> list[dict]:
    """Dynamically calculate 4 business insights from the filtered dataset."""
    total_rev = df["Revenue"].sum()

    prod_rev = df.groupby("Product_Name")["Revenue"].sum().sort_values(ascending=False)
    top_prod, top_prod_rev = prod_rev.index[0], prod_rev.iloc[0]
    top_prod_share = (top_prod_rev / total_rev * 100) if total_rev > 0 else 0

    reg_rev = df.groupby("Region")["Revenue"].sum().sort_values(ascending=False)
    top_reg, top_reg_rev = reg_rev.index[0], reg_rev.iloc[0]
    top_reg_share = (top_reg_rev / total_rev * 100) if total_rev > 0 else 0

    month_rev = df.groupby("Month")["Revenue"].sum().sort_values(ascending=False)
    peak_month, peak_month_rev = month_rev.index[0], month_rev.iloc[0]
    avg_month_rev = month_rev.mean()
    pct_above = ((peak_month_rev - avg_month_rev) / avg_month_rev * 100) if avg_month_rev > 0 else 0

    ta_rev = df.groupby("Therapeutic_Area")["Revenue"].sum().sort_values(ascending=False)
    top_ta, top_ta_rev = ta_rev.index[0], ta_rev.iloc[0]
    top_ta_share = (top_ta_rev / total_rev * 100) if total_rev > 0 else 0

    return [
        {
            "tag": "Top Product",
            "headline": f"{top_prod} — ${top_prod_rev:,.0f} ({top_prod_share:.1f}%)",
            "explanation": (
                f"{top_prod} is the leading revenue generator. Prioritizing supply continuity "
                "and commercial support for this brand protects core top-line sales."
            ),
        },
        {
            "tag": "Leading Region",
            "headline": f"{top_reg} — ${top_reg_rev:,.0f} ({top_reg_share:.1f}%)",
            "explanation": (
                f"{top_reg} delivers the highest regional revenue, showing strong market adoption "
                "while highlighting expansion potential in smaller territories."
            ),
        },
        {
            "tag": "Peak Revenue Month",
            "headline": f"{peak_month} — ${peak_month_rev:,.0f}",
            "explanation": (
                f"{peak_month} exceeded the period monthly average (${avg_month_rev:,.0f}) by "
                f"{pct_above:.1f}%, signaling strong seasonal demand or year-end stocking."
            ),
        },
        {
            "tag": "Strongest Therapeutic Area",
            "headline": f"{top_ta} — ${top_ta_rev:,.0f} ({top_ta_share:.1f}%)",
            "explanation": (
                f"{top_ta} leads all therapeutic segments in revenue, driven by higher "
                "per-unit treatment value compared to mass-market therapies."
            ),
        },
    ]


# -----------------------------------------------------------------------------
# Main Application
# -----------------------------------------------------------------------------
def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "data", "cleaned_pharma_data.csv")

    if not os.path.exists(data_path):
        st.error(
            "Cleaned dataset not found (`data/cleaned_pharma_data.csv`). "
            "Please run `generate_data.py` and `clean_data.py` first."
        )
        return

    df = load_data(data_path)

    min_date = df["Date"].min().date()
    max_date = df["Date"].max().date()
    all_products = sorted(df["Product_Name"].unique().tolist())
    all_regions = sorted(df["Region"].unique().tolist())
    all_areas = sorted(df["Therapeutic_Area"].unique().tolist())

    if "filter_date" not in st.session_state:
        st.session_state.filter_date = (min_date, max_date)
    if "filter_products" not in st.session_state:
        st.session_state.filter_products = all_products
    if "filter_regions" not in st.session_state:
        st.session_state.filter_regions = all_regions
    if "filter_areas" not in st.session_state:
        st.session_state.filter_areas = all_areas
    if "nav_section" not in st.session_state:
        st.session_state.nav_section = "All Sections"

    def reset_filters():
        st.session_state.filter_date = (min_date, max_date)
        st.session_state.filter_products = all_products
        st.session_state.filter_regions = all_regions
        st.session_state.filter_areas = all_areas
        st.session_state.nav_section = "All Sections"

    # -------------------------------------------------------------------------
    # Compact Sidebar
    # -------------------------------------------------------------------------
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <div class="sidebar-brand-title">💊 PharmaLens</div>
                <p class="sidebar-brand-sub">Pharmaceutical Analytics</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        nav_section = st.radio(
            "Navigation",
            options=[
                "All Sections",
                "Sales Performance",
                "Product Analysis",
                "Regional Performance",
                "Business Insights",
            ],
            key="nav_section",
        )

        st.markdown("---")
        st.markdown("**Dashboard Parameters**")

        date_range = st.date_input(
            "Date Range",
            min_value=min_date,
            max_value=max_date,
            key="filter_date",
        )
        selected_products = st.multiselect("Product", options=all_products, key="filter_products")
        selected_regions = st.multiselect("Region", options=all_regions, key="filter_regions")
        selected_areas = st.multiselect("Therapeutic Area", options=all_areas, key="filter_areas")

        st.button("Reset Filters", on_click=reset_filters, width="stretch")

    # Apply filters safely
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_dt, end_dt = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    else:
        start_dt, end_dt = pd.to_datetime(min_date), pd.to_datetime(max_date)

    filtered_df = df[
        (df["Date"] >= start_dt)
        & (df["Date"] <= end_dt)
        & (df["Product_Name"].isin(selected_products))
        & (df["Region"].isin(selected_regions))
        & (df["Therapeutic_Area"].isin(selected_areas))
    ].copy()

    # -------------------------------------------------------------------------
    # Floating Top Sub-Header Toolbar
    # -------------------------------------------------------------------------
    date_label = f"{start_dt.strftime('%b %d, %Y')} – {end_dt.strftime('%b %d, %Y')}"
    st.markdown(
        f"""
        <div class="top-toolbar">
            <div>
                <div class="toolbar-title">Pharmaceutical Market Overview ⓘ</div>
                <p class="toolbar-sub">Sales performance, product trends and regional insights.</p>
            </div>
            <div class="toolbar-pill">{date_label} &nbsp;|&nbsp; {len(filtered_df):,} Transactions</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered_df.empty:
        st.warning(
            "No records match your current filter selection. "
            "Adjust your filters or click **Reset Filters** in the sidebar."
        )
        return

    # Precompute summaries
    total_revenue = filtered_df["Revenue"].sum()
    total_units = int(filtered_df["Units_Sold"].sum())
    avg_units = filtered_df["Units_Sold"].mean()

    prod_df = (
        filtered_df.groupby(["Product_Name", "Therapeutic_Area"], as_index=False)
        .agg(Total_Units=("Units_Sold", "sum"), Total_Revenue=("Revenue", "sum"))
        .sort_values("Total_Revenue", ascending=False)
    )
    best_prod = prod_df.iloc[0]
    best_prod_share = (best_prod["Total_Revenue"] / total_revenue * 100) if total_revenue > 0 else 0

    reg_df = (
        filtered_df.groupby("Region", as_index=False)
        .agg(Total_Units=("Units_Sold", "sum"), Total_Revenue=("Revenue", "sum"))
        .sort_values("Total_Revenue", ascending=False)
    )
    best_reg = reg_df.iloc[0]
    best_reg_share = (best_reg["Total_Revenue"] / total_revenue * 100) if total_revenue > 0 else 0

    monthly_df = (
        filtered_df.groupby("Month", as_index=False)
        .agg(Monthly_Revenue=("Revenue", "sum"), Monthly_Units=("Units_Sold", "sum"))
        .sort_values("Month")
    )
    mom_pct = 0.0
    if len(monthly_df) >= 2 and monthly_df["Monthly_Revenue"].iloc[-2] > 0:
        mom_pct = (
            (monthly_df["Monthly_Revenue"].iloc[-1] - monthly_df["Monthly_Revenue"].iloc[-2])
            / monthly_df["Monthly_Revenue"].iloc[-2]
            * 100
        )
    mom_arrow = "▲" if mom_pct >= 0 else "▼"
    mom_class = "kpi-delta-pos" if mom_pct >= 0 else "kpi-delta-neg"
    mom_color = EMERALD if mom_pct >= 0 else CORAL_RED

    # -------------------------------------------------------------------------
    # ROW 1: Regional Bar Card + 2x2 KPI Cards + Purple-Header Product Table
    # -------------------------------------------------------------------------
    if nav_section in ("All Sections", "Regional Performance", "Product Analysis"):
        r1_col1, r1_col2, r1_col3 = st.columns([1.05, 1.15, 1.25])

        with r1_col1:
            st.markdown(
                """
                <div class="bi-card">
                    <div class="bi-card-header">Sales by Region ⓘ</div>
                    <p class="bi-card-sub">Regional revenue comparison (USD)</p>
                """,
                unsafe_allow_html=True,
            )
            fig_reg_bar = px.bar(
                reg_df.sort_values("Total_Revenue", ascending=True),
                x="Total_Revenue",
                y="Region",
                orientation="h",
                color="Total_Revenue",
                color_continuous_scale=["#DDD6FE", "#8B5CF6", "#6F63F6"],
                custom_data=["Total_Units"],
            )
            fig_reg_bar.update_traces(
                hovertemplate="<b>%{y}</b><br>Revenue: $%{x:,.2f}<br>Units: %{customdata[0]:,}<extra></extra>"
            )
            fig_reg_bar.update_xaxes(tickprefix="$", tickformat=",.0s", title="")
            fig_reg_bar.update_yaxes(title="")
            fig_reg_bar.update_coloraxes(showscale=False)
            style_plotly_card(fig_reg_bar, height=270)
            st.plotly_chart(fig_reg_bar, width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

        with r1_col2:
            k_top1, k_top2 = st.columns(2)
            with k_top1:
                render_kpi_card(
                    "Total Revenue",
                    f"${total_revenue / 1e6:,.2f}M" if total_revenue >= 1e6 else f"${total_revenue:,.0f}",
                    f"{mom_arrow} {mom_pct:+.1f}% latest MoM",
                    f"{len(filtered_df):,} transactions",
                    accent_color=mom_color,
                    delta_class=mom_class,
                )
            with k_top2:
                render_kpi_card(
                    "Total Units Sold",
                    f"{total_units:,}",
                    f"▲ {avg_units:,.1f} avg/txn",
                    "Validated unit volume",
                    accent_color=INDIGO,
                    delta_class="kpi-delta-neutral",
                )

            k_bot1, k_bot2 = st.columns(2)
            with k_bot1:
                render_kpi_card(
                    "Best Product",
                    best_prod["Product_Name"],
                    f"▲ {best_prod_share:.1f}% share",
                    f"${best_prod['Total_Revenue']:,.0f} revenue",
                    accent_color=EMERALD,
                    delta_class="kpi-delta-pos",
                )
            with k_bot2:
                render_kpi_card(
                    "Leading Region",
                    best_reg["Region"],
                    f"▲ {best_reg_share:.1f}% share",
                    f"${best_reg['Total_Revenue']:,.0f} revenue",
                    accent_color="#2196F3",
                    delta_class="kpi-delta-neutral",
                )

        with r1_col3:
            rows_html = ""
            for _, row in prod_df.iterrows():
                rev_k = f"${row['Total_Revenue'] / 1000:,.0f}K"
                rows_html += (
                    f"<tr>"
                    f"<td><b>{row['Product_Name']}</b></td>"
                    f"<td>{row['Therapeutic_Area']}</td>"
                    f"<td class='num'>{int(row['Total_Units']):,}</td>"
                    f"<td class='num'><b>{rev_k}</b></td>"
                    f"</tr>"
                )
            st.markdown(
                f"""
                <div class="bi-card" style="min-height: 332px;">
                    <div class="bi-card-header">Product Performance ⓘ</div>
                    <p class="bi-card-sub">Selected Period</p>
                    <table class="pharma-table">
                        <thead>
                            <tr>
                                <th>Product</th>
                                <th>Area</th>
                                <th class="num">Units</th>
                                <th class="num">Revenue</th>
                            </tr>
                        </thead>
                        <tbody>
                            {rows_html}
                        </tbody>
                    </table>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # -------------------------------------------------------------------------
    # ROW 2: 3-Column Chart Grid (Therapeutic Pie, Monthly Trend, Regional Mix)
    # -------------------------------------------------------------------------
    if nav_section in ("All Sections", "Sales Performance", "Product Analysis", "Regional Performance"):
        r2_col1, r2_col2, r2_col3 = st.columns(3)

        with r2_col1:
            st.markdown(
                """
                <div class="bi-card">
                    <div class="bi-card-header">Sales by Therapeutic Area ⓘ</div>
                    <p class="bi-card-sub">Revenue share across categories</p>
                """,
                unsafe_allow_html=True,
            )
            ta_df = (
                filtered_df.groupby("Therapeutic_Area", as_index=False)["Revenue"]
                .sum()
                .sort_values("Revenue", ascending=False)
            )
            fig_ta = px.pie(
                ta_df,
                names="Therapeutic_Area",
                values="Revenue",
                hole=0.42,
                color_discrete_sequence=MULTI_PALETTE,
            )
            fig_ta.update_traces(
                textposition="inside",
                textinfo="percent",
                marker=dict(line=dict(color="#FFFFFF", width=2)),
                hovertemplate="<b>%{label}</b><br>Revenue: $%{value:,.2f}<br>Share: %{percent}<extra></extra>",
            )
            style_plotly_card(fig_ta, height=275, show_legend=True)
            fig_ta.update_layout(
                legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5, font=dict(size=10))
            )
            st.plotly_chart(fig_ta, width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

        with r2_col2:
            st.markdown(
                """
                <div class="bi-card">
                    <div class="bi-card-header">Monthly Revenue & Units Trend ⓘ</div>
                    <p class="bi-card-sub">Month-by-month sales trajectory</p>
                """,
                unsafe_allow_html=True,
            )
            fig_trend = go.Figure()
            fig_trend.add_trace(
                go.Bar(
                    x=monthly_df["Month"],
                    y=monthly_df["Monthly_Units"],
                    name="Units Sold",
                    marker_color="#C7D2FE",
                    yaxis="y2",
                    hovertemplate="<b>%{x}</b><br>Units: %{y:,}<extra></extra>",
                )
            )
            fig_trend.add_trace(
                go.Scatter(
                    x=monthly_df["Month"],
                    y=monthly_df["Monthly_Revenue"],
                    name="Revenue ($)",
                    mode="lines+markers",
                    line=dict(color=INDIGO, width=2.5),
                    marker=dict(size=6, color="#2196F3"),
                    hovertemplate="<b>%{x}</b><br>Revenue: $%{y:,.2f}<extra></extra>",
                )
            )
            style_plotly_card(fig_trend, height=275, show_legend=True)
            fig_trend.update_layout(
                yaxis=dict(tickprefix="$", tickformat=",.0s", gridcolor="#F3F4F6", title=""),
                yaxis2=dict(overlaying="y", side="right", showgrid=False, showticklabels=False),
                xaxis=dict(tickangle=-35, title=""),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, font=dict(size=10)),
            )
            st.plotly_chart(fig_trend, width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

        with r2_col3:
            st.markdown(
                """
                <div class="bi-card">
                    <div class="bi-card-header">Regional Sales Contribution ⓘ</div>
                    <p class="bi-card-sub">Monthly revenue mix by region (%)</p>
                """,
                unsafe_allow_html=True,
            )
            reg_month_df = (
                filtered_df.groupby(["Month", "Region"], as_index=False)["Revenue"].sum()
            )
            month_totals = reg_month_df.groupby("Month")["Revenue"].transform("sum")
            reg_month_df["Share_Pct"] = (reg_month_df["Revenue"] / month_totals * 100).round(1)

            fig_stack = px.bar(
                reg_month_df,
                x="Month",
                y="Share_Pct",
                color="Region",
                color_discrete_sequence=MULTI_PALETTE,
                custom_data=["Revenue"],
            )
            fig_stack.update_traces(
                hovertemplate="<b>%{x}</b><br>Region Share: %{y:.1f}%<br>Revenue: $%{customdata[0]:,.2f}<extra></extra>"
            )
            style_plotly_card(fig_stack, height=275, show_legend=True)
            fig_stack.update_layout(
                barmode="stack",
                yaxis=dict(ticksuffix="%", range=[0, 100], title=""),
                xaxis=dict(tickangle=-35, title=""),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, font=dict(size=10)),
            )
            st.plotly_chart(fig_stack, width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # ROW 3: Business Insights
    # -------------------------------------------------------------------------
    if nav_section in ("All Sections", "Business Insights"):
        st.markdown('<div class="section-label">Business Insights</div>', unsafe_allow_html=True)
        insights = calculate_business_insights(filtered_df)
        in_cols = st.columns(4)
        for idx, item in enumerate(insights):
            with in_cols[idx]:
                render_insight_card(item["tag"], item["headline"], item["explanation"])

    # -------------------------------------------------------------------------
    # Beginner-Friendly Explanations
    # -------------------------------------------------------------------------
    exp_col1, exp_col2 = st.columns(2)
    with exp_col1:
        with st.expander("How to Read This Dashboard"):
            st.markdown(
                """
                1. **Start with the KPI Cards:** Review *Total Revenue*, *Total Units Sold*, *Best Product*, and *Leading Region* for a quick health check.
                2. **Use Sidebar Parameters:** Filter by *Date Range*, *Product*, *Region*, or *Therapeutic Area*—every chart, table, and insight updates immediately. Click **Reset Filters** to return to all data.
                3. **Compare Regions & Products:** Use *Sales by Region* and the *Product Performance* table to see which brands and territories drive the most value.
                4. **Track Trends & Mix:** Use *Monthly Revenue & Units Trend* to spot seasonal peaks and *Regional Sales Contribution* to see if territory shares shift over time.
                """
            )

    with exp_col2:
        with st.expander("Understanding This Dashboard"):
            st.markdown(
                """
                - **What is revenue?** Total sales value (`Units Sold × Unit Price`).
                - **What are units sold?** Total physical product units sold across transactions.
                - **What is a KPI?** A *Key Performance Indicator*—a headline metric used to evaluate performance at a glance.
                - **What is therapeutic area?** The medical specialty a drug treats (*Oncology*, *Immunology*, *Cardiology*, *Diabetes*, *Respiratory*).
                - **What is regional performance?** How sales compare across *North America*, *Europe*, *Asia-Pacific*, and *Latin America*.
                - **What does a revenue trend show?** Month-by-month sales movement, highlighting growth, dips, and seasonality.
                - **How should an analyst interpret these charts?** Separate **volume** (units) from **value** (revenue), check for geographic or product concentration risk, and investigate sudden monthly spikes.
                """
            )

    st.caption("PharmaLens Portfolio Project | 100% synthetic pharmaceutical sales data (no real patient or commercial data).")


if __name__ == "__main__":
    main()

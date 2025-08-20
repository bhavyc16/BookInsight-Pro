# app.py - BookInsight Pro: Clean Analytics Dashboard

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# Page Configuration 
st.set_page_config(
    page_title="BookInsight Pro",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

#Styling 
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    .main > div {
        padding: 1rem 2rem;
        font-family: 'Inter', sans-serif;
    }
    
    /* Header */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2.5rem 2rem;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
    }
    
    .main-header h1 {
        margin: 0;
        font-size: 3rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    
    .main-header p {
        margin: 1rem 0 0 0;
        font-size: 1.2rem;
        opacity: 0.95;
        font-weight: 400;
    }
    
    /* Section Headers */
    .section-title {
        color: #1e293b;
        font-size: 1.75rem;
        font-weight: 600;
        margin: 2.5rem 0 1.5rem 0;
        padding-bottom: 0.75rem;
        border-bottom: 3px solid #e2e8f0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* Cards */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        border: 1px solid #f1f5f9;
        text-align: center;
        height: 120px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    
    .chart-container {
        background: white;
        padding: 2rem;
        border-radius: 16px;
        box-shadow: 0 6px 20px rgba(0,0,0,0.08);
        margin: 1.5rem 0;
        border: 1px solid #f1f5f9;
    }
    
    .info-card {
        background: #f8fafc;
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #3b82f6;
        margin: 1rem 0;
    }
    
    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
        background: #f1f5f9;
        border-radius: 12px;
        padding: 6px;
        margin-bottom: 2rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px;
        color: #64748b;
        font-weight: 500;
        padding: 1rem 2rem;
        font-size: 0.95rem;
        transition: all 0.2s;
    }
    
    .stTabs [aria-selected="true"] {
        background: white;
        color: #1e293b;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        font-weight: 600;
    }
    
    /* Sidebar */
    .css-1d391kg {
        background-color: #f8fafc;
    }
    
    /* Metrics */
    [data-testid="metric-container"] {
        background: white;
        border: 1px solid #e2e8f0;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    
    /* DataFrames */
    .stDataFrame {
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* Remove default padding */
    .element-container {
        margin-bottom: 1rem;
    }
    
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Responsive */
    @media (max-width: 768px) {
        .main-header h1 {
            font-size: 2rem;
        }
        .section-title {
            font-size: 1.5rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# Helper Functions
@st.cache_data
def load_data(uploaded_file=None):
    """Load data from file"""
    try:
        if uploaded_file is not None:
            df = pd.read_csv(uploaded_file)
        else:
            # Try cleaned file first, then original
            try:
                df = pd.read_csv("books_cleaned.csv")
            except FileNotFoundError:
                try:
                    df = pd.read_csv("books.csv")
                except FileNotFoundError:
                    return None
        return df
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None

def safe_divide(numerator, denominator):
    """Safe division that handles zero denominators"""
    if denominator == 0:
        return 0
    return numerator / denominator

def format_number(num):
    """Format numbers for display"""
    if pd.isna(num) or num is None:
        return "N/A"
    
    try:
        num = float(num)
        if num >= 1_000_000:
            return f"{num/1_000_000:.1f}M"
        elif num >= 1_000:
            return f"{num/1_000:.1f}K"
        else:
            return f"{num:,.0f}"
    except (ValueError, TypeError):
        return "N/A"

def safe_metric_calc(data, column, operation='mean'):
    """Safely calculate metrics"""
    try:
        if column not in data.columns:
            return 0
        
        series = pd.to_numeric(data[column], errors='coerce')
        
        if operation == 'mean':
            return series.mean() if not series.isna().all() else 0
        elif operation == 'sum':
            return series.sum() if not series.isna().all() else 0
        elif operation == 'count':
            return series.count()
        else:
            return 0
    except Exception:
        return 0

#  Header 
st.markdown("""
<div class="main-header">
    <h1>📚 BookInsight Pro</h1>
    <p>Professional Book Analytics & Data Intelligence Platform</p>
</div>
""", unsafe_allow_html=True)

#  Load Data 
with st.sidebar:
    st.markdown("### 📂 Data Source")
    uploaded_file = st.file_uploader("Upload Books Dataset", type=['csv'])
    
    if st.button("🧹 Need to clean your data?"):
        st.info("Run the data_cleaner.py script first to clean your raw dataset!")

# Load data
df = load_data(uploaded_file)

if df is None:
    st.error("📁 No dataset found. Please upload a CSV file or ensure books.csv/books_cleaned.csv exists in your directory.")
    st.info("💡 **Quick Start:** Run `python data_cleaner.py` to clean your raw books.csv file first!")
    st.stop()

# Data Validation
# Ensure required columns exist
required_columns = ['title']
missing_columns = [col for col in required_columns if col not in df.columns]

if missing_columns:
    st.error(f"Missing required columns: {missing_columns}")
    st.stop()

# Standardize column names
df.columns = df.columns.str.lower().str.strip()

# Sidebar Filters
with st.sidebar:
    st.markdown("### 🎯 Filters")
    
    # Year filter
    if 'publication_year' in df.columns:
        year_data = pd.to_numeric(df['publication_year'], errors='coerce').dropna()
        if len(year_data) > 0:
            min_year, max_year = int(year_data.min()), int(year_data.max())
            year_range = st.slider(
                "Publication Years", 
                min_year, max_year, 
                (max(min_year, max_year-20), max_year),
                help="Filter books by publication year"
            )
        else:
            year_range = (2000, 2024)
    else:
        year_range = (2000, 2024)
    
    # Rating filter
    if 'average_rating' in df.columns:
        rating_data = pd.to_numeric(df['average_rating'], errors='coerce').dropna()
        if len(rating_data) > 0:
            rating_range = st.slider(
                "Rating Range", 
                0.0, 5.0, (3.0, 5.0), 0.1,
                help="Filter books by average rating"
            )
        else:
            rating_range = (3.0, 5.0)
    else:
        rating_range = (3.0, 5.0)

# Apply filters 
filtered_df = df.copy()

if 'publication_year' in df.columns:
    year_col = pd.to_numeric(filtered_df['publication_year'], errors='coerce')
    year_mask = (year_col >= year_range[0]) & (year_col <= year_range[1]) & year_col.notna()
    filtered_df = filtered_df[year_mask]

if 'average_rating' in df.columns:
    rating_col = pd.to_numeric(filtered_df['average_rating'], errors='coerce')
    rating_mask = (rating_col >= rating_range[0]) & (rating_col <= rating_range[1]) & rating_col.notna()
    filtered_df = filtered_df[rating_mask]

# Show filter results
with st.sidebar:
    st.markdown("### 📊 Filter Results")
    st.info(f"**{len(filtered_df):,}** books selected\n\nfrom **{len(df):,}** total books")

# Main Dashboard 
st.markdown('<div class="section-title">📊 Executive Dashboard</div>', unsafe_allow_html=True)

# Key Metrics Row
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    total_books = len(filtered_df)
    st.metric("📚 Total Books", format_number(total_books))

with col2:
    avg_rating = safe_metric_calc(filtered_df, 'average_rating', 'mean')
    st.metric("⭐ Avg Rating", f"{avg_rating:.2f}")

with col3:
    total_reviews = safe_metric_calc(filtered_df, 'ratings_count', 'sum')
    st.metric("👥 Total Reviews", format_number(total_reviews))

with col4:
    unique_publishers = filtered_df['publisher'].nunique() if 'publisher' in filtered_df.columns else 0
    st.metric("🏢 Publishers", format_number(unique_publishers))

with col5:
    avg_pages = safe_metric_calc(filtered_df, 'num_pages', 'mean')
    st.metric("📄 Avg Pages", f"{avg_pages:.0f}")

# Analytics Tabs
tab1, tab2, tab3 = st.tabs(["📈 Overview Analytics", "🏆 Performance Analysis", "📋 Data Insights"])

with tab1:
    st.markdown("### 📊 Rating Distribution Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if 'average_rating' in filtered_df.columns:
            rating_data = pd.to_numeric(filtered_df['average_rating'], errors='coerce').dropna()
            if len(rating_data) > 0:
                fig1 = px.histogram(
                    x=rating_data,
                    nbins=25,
                    title="Distribution of Book Ratings",
                    labels={'x': 'Average Rating', 'y': 'Number of Books'},
                    color_discrete_sequence=['#3b82f6']
                )
                fig1.update_layout(
                    showlegend=False,
                    height=400,
                    template="plotly_white"
                )
                st.plotly_chart(fig1, use_container_width=True)
            else:
                st.info("No rating data available")
    
    with col2:
        if 'rating_category' in filtered_df.columns:
            category_counts = filtered_df['rating_category'].value_counts()
            if not category_counts.empty:
                fig2 = px.pie(
                    values=category_counts.values,
                    names=category_counts.index,
                    title="Books by Rating Category",
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                fig2.update_layout(height=400)
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("No rating categories available")
    
    # Publication Timeline
    st.markdown("### 📅 Publication Trends")
    if 'publication_year' in filtered_df.columns:
        year_data = pd.to_numeric(filtered_df['publication_year'], errors='coerce')
        year_counts = year_data.value_counts().sort_index()
        
        if len(year_counts) > 0:
            fig3 = px.line(
                x=year_counts.index,
                y=year_counts.values,
                title="Books Published by Year",
                labels={'x': 'Year', 'y': 'Books Published'},
                markers=True
            )
            fig3.update_layout(
                height=400,
                template="plotly_white"
            )
            fig3.update_traces(line_color='#06b6d4', marker_color='#06b6d4')
            st.plotly_chart(fig3, use_container_width=True)
    
    # Publisher Analysis
    st.markdown("### 🏢 Publisher Performance")
    col1, col2 = st.columns(2)
    
    with col1:
        if 'publisher' in filtered_df.columns:
            pub_counts = filtered_df['publisher'].value_counts().head(10)
            if not pub_counts.empty:
                fig4 = px.bar(
                    x=pub_counts.values,
                    y=pub_counts.index,
                    orientation='h',
                    title="Top 10 Publishers by Volume",
                    labels={'x': 'Number of Books', 'y': 'Publisher'}
                )
                fig4.update_layout(height=400, template="plotly_white")
                fig4.update_traces(marker_color='#10b981')
                st.plotly_chart(fig4, use_container_width=True)
    
    with col2:
        if all(col in filtered_df.columns for col in ['publisher', 'average_rating']):
            pub_ratings = filtered_df.groupby('publisher')['average_rating'].agg(
                lambda x: pd.to_numeric(x, errors='coerce').mean()
            ).sort_values(ascending=False).head(10)
            
            if not pub_ratings.empty and not pub_ratings.isna().all():
                fig5 = px.bar(
                    x=pub_ratings.values,
                    y=pub_ratings.index,
                    orientation='h',
                    title="Top Publishers by Average Rating",
                    labels={'x': 'Average Rating', 'y': 'Publisher'}
                )
                fig5.update_layout(height=400, template="plotly_white")
                fig5.update_traces(marker_color='#f59e0b')
                st.plotly_chart(fig5, use_container_width=True)

with tab2:
    st.markdown("### 🎯 Performance Matrix")
    
    # Scatter plot analysis
    if all(col in filtered_df.columns for col in ['average_rating', 'ratings_count']):
        rating_data = pd.to_numeric(filtered_df['average_rating'], errors='coerce')
        review_data = pd.to_numeric(filtered_df['ratings_count'], errors='coerce')
        
        # Create a clean dataframe for plotting
        plot_df = pd.DataFrame({
            'average_rating': rating_data,
            'ratings_count': review_data,
            'title': filtered_df['title'] if 'title' in filtered_df.columns else 'Unknown'
        }).dropna()
        
        if len(plot_df) > 0:
            # Sample for performance if dataset is large
            if len(plot_df) > 1000:
                plot_df = plot_df.sample(1000)
            
            fig6 = px.scatter(
                plot_df,
                x='average_rating',
                y='ratings_count',
                title='Rating vs Popularity Analysis',
                labels={'average_rating': 'Average Rating', 'ratings_count': 'Number of Reviews'},
                hover_data=['title']
            )
            fig6.update_layout(
                height=500,
                template="plotly_white"
            )
            fig6.update_traces(marker_color='#8b5cf6', marker_size=6)
            st.plotly_chart(fig6, use_container_width=True)
    
    # Book Length Analysis
    st.markdown("### 📖 Length Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        if 'num_pages' in filtered_df.columns:
            page_data = pd.to_numeric(filtered_df['num_pages'], errors='coerce').dropna()
            if len(page_data) > 0:
                fig7 = px.histogram(
                    x=page_data,
                    nbins=30,
                    title="Book Length Distribution",
                    labels={'x': 'Number of Pages', 'y': 'Number of Books'}
                )
                fig7.update_layout(height=400, template="plotly_white")
                fig7.update_traces(marker_color='#ec4899')
                st.plotly_chart(fig7, use_container_width=True)
    
    with col2:
        if 'book_length' in filtered_df.columns:
            length_counts = filtered_df['book_length'].value_counts()
            if not length_counts.empty:
                fig8 = px.bar(
                    x=length_counts.index,
                    y=length_counts.values,
                    title="Books by Length Category",
                    labels={'x': 'Length Category', 'y': 'Number of Books'}
                )
                fig8.update_layout(height=400, template="plotly_white")
                fig8.update_traces(marker_color='#06b6d4')
                st.plotly_chart(fig8, use_container_width=True)

with tab3:
    st.markdown("### 📊 Dataset Summary")
    
    # Data quality metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### 📈 Data Quality")
        total_cells = len(filtered_df) * len(filtered_df.columns)
        missing_cells = int(filtered_df.isnull().sum().sum())  # Convert to int
        quality_score = (1 - missing_cells / total_cells) * 100 if total_cells > 0 else 0
        
        st.metric("Data Completeness", f"{quality_score:.1f}%")
        st.metric("Missing Values", format_number(missing_cells))
        st.metric("Complete Records", format_number(len(filtered_df) - filtered_df.isnull().any(axis=1).sum()))
    
    with col2:
        st.markdown("#### 📚 Content Stats")
        if 'title' in filtered_df.columns:
            unique_titles = filtered_df['title'].nunique()
            st.metric("Unique Titles", format_number(unique_titles))
        
        if 'authors' in filtered_df.columns:
            unique_authors = filtered_df['authors'].nunique()
            st.metric("Unique Authors", format_number(unique_authors))
        
        if 'publisher' in filtered_df.columns:
            unique_publishers = filtered_df['publisher'].nunique()
            st.metric("Publishers", format_number(unique_publishers))
    
    with col3:
        st.markdown("#### ⭐ Rating Stats")
        if 'average_rating' in filtered_df.columns:
            rating_data = pd.to_numeric(filtered_df['average_rating'], errors='coerce').dropna()
            if len(rating_data) > 0:
                st.metric("Highest Rating", f"{rating_data.max():.2f}")
                st.metric("Lowest Rating", f"{rating_data.min():.2f}")
                st.metric("Rating Std Dev", f"{rating_data.std():.2f}")
    
    # Top performing books
    st.markdown("### 🏆 Top Performing Books")
    if all(col in filtered_df.columns for col in ['title', 'authors', 'average_rating']):
        #top books dataframe
        display_cols = ['title', 'authors', 'average_rating']
        if 'ratings_count' in filtered_df.columns:
            display_cols.append('ratings_count')
        if 'publisher' in filtered_df.columns:
            display_cols.append('publisher')
        
        top_books = filtered_df[display_cols].copy()
        
        # Clean the data
        for col in ['average_rating', 'ratings_count']:
            if col in top_books.columns:
                top_books[col] = pd.to_numeric(top_books[col], errors='coerce')
        
        # Remove rows with missing critical data
        top_books = top_books.dropna(subset=['title', 'average_rating'])
        
        if len(top_books) > 0:
            top_books = top_books.nlargest(10, 'average_rating')
            
            # Round numeric columns
            numeric_cols = top_books.select_dtypes(include=[np.number]).columns
            top_books[numeric_cols] = top_books[numeric_cols].round(2)
            
            st.dataframe(
                top_books,
                hide_index=True,
                use_container_width=True,
                height=350
            )
        else:
            st.info("No complete book records available for display")
    
    # Statistical summary
    st.markdown("### 📊 Statistical Summary")
    numeric_columns = filtered_df.select_dtypes(include=[np.number]).columns
    
    if len(numeric_columns) > 0:
        summary_stats = filtered_df[numeric_columns].describe().round(2)
        st.dataframe(summary_stats, use_container_width=True)
    else:
        st.info("No numeric columns available for statistical summary")

#  Footer 
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #64748b; padding: 2rem;'>"
    "<strong>📚 BookInsight Pro</strong> • Professional Book Analytics Platform<br>"
    "</div>", 
    unsafe_allow_html=True
)

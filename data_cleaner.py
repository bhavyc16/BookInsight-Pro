# data_cleaner.py - Standalone Data Cleaning Script

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

def clean_books_data(input_file="books.csv", output_file="books_cleaned.csv"):
    
    
    print("🚀 Starting data cleaning process...")
    
    try:
        # Load raw data
        print("📖 Loading raw data...")
        df = pd.read_csv(input_file, on_bad_lines='skip')
        print(f"✅ Loaded {len(df):,} records with {len(df.columns)} columns")
        
        # Track cleaning steps
        cleaning_steps = []
        original_count = len(df)
        
        # 1. Clean column names
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
        cleaning_steps.append("✅ Standardized column names")
        
        # 2. Handle numeric columns
        numeric_cols = ['average_rating', 'ratings_count', 'num_pages', 'text_reviews_count']
        for col in numeric_cols:
            if col in df.columns:
                original_nulls = df[col].isnull().sum()
                df[col] = pd.to_numeric(df[col], errors='coerce')
                new_nulls = df[col].isnull().sum() - original_nulls
                if new_nulls > 0:
                    cleaning_steps.append(f"⚠️ {col}: Fixed {new_nulls} invalid values")
                else:
                    cleaning_steps.append(f"✅ {col}: All values valid")
        
        # 3. Clean dates
        if 'publication_date' in df.columns:
            df['publication_date'] = pd.to_datetime(df['publication_date'], errors='coerce')
            df['publication_year'] = df['publication_date'].dt.year
            cleaning_steps.append("✅ Processed publication dates")
        
        # 4. Remove duplicates
        df = df.drop_duplicates()
        duplicates_removed = original_count - len(df)
        if duplicates_removed > 0:
            cleaning_steps.append(f"🔄 Removed {duplicates_removed} duplicate records")
        
        # 5. Create business categories
        if 'average_rating' in df.columns:
            df['rating_category'] = pd.cut(
                df['average_rating'], 
                bins=[0, 2.5, 3.5, 4.0, 4.5, 5.0],
                labels=['Poor', 'Fair', 'Good', 'Great', 'Excellent'],
                include_lowest=True
            )
            cleaning_steps.append("✅ Created rating categories")
        
        if 'num_pages' in df.columns:
            df['book_length'] = pd.cut(
                df['num_pages'],
                bins=[0, 200, 350, 500, float('inf')],
                labels=['Short', 'Medium', 'Long', 'Epic'],
                include_lowest=True
            )
            cleaning_steps.append("✅ Created book length categories")
        
        if 'ratings_count' in df.columns:
            # Use qcut with duplicates='drop' to handle identical values
            try:
                df['popularity_tier'] = pd.qcut(
                    df['ratings_count'].fillna(0), 
                    q=4, 
                    labels=['Low', 'Medium', 'High', 'Viral'],
                    duplicates='drop'
                )
                cleaning_steps.append("✅ Created popularity tiers")
            except ValueError:
                # If qcut fails, use regular cut
                df['popularity_tier'] = pd.cut(
                    df['ratings_count'].fillna(0),
                    bins=4,
                    labels=['Low', 'Medium', 'High', 'Viral'],
                    include_lowest=True
                )
                cleaning_steps.append("✅ Created popularity tiers (using cut)")
        
        # 6. Clean text fields
        text_cols = ['title', 'authors', 'publisher']
        for col in text_cols:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()
                df[col] = df[col].replace(['nan', 'NaN', '', 'None'], pd.NA)
                cleaning_steps.append(f"✅ Cleaned {col} text field")
        
        # 7. Handle extreme outliers 
        if 'ratings_count' in df.columns:
            q99 = df['ratings_count'].quantile(0.99)
            extreme_threshold = q99 * 10  
            outliers = (df['ratings_count'] > extreme_threshold).sum()
            if outliers > 0:
                df = df[df['ratings_count'] <= extreme_threshold]
                cleaning_steps.append(f"📊 Removed {outliers} extreme outliers")
        
        # 8. Add data quality flags
        df['has_complete_info'] = (
            df[['title', 'authors', 'average_rating']].notna().all(axis=1)
        )
        cleaning_steps.append("✅ Added data quality flags")
        
        # Save cleaned data
        df.to_csv(output_file, index=False)
        print(f"💾 Saved cleaned data to {output_file}")
        
        # Print summary
        print("\n📊 CLEANING SUMMARY:")
        print(f"Original records: {original_count:,}")
        print(f"Final records: {len(df):,}")
        print(f"Columns: {len(df.columns)}")
        print(f"Missing values: {df.isnull().sum().sum():,}")
        print(f"Data quality score: {((1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100):.1f}%")
        
        print("\n🔧 STEPS PERFORMED:")
        for step in cleaning_steps:
            print(step)
        
        print(f"\n✅ Data cleaning completed successfully!")
        return df
        
    except Exception as e:
        print(f"❌ Error during cleaning: {str(e)}")
        return None

if __name__ == "__main__":
    # Run the cleaning process
    cleaned_df = clean_books_data()
    
    if cleaned_df is not None:
        print(f"\n🎉 Success! Your cleaned dataset is ready.")
        print("📂 File saved as: books_cleaned.csv")
        print("\n📋 Next steps:")
        print("1. Run: streamlit run app.py")
        print("2. Or upload the cleaned CSV in the web interface")
    else:
        print("❌ Cleaning failed. Please check your input file.")

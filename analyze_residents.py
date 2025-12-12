#!/usr/bin/env python3
"""
Analyze resident data to get counts per year.
"""

import pandas as pd
import sys

def analyze_residents(residents_file='residents.csv'):
    """
    Analyze resident data and print summary.
    
    Args:
        residents_file (str): Path to residents CSV
    """
    try:
        df = pd.read_csv(residents_file)
        print(f"Total residents scraped: {len(df)}")
        
        # Count by program
        program_counts = df.groupby('program_name').size().sort_values(ascending=False)
        print("\nResidents per program:")
        print(program_counts.head(10))
        
        # Count by year
        year_counts = df.groupby('year').size().sort_values(ascending=False)
        print("\nResidents per year:")
        print(year_counts)
        
        # Count by program and year
        program_year_counts = df.groupby(['program_name', 'year']).size().reset_index(name='count')
        print("\nSample resident counts by program and year:")
        print(program_year_counts.head(20))
        
        # Save detailed counts
        program_year_counts.to_csv('resident_counts_detailed.csv', index=False)
        print("\nDetailed counts saved to resident_counts_detailed.csv")
        
    except FileNotFoundError:
        print(f"File {residents_file} not found. Run the scraper first.")
        sys.exit(1)
    except Exception as e:
        print(f"Error analyzing data: {e}")
        sys.exit(1)

if __name__ == "__main__":
    analyze_residents()
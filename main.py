from data_sources import bank_liga_mapper, miles_and_more_mapper

def main():
    # Example usage of the bank_liga_mapper
    sample_csv_path = r"C:\dev\Flowfolio\data\raw\miles_and_more\2025-11-03_Umsatzliste_Miles_&_More_Gold_Credit_Card_5310XXXXXXXX6519.csv"
    df_mapped = miles_and_more_mapper.map_miles_csv(sample_csv_path)

    print("Mapped DataFrame:")
    print(df_mapped.head())

if __name__ == "__main__":
    main()
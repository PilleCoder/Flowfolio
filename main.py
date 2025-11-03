from data_sources import bank_liga_mapper

def main():
    # Example usage of the bank_liga_mapper
    sample_csv_path = "data/raw/Umsaetze_DE15750903000003106667_2025.11.03.csv"
    df_mapped = bank_liga_mapper.map_liga_csv(sample_csv_path)

    print("Mapped DataFrame:")
    print(df_mapped.head())

if __name__ == "__main__":
    main()
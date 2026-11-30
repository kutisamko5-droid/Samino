import pandas as pd

def _read_csv_safe(file_or_path) -> pd.DataFrame:
    """Skúsi načítať CSV v UTF-8, pri chybe použije Windows-1250 (cp1250)."""
    for encoding in ("utf-8", "cp1250", "latin1"):
        try:
            if hasattr(file_or_path, "seek"):
                file_or_path.seek(0)
            return pd.read_csv(file_or_path, encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError("Nepodarilo sa rozpoznať kódovanie CSV súboru.")

def load_inventory_file(uploaded_file) -> pd.DataFrame:
    """Načíta CSV alebo Excel súbor do pandas DataFrame."""
    filename = uploaded_file.name.lower()
    if filename.endswith(".csv"):
        return _read_csv_safe(uploaded_file)
    elif filename.endswith((".xlsx", ".xls")):
        return pd.read_excel(uploaded_file)
    else:
        raise ValueError("Nepodporovaný formát súboru. Použi CSV alebo Excel (.xlsx).")

def load_sample_data(path: str = "data/sample_inventory.csv") -> pd.DataFrame:
    """Načíta lokálny testovací dataset."""
    return _read_csv_safe(path)

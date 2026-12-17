import pandas as pd
import pytest
from scripts.load_to_supabase import load_dataframe


def test_two_years(tmp_path):
    path = tmp_path / "years.xlsx"
    row = pd.DataFrame([["A", "2010-01-01", 7, "P", "Tea", 1, 2, "UK"]],
                       columns=["Invoice", "InvoiceDate", "Customer ID", "StockCode", "Description", "Quantity", "Price", "Country"])
    with pd.ExcelWriter(path) as writer:
        row.to_excel(writer, sheet_name="first", index=False)
        row.rename(columns={"Price":"UnitPrice"}).to_excel(writer, sheet_name="next", index=False)
    assert load_dataframe(str(path)).unit_price.tolist() == [2, 2]
    with pd.ExcelWriter(path) as writer:
        row.to_excel(writer, sheet_name="first", index=False)
        row.drop(columns="Price").to_excel(writer, sheet_name="broken", index=False)
    with pytest.raises(ValueError, match="broken"):
        load_dataframe(str(path))

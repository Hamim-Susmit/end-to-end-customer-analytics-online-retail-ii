import json
from pathlib import Path
import pandas as pd
import pytest


def test_both_retail_years(tmp_path):
    notebook = json.loads(Path('projects/01_eda/notebooks/eda_online_retail_ii.ipynb').read_text(encoding='utf-8'))
    source = next(''.join(c['source']) for c in notebook['cells'] if 'def load_data(' in ''.join(c['source']))
    ns = {'pd': pd, 'Path': Path}
    exec(source[source.index('COLUMN_MAP ='):source.index('raw_df = load_data')], ns)
    columns = ['Invoice', 'StockCode', 'Description', 'Quantity', 'InvoiceDate', 'Price', 'Customer ID', 'Country']
    frame = pd.DataFrame([[1, 'A', 'Tea', 2, '2010-01-01', 5, 3, 'UK']], columns=columns)
    path = tmp_path / 'retail.xlsx'
    with pd.ExcelWriter(path, engine='openpyxl') as writer:
        frame.to_excel(writer, sheet_name='Year 1', index=False)
        frame.assign(Invoice=2).rename(columns={'Price':'UnitPrice'}).to_excel(writer, sheet_name='Year 2', index=False)
    result = ns['load_data'](tmp_path)
    assert result.invoice.tolist() == [1, 2]
    assert result.unit_price.sum() == 10
    with pd.ExcelWriter(path, engine='openpyxl') as writer:
        frame.to_excel(writer, index=False)
        frame.drop(columns='Quantity').to_excel(writer, sheet_name='broken', index=False)
    with pytest.raises(ValueError, match='broken'):
        ns['load_data'](tmp_path)

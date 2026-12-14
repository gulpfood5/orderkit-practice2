# orderkit

Small order-pricing helpers for a demo storefront: line items, subtotals,
discount codes and provincial sales tax. Sample code with made-up data.

## Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
ruff check .
pytest
```

"""Re-check facts.csv against its sources: every row's page_says must appear on its page. Same method as car-ownership-facts/check.py, which this runs.

    python library/datasets/seattle-adu-costs-and-rents/check.py
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("page_check", HERE.parent / "car-ownership-facts" / "check.py")
page_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(page_check)
page_check.HERE, page_check.TABLES = HERE, ["facts.csv"]

if __name__ == "__main__":
    page_check.main()

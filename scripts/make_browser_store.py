"""New store with the three test accounts that scripts/check_app_browser.cjs signs in with. Never use it for real data:
the passwords are public.

Usage: python scripts/make_browser_store.py <new store.sqlite>
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from legal_ai.auth import AccountStore
from legal_ai.kb.import_review import ReviewStore

ACCOUNTS = (("admin", "Quản trị", "admin", "admin password 1"),
            ("phapche", "Nguyễn Pháp Chế", "reviewer", "review password 1"),
            ("nhansu", "Nhân sự", "reader", "reader password 1"))

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if Path(sys.argv[1]).exists():
        sys.exit(f"{sys.argv[1]} already exists; the browser check needs a new store")
    accounts = AccountStore(ReviewStore(sys.argv[1]).path)
    for account in ACCOUNTS:
        accounts.create(*account)

"""Base declarative model.

All tables inherit from this Base. Columns are declared inline with
mapped_column() in each model for maximum compatibility and clarity.
"""

from datetime import datetime, timezone
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass

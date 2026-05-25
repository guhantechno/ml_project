import os
from datetime import date
from sqlalchemy import create_engine, Column, Integer, Float, String, Boolean, Date, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker

# Setup database connection URL.
# If a PostgreSQL URL is available in the environment, we use it. Otherwise, default to local SQLite.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./finance_guardian.db")

# For SQLite, we require the check_same_thread=False parameter.
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    # PostgreSQL or other database engines
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class UserBudget(Base):
    __tablename__ = "user_budgets"

    id = Column(Integer, primary_key=True, index=True)
    monthly_salary = Column(Float, default=50000.0)
    needs_pct = Column(Float, default=50.0)      # 50% default
    wants_pct = Column(Float, default=30.0)      # 30% default
    savings_pct = Column(Float, default=20.0)    # 20% default

class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    type = Column(String, nullable=False)  # "Needs", "Wants", "Savings"
    is_custom = Column(Boolean, default=False)
    budget_limit = Column(Float, default=0.0)  # Allocated budget for this category

class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    category_name = Column(String, nullable=False)
    date = Column(Date, default=date.today, nullable=False)
    classification = Column(String, default="Want")  # "Need", "Want", "Waste"
    description = Column(String, nullable=True)

class ProductPrice(Base):
    __tablename__ = "product_prices"

    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String, index=True, nullable=False)
    date = Column(Date, default=date.today, nullable=False)
    price = Column(Float, nullable=False)

def init_db():
    Base.metadata.create_all(bind=engine)

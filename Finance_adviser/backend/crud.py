from sqlalchemy.orm import Session
from datetime import date
from typing import List, Optional
from .database import UserBudget, Category, Expense, ProductPrice
from . import schemas

# Seeding default categories
DEFAULT_CATEGORIES = [
    # Needs
    {"name": "Food", "type": "Needs", "budget_limit": 5000.0, "is_custom": False},
    {"name": "Groceries", "type": "Needs", "budget_limit": 8000.0, "is_custom": False},
    {"name": "Petrol", "type": "Needs", "budget_limit": 3000.0, "is_custom": False},
    {"name": "Medical", "type": "Needs", "budget_limit": 2000.0, "is_custom": False},
    {"name": "Bike Service", "type": "Needs", "budget_limit": 1000.0, "is_custom": False},
    # Wants
    {"name": "Shopping", "type": "Wants", "budget_limit": 6000.0, "is_custom": False},
    {"name": "Picnic", "type": "Wants", "budget_limit": 2000.0, "is_custom": False},
    {"name": "Subscriptions", "type": "Wants", "budget_limit": 1500.0, "is_custom": False},
    # Savings
    {"name": "Emergency Fund", "type": "Savings", "budget_limit": 5000.0, "is_custom": False},
    {"name": "Investment", "type": "Savings", "budget_limit": 5000.0, "is_custom": False},
]

def seed_default_categories(db: Session):
    for cat_data in DEFAULT_CATEGORIES:
        existing = db.query(Category).filter(Category.name == cat_data["name"]).first()
        if not existing:
            cat = Category(**cat_data)
            db.add(cat)
    db.commit()

# User Budget CRUD
def get_user_budget(db: Session) -> UserBudget:
    budget = db.query(UserBudget).first()
    if not budget:
        budget = UserBudget(
            monthly_salary=50000.0,
            needs_pct=50.0,
            wants_pct=30.0,
            savings_pct=20.0
        )
        db.add(budget)
        db.commit()
        db.refresh(budget)
    return budget

def update_user_budget(db: Session, budget_update: schemas.UserBudgetUpdate) -> UserBudget:
    budget = get_user_budget(db)
    
    if budget_update.monthly_salary is not None:
        budget.monthly_salary = budget_update.monthly_salary
    if budget_update.needs_pct is not None:
        budget.needs_pct = budget_update.needs_pct
    if budget_update.wants_pct is not None:
        budget.wants_pct = budget_update.wants_pct
    if budget_update.savings_pct is not None:
        budget.savings_pct = budget_update.savings_pct
        
    db.commit()
    db.refresh(budget)
    return budget

# Category CRUD
def get_categories(db: Session) -> List[Category]:
    # Make sure default categories exist before returning
    seed_default_categories(db)
    return db.query(Category).all()

def get_category_by_name(db: Session, name: str) -> Optional[Category]:
    return db.query(Category).filter(Category.name == name).first()

def create_category(db: Session, category: schemas.CategoryCreate) -> Category:
    db_cat = Category(
        name=category.name,
        type=category.type,
        is_custom=category.is_custom,
        budget_limit=category.budget_limit
    )
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat

def update_category(db: Session, name: str, category_update: schemas.CategoryUpdate) -> Optional[Category]:
    db_cat = get_category_by_name(db, name)
    if not db_cat:
        return None
        
    if category_update.type is not None:
        db_cat.type = category_update.type
    if category_update.budget_limit is not None:
        db_cat.budget_limit = category_update.budget_limit
        
    db.commit()
    db.refresh(db_cat)
    return db_cat

def delete_category(db: Session, name: str) -> bool:
    db_cat = get_category_by_name(db, name)
    if not db_cat:
        return False
    
    # We must also reclassify any expenses in this category to an "Other" category or delete them.
    # To keep things clean, we will re-classify them as "Other" (Wants) if Category is custom.
    db.delete(db_cat)
    db.commit()
    return True

# Expense CRUD
def get_expenses(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    classification: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> List[Expense]:
    query = db.query(Expense)
    
    if category:
        query = query.filter(Expense.category_name == category)
    if classification:
        query = query.filter(Expense.classification == classification)
    if start_date:
        query = query.filter(Expense.date >= start_date)
    if end_date:
        query = query.filter(Expense.date <= end_date)
        
    return query.order_by(Expense.date.desc(), Expense.id.desc()).offset(skip).limit(limit).all()

def get_expense_count(
    db: Session,
    category: Optional[str] = None,
    classification: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
) -> int:
    query = db.query(Expense)
    
    if category:
        query = query.filter(Expense.category_name == category)
    if classification:
        query = query.filter(Expense.classification == classification)
    if start_date:
        query = query.filter(Expense.date >= start_date)
    if end_date:
        query = query.filter(Expense.date <= end_date)
        
    return query.count()

def create_expense(db: Session, expense: schemas.ExpenseCreate, auto_classification: str = "Want") -> Expense:
    # If the user explicitly provided a classification, use it. Otherwise use the auto-classified label.
    classification_label = expense.classification if expense.classification else auto_classification
    
    db_expense = Expense(
        title=expense.title,
        amount=expense.amount,
        category_name=expense.category_name,
        date=expense.date,
        classification=classification_label,
        description=expense.description
    )
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense

def update_expense(db: Session, expense_id: int, expense_update: schemas.ExpenseUpdate) -> Optional[Expense]:
    db_expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not db_expense:
        return None
        
    update_data = expense_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_expense, key, value)
        
    db.commit()
    db.refresh(db_expense)
    return db_expense

def delete_expense(db: Session, expense_id: int) -> bool:
    db_expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not db_expense:
        return False
    db.delete(db_expense)
    db.commit()
    return True

# Product Prices CRUD
def get_product_prices(db: Session, product_name: str) -> List[ProductPrice]:
    return db.query(ProductPrice).filter(ProductPrice.product_name == product_name).order_by(ProductPrice.date.asc()).all()

def create_product_price(db: Session, price_data: schemas.ProductPriceCreate) -> ProductPrice:
    db_price = ProductPrice(
        product_name=price_data.product_name,
        date=price_data.date,
        price=price_data.price
    )
    db.add(db_price)
    db.commit()
    db.refresh(db_price)
    return db_price

def get_distinct_products(db: Session) -> List[str]:
    results = db.query(ProductPrice.product_name).distinct().all()
    return [r[0] for r in results]

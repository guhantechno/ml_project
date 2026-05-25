import os
from fastapi import FastAPI, Depends, HTTPException, Query, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import date
from typing import List, Optional, Dict

from .database import SessionLocal, init_db, Expense, ProductPrice
from . import schemas, crud
from .mock_data import generate_mock_data
from .ml.classifier import classifier_instance
from .ml.advisor import FinancialAdvisor
from .scheduler import run_price_scheduler, collect_daily_prices

app = FastAPI(
    title="AI Financial Guardian API",
    description="Backend API powering the Smart Budgeting, Saving & Purchase Advisor",
    version="1.0.0"
)

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get db session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def retrain_classifier(db: Session):
    """Utility to query all expenses and retrain the ML classifier."""
    print("AI Financial Guardian: Re-training expense classifier...")
    expenses = db.query(Expense).all()
    expense_dicts = [
        {
            "title": e.title,
            "category_name": e.category_name,
            "amount": e.amount,
            "classification": e.classification
        } for e in expenses
    ]
    classifier_instance.train(expense_dicts)
    print(f"Expense Classifier trained successfully! ML status: {classifier_instance.is_trained}")

@app.on_event("startup")
def startup_event():
    # 1. Initialize Database Tables
    init_db()
    
    # 2. Check if DB is empty; if so, populate mock data
    db = SessionLocal()
    try:
        expense_count = db.query(Expense).count()
        if expense_count == 0:
            print("Database is empty. Seeding realistic historical data...")
            generate_mock_data(db)
        
        # 3. Synchronize/craw prices for today
        collect_daily_prices(db, date.today())
        
        # 4. Train the ML classifier on startup
        retrain_classifier(db)
    except Exception as e:
        print(f"Error during startup seeder: {e}")
    finally:
        db.close()
        
    # 5. Spin up the automated price scraping scheduler (runs once an hour)
    run_price_scheduler(interval_seconds=3600)

# --- Budget Routes ---
@app.get("/budget", response_model=schemas.UserBudgetResponse)
def get_budget(db: Session = Depends(get_db)):
    return crud.get_user_budget(db)

@app.put("/budget", response_model=schemas.UserBudgetResponse)
def update_budget(budget: schemas.UserBudgetUpdate, db: Session = Depends(get_db)):
    return crud.update_user_budget(db, budget)

# --- Category Routes ---
@app.get("/categories", response_model=List[schemas.CategoryResponse])
def read_categories(db: Session = Depends(get_db)):
    return crud.get_categories(db)

@app.post("/categories", response_model=schemas.CategoryResponse)
def create_category(category: schemas.CategoryCreate, db: Session = Depends(get_db)):
    db_cat = crud.get_category_by_name(db, category.name)
    if db_cat:
        raise HTTPException(status_code=400, detail="Category already exists")
    return crud.create_category(db, category)

@app.put("/categories/{name}", response_model=schemas.CategoryResponse)
def update_category(name: str, category_update: schemas.CategoryUpdate, db: Session = Depends(get_db)):
    db_cat = crud.update_category(db, name, category_update)
    if not db_cat:
        raise HTTPException(status_code=404, detail="Category not found")
    return db_cat

@app.delete("/categories/{name}")
def delete_category(name: str, db: Session = Depends(get_db)):
    # Check if category is standard
    db_cat = crud.get_category_by_name(db, name)
    if not db_cat:
        raise HTTPException(status_code=404, detail="Category not found")
    if not db_cat.is_custom:
        raise HTTPException(status_code=400, detail="Cannot delete default system categories")
        
    success = crud.delete_category(db, name)
    return {"message": f"Category '{name}' deleted successfully" if success else "Failed to delete category"}

# --- Expense Routes ---
@app.get("/expenses")
def read_expenses(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    classification: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    expenses = crud.get_expenses(db, skip=skip, limit=limit, category=category, classification=classification, start_date=start_date, end_date=end_date)
    total = crud.get_expense_count(db, category=category, classification=classification, start_date=start_date, end_date=end_date)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": [schemas.ExpenseResponse.from_orm(e) for e in expenses]
    }

@app.post("/expenses", response_model=schemas.ExpenseResponse)
def create_expense(
    expense: schemas.ExpenseCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    # Verify category exists
    db_cat = crud.get_category_by_name(db, expense.category_name)
    if not db_cat:
        raise HTTPException(status_code=400, detail="Invalid category name")
        
    # Auto-classify expense on entry using our ML model
    predicted_class = classifier_instance.predict(
        title=expense.title,
        category_name=expense.category_name,
        amount=expense.amount
    )
    
    new_expense = crud.create_expense(db, expense, auto_classification=predicted_class)
    
    # Retrain classifier in background to capture updates
    background_tasks.add_task(retrain_classifier, db)
    return new_expense

@app.put("/expenses/{expense_id}", response_model=schemas.ExpenseResponse)
def update_expense(
    expense_id: int,
    expense_update: schemas.ExpenseUpdate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    updated = crud.update_expense(db, expense_id, expense_update)
    if not updated:
        raise HTTPException(status_code=404, detail="Expense not found")
        
    # User feedback loop: if the user corrected the classification,
    # we trigger a retrain so the ML models adapt to user's personalized habits!
    if expense_update.classification is not None:
        background_tasks.add_task(retrain_classifier, db)
        
    return updated

@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    success = crud.delete_expense(db, expense_id)
    if not success:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"message": f"Expense {expense_id} deleted successfully"}

# --- AI Insights and Analysis ---
@app.get("/insights/overview", response_model=schemas.SpendingOverview)
def get_insights_overview(db: Session = Depends(get_db)):
    # 1. Fetch budget rules
    budget = crud.get_user_budget(db)
    salary = budget.monthly_salary
    
    needs_limit = salary * (budget.needs_pct / 100.0)
    wants_limit = salary * (budget.wants_pct / 100.0)
    savings_limit = salary * (budget.savings_pct / 100.0)
    
    # 2. Get current month's expenses
    # Filter for expenses logged in the current calendar month
    today = date.today()
    start_of_month = date(today.year, today.month, 1)
    
    expenses = db.query(Expense).filter(Expense.date >= start_of_month).all()
    expense_dicts = [
        {
            "id": e.id,
            "title": e.title,
            "amount": e.amount,
            "category_name": e.category_name,
            "date": e.date,
            "classification": e.classification
        } for e in expenses
    ]
    
    # Get categories to check for caps
    categories = crud.get_categories(db)
    categories_dicts = [
        {"name": c.name, "budget_limit": c.budget_limit, "type": c.type} for c in categories
    ]
    
    # 3. Calculate category groups spending
    # Map category names to their types (Needs, Wants, Savings)
    cat_type_map = {c.name: c.type for c in categories}
    
    needs_spent = 0.0
    wants_spent = 0.0
    savings_saved = 0.0
    
    for e in expenses:
        c_type = cat_type_map.get(e.category_name, "Wants")
        if c_type == "Needs":
            needs_spent += e.amount
        elif c_type == "Wants":
            wants_spent += e.amount
        elif c_type == "Savings":
            savings_saved += e.amount
            
    total_spent = needs_spent + wants_spent
    # Actual savings is remaining income
    actual_savings = max(0.0, salary - total_spent)
    
    # Compute Financial Health Score and alerts
    health_score, alerts = FinancialAdvisor.calculate_health_score(
        salary=salary,
        target_savings_pct=budget.savings_pct,
        expenses=expense_dicts,
        categories=categories_dicts
    )
    
    return schemas.SpendingOverview(
        total_spent=total_spent,
        remaining_budget=actual_savings,
        needs_spent=needs_spent,
        needs_limit=needs_limit,
        wants_spent=wants_spent,
        wants_limit=wants_limit,
        savings_saved=savings_saved,
        savings_limit=savings_limit,
        health_score=health_score,
        alerts=alerts
    )

@app.get("/insights/optimizer")
def get_insights_optimizer(db: Session = Depends(get_db)):
    """
    Analyzes potential savings impact if discretionary categories (Wants)
    or categories loaded with 'Waste' classifications are reduced.
    """
    categories = crud.get_categories(db)
    today = date.today()
    start_of_month = date(today.year, today.month, 1)
    
    # Get total spent in each category this month
    cat_spending = {}
    cat_waste = {}
    
    expenses = db.query(Expense).filter(Expense.date >= start_of_month).all()
    for e in expenses:
        cat_spending[e.category_name] = cat_spending.get(e.category_name, 0.0) + e.amount
        if e.classification == "Waste":
            cat_waste[e.category_name] = cat_waste.get(e.category_name, 0.0) + e.amount
            
    optimization_targets = []
    
    for c in categories:
        # Optimization is targeted at Wants (like Shopping, Picnic, Gym, Subscriptions)
        # or any category that contains Waste.
        spent = cat_spending.get(c.name, 0.0)
        waste = cat_waste.get(c.name, 0.0)
        
        if spent > 0 and (c.type == "Wants" or waste > 0):
            # Calculate potential savings: recommend reducing by 30% or completely cutting Waste
            potential_reduction = waste if waste > 0 else spent * 0.40
            potential_reduction = min(spent, potential_reduction)
            
            optimization_targets.append({
                "category_name": c.name,
                "category_type": c.type,
                "monthly_spent": spent,
                "waste_spent": waste,
                "recommended_reduction": round(potential_reduction, 2),
                "monthly_savings_impact": round(potential_reduction, 2),
                "yearly_savings_impact": round(potential_reduction * 12, 2),
                "reason": (
                    f"Contains ₹{waste:,.2f} of classified unnecessary Waste."
                    if waste > 0 else
                    f"Discretionary category (Wants). Reducing by 40% boosts savings immediately."
                )
            })
            
    return {"optimization_targets": optimization_targets}

@app.post("/insights/reallocate")
def reallocate_funds(request: schemas.ReallocateRequest, db: Session = Depends(get_db)):
    """
    Dynamically reallocates saved amounts from a category limit into Savings limit or another Needs category.
    """
    source_cat = crud.get_category_by_name(db, request.source_category)
    target_cat = crud.get_category_by_name(db, request.target_category)
    
    if not source_cat:
        raise HTTPException(status_code=400, detail=f"Source category '{request.source_category}' not found")
    if not target_cat:
        raise HTTPException(status_code=400, detail=f"Target category '{request.target_category}' not found")
        
    if source_cat.budget_limit < request.reduction_amount:
        raise HTTPException(status_code=400, detail=f"Cannot reduce budget below existing allocation. Capped at ₹{source_cat.budget_limit}")
        
    # Shift limits
    source_cat.budget_limit = round(source_cat.budget_limit - request.reduction_amount, 2)
    target_cat.budget_limit = round(target_cat.budget_limit + request.reduction_amount, 2)
    
    db.commit()
    return {
        "message": f"Successfully reallocated ₹{request.reduction_amount:,.2f} from '{source_cat.name}' to '{target_cat.name}'",
        "source_category": {
            "name": source_cat.name,
            "new_limit": source_cat.budget_limit
        },
        "target_category": {
            "name": target_cat.name,
            "new_limit": target_cat.budget_limit
        }
    }

# --- Purchase Advisor and Commodity Prediction Routes ---
@app.get("/advisor/recommendations", response_model=List[schemas.RecommendationResponse])
def get_recommendations(
    confidence_threshold: float = Query(0.60, ge=0.0, le=1.0),
    price_increase_threshold: float = Query(2.0, ge=0.0),
    db: Session = Depends(get_db)
):
    # Fetch all tracked products
    products = crud.get_distinct_products(db)
    
    # Group history by product
    products_prices = {}
    for p in products:
        prices_db = crud.get_product_prices(db, p)
        products_prices[p] = [
            {"date": pr.date, "price": pr.price} for pr in prices_db
        ]
        
    # Get all expenses for frequency check
    expenses_db = db.query(Expense).all()
    expenses = [
        {"title": e.title, "category_name": e.category_name, "amount": e.amount} for e in expenses_db
    ]
    
    recommendations = FinancialAdvisor.get_purchase_recommendations(
        expenses=expenses,
        products_prices=products_prices,
        confidence_threshold=confidence_threshold,
        price_increase_threshold=price_increase_threshold
    )
    
    # Return formatted schema
    return [schemas.RecommendationResponse(**r) for r in recommendations]

@app.get("/advisor/prices/{product_name}")
def get_price_trends(product_name: str, forecast_days: int = 15, db: Session = Depends(get_db)):
    """
    Returns historical pricing and predicted forecasting arrays for visualization.
    """
    prices_db = crud.get_product_prices(db, product_name)
    if not prices_db:
        raise HTTPException(status_code=404, detail="Product not found in tracking registry")
        
    prices = [{"date": pr.date, "price": pr.price} for pr in prices_db]
    
    from .ml.forecasting import PriceForecaster
    predictions, forecast_dates, pct_change, confidence = PriceForecaster.forecast_product_price(prices, forecast_days=forecast_days)
    
    return {
        "product_name": product_name,
        "historical": [
            {"date": p["date"].isoformat(), "price": p["price"]} for p in prices[-30:] # Last 30 days for plotting
        ],
        "forecast": [
            {"date": fd.isoformat(), "price": round(fp, 2)} for fd, fp in zip(forecast_dates, predictions)
        ],
        "confidence": confidence,
        "pct_change": pct_change
    }

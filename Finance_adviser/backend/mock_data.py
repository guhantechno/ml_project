import random
from datetime import date, timedelta
from sqlalchemy.orm import Session
from .database import SessionLocal, UserBudget, Category, Expense, ProductPrice
from .crud import seed_default_categories

# Product baseline and volatility
BASE_PRICES = {
    "Rice": 60.0,
    "Petrol": 103.5,
    "Groceries": 150.0,
    "Edible Oil": 140.0,
    "LPG Cylinder": 850.0,
    "Gym Supplements": 2500.0,
    "Premium Subscriptions": 649.0
}

VOLATILITY = {
    "Rice": 0.005,
    "Petrol": 0.003,
    "Groceries": 0.01,
    "Edible Oil": 0.008,
    "LPG Cylinder": 0.001,
    "Gym Supplements": 0.015,
    "Premium Subscriptions": 0.0
}

def generate_mock_data(db: Session, days_count: int = 120):
    """
    Pre-populates the database with 120 days of realistic financial history.
    """
    print(f"Generating {days_count} days of AI-ready mock data...")
    
    # 1. Clear existing database values to ensure a fresh, consistent seed
    db.query(Expense).delete()
    db.query(ProductPrice).delete()
    db.query(UserBudget).delete()
    db.query(Category).delete()
    db.commit()
    
    # 2. Seed Default Budget
    budget = UserBudget(
        monthly_salary=60000.0,
        needs_pct=50.0,
        wants_pct=30.0,
        savings_pct=20.0
    )
    db.add(budget)
    db.commit()
    
    # 3. Seed Default Categories
    seed_default_categories(db)
    
    # 4. Generate Product Prices
    start_date = date.today() - timedelta(days=days_count)
    current_prices = {k: v for k, v in BASE_PRICES.items()}
    
    product_price_objects = []
    
    # We will simulate price trends day by day
    for day in range(days_count + 1):
        target_date = start_date + timedelta(days=day)
        
        for prod, price in current_prices.items():
            # Apply trend
            vol = VOLATILITY[prod]
            if vol > 0:
                # Add a positive price drift over 120 days (inflation)
                drift = 0.0003
                # Petrol shock near day 60 (price jumps 8%)
                shock = 0.0
                if prod == "Petrol" and 55 <= day <= 60:
                    shock = 0.015  # rapid daily rise
                # Rice shock near day 100 (jumps 10% due to export ban)
                elif prod == "Rice" and 95 <= day <= 100:
                    shock = 0.02
                
                change = random.normalvariate(drift, vol) + shock
                current_prices[prod] = round(price * (1.0 + change), 2)
            
            product_price_objects.append(
                ProductPrice(
                    product_name=prod,
                    date=target_date,
                    price=current_prices[prod]
                )
            )
            
    db.bulk_save_objects(product_price_objects)
    db.commit()
    print("   - Product prices historical data seeded.")
    
    # 5. Generate Expenses
    expenses_objects = []
    
    expense_templates = [
        # (category, title, min_amt, max_amt, interval_days, classification, description)
        # Needs
        ("Groceries", "D-Mart Supermarket groceries", 1500.0, 3500.0, 4, "Need", "Weekly grocery store run"),
        ("Groceries", "Organic vegetables & milk", 300.0, 800.0, 2, "Need", "Fresh veggies and dairy"),
        ("Petrol", "Petrol Refuel - HP Pump", 1000.0, 1800.0, 6, "Need", "Weekly vehicle tank filling"),
        ("Petrol", "Shell Premium Petrol", 1200.0, 2200.0, 10, "Need", "Out-of-station fuel filling"),
        ("Food", "Swiggy dinner order", 300.0, 750.0, 3, "Need", "Food delivery when busy"),
        ("Food", "Office lunch meals", 150.0, 350.0, 1, "Need", "Daily office office canteen"),
        ("Medical", "Pharmacy prescription tablets", 400.0, 1200.0, 20, "Need", "Standard health tablets"),
        ("Medical", "Annual dental cleanup", 1500.0, 2500.0, 60, "Need", "Dentist clinic checkup"),
        ("Bike Service", "Bike general service & oil", 1200.0, 1800.0, 45, "Need", "Regular maintenance service"),
        
        # Wants
        ("Shopping", "Brand t-shirt & jeans", 1800.0, 4500.0, 12, "Want", "Zara weekend shopping"),
        ("Shopping", "Premium leather wallet", 1200.0, 2500.0, 40, "Want", "Accessory upgrade"),
        ("Picnic", "Weekend movie & snacks", 800.0, 1600.0, 10, "Want", "Multiplex film tickets"),
        ("Picnic", "Fine dining with friends", 1500.0, 3500.0, 15, "Want", "Celebration restaurant diner"),
        ("Subscriptions", "Netflix premium plan", 649.0, 649.0, 30, "Want", "Monthly OTT stream charge"),
        ("Subscriptions", "Spotify duo pack", 199.0, 199.0, 30, "Want", "Audio music pack"),
        
        # Waste
        ("Shopping", "Impulse buy gadget", 2000.0, 5000.0, 15, "Waste", "Online flash sale purchase of desk light"),
        ("Shopping", "Unused sports shaker", 800.0, 1500.0, 25, "Waste", "Unnecessary purchase at gym store"),
        ("Food", "Impulse midnight dessert", 400.0, 900.0, 8, "Waste", "High sugar cravings delivery"),
        ("Subscriptions", "Unused gym subscription", 1500.0, 1500.0, 30, "Waste", "Gym pack not attended in months"),
        ("Picnic", "Lost wallet cash penalty", 1000.0, 1000.0, 90, "Waste", "Negligence loss"),
        ("Shopping", "Credit card late payment fee", 500.0, 800.0, 30, "Waste", "Missed deadline penalty")
    ]
    
    for day in range(days_count + 1):
        target_date = start_date + timedelta(days=day)
        
        # Determine if we should generate an expense based on its interval
        for cat, title, min_amt, max_amt, interval, classification, desc in expense_templates:
            # Add some randomness to intervals (jitter of +/- 1 day)
            jitter_interval = max(1, interval + random.choice([-1, 0, 1])) if interval > 1 else 1
            
            # Use deterministic-random trigger
            if (day % jitter_interval) == 0 and random.random() < 0.85:
                amt = round(random.uniform(min_amt, max_amt), 2)
                
                # Add slight organic variance to titles
                mod_titles = [
                    title,
                    f"{title} (Retail)",
                    f"Quick {title}",
                    f"Super {title.split(' ')[0]}"
                ]
                final_title = random.choice(mod_titles)
                
                expenses_objects.append(
                    Expense(
                        title=final_title,
                        amount=amt,
                        category_name=cat,
                        date=target_date,
                        classification=classification,
                        description=desc
                    )
                )
                
    db.bulk_save_objects(expenses_objects)
    db.commit()
    print(f"   - Seeded {len(expenses_objects)} historical expenses across Needs, Wants, and Waste.")
    print("Database seeding completed successfully!")

if __name__ == "__main__":
    session = SessionLocal()
    try:
        generate_mock_data(session)
    finally:
        session.close()

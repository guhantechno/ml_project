import pandas as pd
from typing import List, Dict, Any, Tuple
from datetime import date, timedelta
from .forecasting import PriceForecaster

class FinancialAdvisor:
    @staticmethod
    def calculate_health_score(
        salary: float,
        target_savings_pct: float,
        expenses: List[dict],
        categories: List[dict]
    ) -> Tuple[int, List[str]]:
        """
        Calculates a score (0-100) and returns financial behavior alerts.
        """
        alerts = []
        if salary <= 0:
            return 0, ["Please input your salary to calculate your financial health score."]
            
        total_spent = sum(e["amount"] for e in expenses)
        
        # 1. Savings Rate Score (Max 40 points)
        # Savings = Salary - Total Spent
        actual_savings = salary - total_spent
        target_savings = salary * (target_savings_pct / 100.0)
        
        if actual_savings <= 0:
            savings_score = 0
            alerts.append("Urgent: Your spending exceeds your income! You are currently operating at a financial deficit.")
        else:
            savings_ratio = actual_savings / target_savings if target_savings > 0 else 1.0
            savings_score = int(min(40, savings_ratio * 40))
            
        # 2. Spending Discipline Score (Max 30 points)
        # Based on how much is classified as "Waste"
        waste_spent = sum(e["amount"] for e in expenses if e["classification"] == "Waste")
        if total_spent > 0:
            waste_ratio = waste_spent / total_spent
            # If waste is 0%, get 30 points. If waste is >= 30%, get 0 points.
            discipline_score = int(max(0, 30 * (1 - (waste_ratio / 0.3))))
            
            if waste_spent > 0:
                annual_saving = waste_spent * 12
                alerts.append(
                    f"Waste Alert: You spent ₹{waste_spent:,.2f} on unnecessary items this month. "
                    f"Elminating this waste would save you ₹{annual_saving:,.2f} annually!"
                )
        else:
            discipline_score = 30
            
        # 3. Budget Adherence Score (Max 30 points)
        # Check for category overruns
        overrun_amount = 0.0
        # Group expenses by category
        cat_spending = {}
        for e in expenses:
            cat_spending[e["category_name"]] = cat_spending.get(e["category_name"], 0.0) + e["amount"]
            
        # Compare with limits
        for c in categories:
            limit = c["budget_limit"]
            spent = cat_spending.get(c["name"], 0.0)
            if limit > 0 and spent > limit:
                diff = spent - limit
                overrun_amount += diff
                alerts.append(f"Overspending Alert: Category '{c['name']}' has exceeded its budget by ₹{diff:,.2f}!")
                
        budget_ratio = overrun_amount / salary if salary > 0 else 0.0
        # If overrun is 0%, get 30 points. If overrun is >= 20% of salary, get 0 points.
        budget_score = int(max(0, 30 * (1 - (budget_ratio / 0.2))))
        
        # 4. Behavioral Pattern Checks (Impulse buying alerts)
        # If user has > 2 discretionary (Wants) purchases in the last 48 hours, raise impulse buy warning
        today = date.today()
        recent_wants_count = 0
        for e in expenses:
            # handle both string and date objects
            e_date = e["date"]
            if isinstance(e_date, str):
                e_date = date.fromisoformat(e_date)
            if e["classification"] == "Want" and (today - e_date).days <= 2:
                recent_wants_count += 1
                
        if recent_wants_count >= 3:
            alerts.append(
                "Impulse Buying Alert: Multiple discretionary purchases (Wants) logged within the last 48 hours. "
                "Consider using a '24-hour wait rule' before buying non-essential items."
            )
            
        total_score = savings_score + discipline_score + budget_score
        total_score = max(0, min(100, total_score))
        
        return total_score, alerts

    @staticmethod
    def get_purchase_recommendations(
        expenses: List[dict],
        products_prices: Dict[str, List[dict]],
        confidence_threshold: float = 0.60,
        price_increase_threshold: float = 3.0
    ) -> List[dict]:
        """
        Smart Purchase Recommendation Engine.
        Returns product purchase suggestions with Explainable AI reasoning.
        """
        recommendations = []
        
        # Step 1: Compute user usage frequency of products
        # If product name is matching keywords in the expense history, we assume it's used
        # Let's count how many times user purchased items in matching categories
        # Also map products to their essentiality
        product_essentiality = {
            "Rice": True,
            "Petrol": True,
            "Groceries": True,
            "Edible Oil": True,
            "LPG Cylinder": True,
            "Coffee Beans": False,
            "Gym Supplements": False,
            "Premium Subscriptions": False
        }
        
        # Count frequency from historical expenses
        expense_titles = [e["title"].lower() for e in expenses]
        
        for prod_name, prices in products_prices.items():
            if not prices:
                continue
                
            # Forecast next 7 days
            predictions, dates, pct_change, confidence = PriceForecaster.forecast_product_price(prices, forecast_days=7)
            
            if not predictions:
                continue
                
            current_price = prices[-1]["price"]
            predicted_price = predictions[-1]
            
            # Determine usage frequency from expense titles
            matches = sum(1 for t in expense_titles if prod_name.lower() in t)
            if matches >= 3:
                frequency = "High"
            elif matches >= 1:
                frequency = "Medium"
            else:
                frequency = "Low"
                
            is_essential = product_essentiality.get(prod_name, False)
            
            # Apply Engine Criteria:
            # 1. Product is essential
            # 2. Frequently used (Medium or High frequency)
            # 3. Price is predicted to increase above threshold with high confidence
            
            should_recommend = False
            action = "Wait"
            explanation = ""
            
            if is_essential and frequency in ["High", "Medium"] and pct_change >= price_increase_threshold and confidence >= confidence_threshold:
                should_recommend = True
                action = "Buy Now"
                explanation = (
                    f"⚠️ {prod_name} prices are predicted to increase by **{pct_change:.1f}%** over the next week "
                    f"(Confidence: {confidence*100:.0f}%). Since you purchase this essential item regularly ({frequency} frequency), "
                    f"buying a monthly supply now will save you approximately ₹{((predicted_price - current_price) * 5):,.2f}."
                )
            elif pct_change < 0 and abs(pct_change) >= 2.0 and confidence >= confidence_threshold:
                action = "Wait"
                explanation = (
                    f"📉 {prod_name} prices are predicted to drop by **{abs(pct_change):.1f}%** next week "
                    f"(Confidence: {confidence*100:.0f}%). We recommend holding off on any bulk purchase for 7 days to get the best deal."
                )
            else:
                action = "Hold"
                explanation = (
                    f"⚖️ {prod_name} prices are expected to remain stable (predicted shift: {pct_change:+.1f}%, "
                    f"Confidence: {confidence*100:.0f}%). No pre-emptive action is required."
                )
                
            # We want to display recommendations for all tracked items, but prioritize and flag the "Buy Now" ones.
            recommendations.append({
                "product_name": prod_name,
                "current_price": current_price,
                "predicted_price": predicted_price,
                "price_change_pct": pct_change,
                "confidence": confidence,
                "action": action,
                "is_essential": is_essential,
                "frequency": frequency,
                "explanation": explanation,
                "should_recommend": should_recommend
            })
            
        # Sort recommendations: Put "Buy Now" first, then "Wait", then "Hold"
        action_priority = {"Buy Now": 0, "Wait": 1, "Hold": 2}
        recommendations.sort(key=lambda r: action_priority.get(r["action"], 3))
        
        # Limit the highly urgent recommendations to at most 3 items to prevent spamming
        urgent_count = 0
        final_recs = []
        for r in recommendations:
            if r["action"] == "Buy Now":
                if urgent_count < 3:
                    final_recs.append(r)
                    urgent_count += 1
                else:
                    # Downgrade to hold or skip to avoid spamming the user
                    r["should_recommend"] = False
                    final_recs.append(r)
            else:
                final_recs.append(r)
                
        return final_recs

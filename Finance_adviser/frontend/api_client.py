import requests
from typing import List, Dict, Any, Optional
from datetime import date

API_BASE_URL = "http://127.0.0.1:8000"

class APIClient:
    @staticmethod
    def get_budget() -> Dict[str, Any]:
        response = requests.get(f"{API_BASE_URL}/budget")
        response.raise_for_status()
        return response.json()

    @staticmethod
    def update_budget(salary: float, needs: float, wants: float, savings: float) -> Dict[str, Any]:
        payload = {
            "monthly_salary": salary,
            "needs_pct": needs,
            "wants_pct": wants,
            "savings_pct": savings
        }
        response = requests.put(f"{API_BASE_URL}/budget", json=payload)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def get_categories() -> List[Dict[str, Any]]:
        response = requests.get(f"{API_BASE_URL}/categories")
        response.raise_for_status()
        return response.json()

    @staticmethod
    def add_category(name: str, type: str, limit: float = 0.0) -> Dict[str, Any]:
        payload = {
            "name": name,
            "type": type,
            "is_custom": True,
            "budget_limit": limit
        }
        response = requests.post(f"{API_BASE_URL}/categories", json=payload)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def update_category(name: str, type: str, limit: float) -> Dict[str, Any]:
        payload = {
            "type": type,
            "budget_limit": limit
        }
        response = requests.put(f"{API_BASE_URL}/categories/{name}", json=payload)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def delete_category(name: str) -> Dict[str, Any]:
        response = requests.delete(f"{API_BASE_URL}/categories/{name}")
        response.raise_for_status()
        return response.json()

    @staticmethod
    def get_expenses(
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None,
        classification: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict[str, Any]:
        params = {"skip": skip, "limit": limit}
        if category:
            params["category"] = category
        if classification:
            params["classification"] = classification
        if start_date:
            params["start_date"] = start_date.isoformat()
        if end_date:
            params["end_date"] = end_date.isoformat()
            
        response = requests.get(f"{API_BASE_URL}/expenses", params=params)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def add_expense(
        title: str,
        amount: float,
        category_name: str,
        expense_date: date,
        classification: Optional[str] = None,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        payload = {
            "title": title,
            "amount": amount,
            "category_name": category_name,
            "date": expense_date.isoformat(),
            "description": description
        }
        if classification:
            payload["classification"] = classification
            
        response = requests.post(f"{API_BASE_URL}/expenses", json=payload)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def update_expense(
        expense_id: int,
        classification: Optional[str] = None,
        title: Optional[str] = None,
        amount: Optional[float] = None,
        category_name: Optional[str] = None,
        expense_date: Optional[date] = None,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        payload = {}
        if classification is not None:
            payload["classification"] = classification
        if title is not None:
            payload["title"] = title
        if amount is not None:
            payload["amount"] = amount
        if category_name is not None:
            payload["category_name"] = category_name
        if expense_date is not None:
            payload["date"] = expense_date.isoformat()
        if description is not None:
            payload["description"] = description
            
        response = requests.put(f"{API_BASE_URL}/expenses/{expense_id}", json=payload)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def delete_expense(expense_id: int) -> Dict[str, Any]:
        response = requests.delete(f"{API_BASE_URL}/expenses/{expense_id}")
        response.raise_for_status()
        return response.json()

    @staticmethod
    def get_insights_overview() -> Dict[str, Any]:
        response = requests.get(f"{API_BASE_URL}/insights/overview")
        response.raise_for_status()
        return response.json()

    @staticmethod
    def get_insights_optimizer() -> Dict[str, Any]:
        response = requests.get(f"{API_BASE_URL}/insights/optimizer")
        response.raise_for_status()
        return response.json()

    @staticmethod
    def reallocate_funds(source: str, target: str, amount: float) -> Dict[str, Any]:
        payload = {
            "source_category": source,
            "target_category": target,
            "reduction_amount": amount
        }
        response = requests.post(f"{API_BASE_URL}/insights/reallocate", json=payload)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def get_purchase_recommendations(confidence: float = 0.60, price_inc: float = 2.0) -> List[Dict[str, Any]]:
        params = {"confidence_threshold": confidence, "price_increase_threshold": price_inc}
        response = requests.get(f"{API_BASE_URL}/advisor/recommendations", params=params)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def get_price_trends(product_name: str, forecast_days: int = 15) -> Dict[str, Any]:
        params = {"forecast_days": forecast_days}
        response = requests.get(f"{API_BASE_URL}/advisor/prices/{product_name}", params=params)
        response.raise_for_status()
        return response.json()

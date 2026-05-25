from pydantic import BaseModel, Field
from datetime import date
from typing import List, Optional, Dict

# Budget schemas
class UserBudgetBase(BaseModel):
    monthly_salary: float = Field(..., ge=0)
    needs_pct: float = Field(50.0, ge=0, le=100)
    wants_pct: float = Field(30.0, ge=0, le=100)
    savings_pct: float = Field(20.0, ge=0, le=100)

class UserBudgetUpdate(BaseModel):
    monthly_salary: Optional[float] = Field(None, ge=0)
    needs_pct: Optional[float] = Field(None, ge=0, le=100)
    wants_pct: Optional[float] = Field(None, ge=0, le=100)
    savings_pct: Optional[float] = Field(None, ge=0, le=100)

class UserBudgetResponse(UserBudgetBase):
    id: int

    class Config:
        from_attributes = True

# Category schemas
class CategoryBase(BaseModel):
    name: str
    type: str = Field(..., description="Must be 'Needs', 'Wants', or 'Savings'")
    is_custom: bool = False
    budget_limit: float = Field(0.0, ge=0)

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseModel):
    type: Optional[str] = None
    budget_limit: Optional[float] = Field(None, ge=0)

class CategoryResponse(CategoryBase):
    id: int

    class Config:
        from_attributes = True

# Expense schemas
class ExpenseBase(BaseModel):
    title: str
    amount: float = Field(..., gt=0)
    category_name: str
    date: date
    classification: str = Field("Want", description="Must be 'Need', 'Want', or 'Waste'")
    description: Optional[str] = None

class ExpenseCreate(BaseModel):
    title: str
    amount: float = Field(..., gt=0)
    category_name: str
    date: date
    classification: Optional[str] = None  # Backend will auto-classify if omitted
    description: Optional[str] = None

class ExpenseUpdate(BaseModel):
    title: Optional[str] = None
    amount: Optional[float] = Field(None, gt=0)
    category_name: Optional[str] = None
    date: Optional[date] = None
    classification: Optional[str] = None
    description: Optional[str] = None

class ExpenseResponse(ExpenseBase):
    id: int

    class Config:
        from_attributes = True

# Expense Stats & Insights
class SpendingOverview(BaseModel):
    total_spent: float
    remaining_budget: float
    needs_spent: float
    needs_limit: float
    wants_spent: float
    wants_limit: float
    savings_saved: float
    savings_limit: float
    health_score: int
    alerts: List[str]

# Product schemas
class ProductPriceBase(BaseModel):
    product_name: str
    date: date
    price: float = Field(..., gt=0)

class ProductPriceCreate(ProductPriceBase):
    pass

class ProductPriceResponse(ProductPriceBase):
    id: int

    class Config:
        from_attributes = True

# Recommendation schemas
class RecommendationResponse(BaseModel):
    product_name: str
    current_price: float
    predicted_price: float
    price_change_pct: float
    confidence: float
    action: str  # "Buy Now" or "Wait"
    is_essential: bool
    frequency: str  # "High", "Medium", "Low"
    explanation: str

# Reallocation schemas
class ReallocateRequest(BaseModel):
    source_category: str
    target_category: str  # e.g. "Savings" or a specific Essential Category
    reduction_amount: float = Field(..., gt=0)

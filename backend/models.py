from pydantic import BaseModel, EmailStr, Field

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)

class LoginRequest(BaseModel):
    username: str
    password: str

class TransactionCreateRequest(BaseModel):
    user_id: int
    amount: float = Field(..., gt=0)
    type: str = Field(..., pattern="^(income|expense)$")
    category: str = Field(..., min_length=1)
    description: str = ""
    date: str

class BudgetSetRequest(BaseModel):
    user_id: int
    category: str = Field(..., min_length=1)
    amount: float = Field(..., gt=0)
    month: str = Field(..., pattern=r"^\d{4}-\d{2}$")

class GoalCreateRequest(BaseModel):
    user_id: int
    goal_name: str = Field(..., min_length=1)
    target_amount: float = Field(..., gt=0)
    target_date: str
    current_amount: float = Field(default=0.0, ge=0)

class GoalUpdateRequest(BaseModel):
    user_id: int
    current_amount: float = Field(..., ge=0)

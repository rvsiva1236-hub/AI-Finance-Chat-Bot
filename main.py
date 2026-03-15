from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn
import os
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

# Disable tokenizers parallelism to avoid issues
os.environ["TOKENIZERS_PARALLELISM"] = "false"

print("Starting main.py")

# Import database
from database import get_db, User, Expense, Goal, verify_password, get_password_hash

app = FastAPI(title="AI Financial Chatbot API")

# -----------------------------
# CORS Middleware
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Session Middleware
# -----------------------------
app.add_middleware(SessionMiddleware, secret_key="your-secret-key-here")

# -----------------------------
# Load Transformer Model
# -----------------------------
try:
    from transformers import T5ForConditionalGeneration, T5Tokenizer
    print("Loading transformer model: google/flan-t5-small...")

    model = T5ForConditionalGeneration.from_pretrained("google/flan-t5-small")
    tokenizer = T5Tokenizer.from_pretrained("google/flan-t5-small")

    print("Model loaded successfully.")
    is_model_loaded = True

except Exception as e:
    print(f"Error loading transformer model: {e}")
    model = None
    tokenizer = None
    is_model_loaded = False


# -----------------------------
# Import Custom Finance Logic
# -----------------------------
from finance_logic import process_financial_query


# -----------------------------
# Request Model
# -----------------------------
class ChatRequest(BaseModel):
    message: str

# Expense models
class ExpenseCreate(BaseModel):
    amount: float
    category: str
    date: str
    note: str = ""

class ExpenseResponse(BaseModel):
    id: int
    amount: float
    category: str
    date: str
    note: str

# Goal models
class GoalCreate(BaseModel):
    name: str
    target: float
    saved: float = 0.0
    category: str

class GoalResponse(BaseModel):
    id: int
    name: str
    target: float
    saved: float
    category: str

class GoalUpdate(BaseModel):
    saved: float

# Auth models
class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str


# -----------------------------
# Chat API Endpoint
# -----------------------------
@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):

    user_input = req.message.strip()

    # 1️⃣ Check custom financial logic first
    logic_response = process_financial_query(user_input)

    if logic_response.get("handled"):
        return {"reply": logic_response.get("reply")}

    # 2️⃣ If AI model not loaded
    if not is_model_loaded or model is None:
        return {
            "reply": "AI model not loaded. Please check server logs."
        }

    # 3️⃣ Detect finance related queries
    financial_keywords = [
        "savings","loan","invest","budget","bank","finance",
        "credit","money","account","deposit","withdrawal","interest"
    ]

    is_finance = any(word in user_input.lower() for word in financial_keywords)

    # 4️⃣ Prompt for the AI model
    if is_finance:
        prompt = f"You are a helpful financial assistant. Answer clearly: {user_input}"
    else:
        prompt = f"User says: {user_input}. Explain politely that you are a financial chatbot."

    try:
        input_ids = tokenizer(prompt, return_tensors="pt").input_ids
        outputs = model.generate(
            input_ids,
            max_length=150,
            do_sample=True,
            top_k=50,
            top_p=0.95
        )
        bot_reply = tokenizer.decode(outputs[0], skip_special_tokens=True)

        return {"reply": bot_reply}

    except Exception as e:
        return {
            "reply": f"Error while generating response: {str(e)}"
        }


@app.get("/test")
async def test():
    return {"message": "test"}
@app.post("/api/register")
async def register(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_password = get_password_hash(user.password)
    db_user = User(username=user.username, password_hash=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return {"message": "User created successfully"}

@app.post("/api/login")
async def login(user: UserLogin, request: Request, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if not db_user or not verify_password(user.password, db_user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    request.session["user_id"] = db_user.id
    return {"message": "Login successful"}

@app.post("/api/logout")
async def logout(request: Request):
    request.session.pop("user_id", None)
    return {"message": "Logout successful"}

@app.get("/api/me")
async def get_current_user_info(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return {"username": user.username, "id": user.id}


# Dependency to get current user
def get_current_user(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

@app.get("/api/me")
async def get_current_user_info(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return {"username": user.username, "id": user.id}


# Dependency to get current user
def get_current_user(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


# -----------------------------
# Expense API Endpoints
# -----------------------------
@app.post("/api/expenses", response_model=ExpenseResponse)
async def create_expense(expense: ExpenseCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db_expense = Expense(
        amount=expense.amount,
        category=expense.category,
        date=expense.date,
        note=expense.note,
        user_id=current_user.id
    )
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense

@app.get("/api/expenses")
async def get_expenses(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    expenses = db.query(Expense).filter(Expense.user_id == current_user.id).all()
    return expenses

@app.delete("/api/expenses/{expense_id}")
async def delete_expense(expense_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    expense = db.query(Expense).filter(Expense.id == expense_id, Expense.user_id == current_user.id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(expense)
    db.commit()
    return {"message": "Expense deleted"}


# -----------------------------
# Goal API Endpoints
# -----------------------------
@app.post("/api/goals", response_model=GoalResponse)
async def create_goal(goal: GoalCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db_goal = Goal(
        name=goal.name,
        target=goal.target,
        saved=goal.saved,
        category=goal.category,
        user_id=current_user.id
    )
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)
    return db_goal

@app.get("/api/goals")
async def get_goals(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    goals = db.query(Goal).filter(Goal.user_id == current_user.id).all()
    return goals

@app.put("/api/goals/{goal_id}")
async def update_goal(goal_id: int, goal_update: GoalUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    goal = db.query(Goal).filter(Goal.id == goal_id, Goal.user_id == current_user.id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    goal.saved = goal_update.saved
    db.commit()
    db.refresh(goal)
    return goal

@app.delete("/api/goals/{goal_id}")
async def delete_goal(goal_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    goal = db.query(Goal).filter(Goal.id == goal_id, Goal.user_id == current_user.id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    db.delete(goal)
    db.commit()
    return {"message": "Goal deleted"}
if not os.path.exists("static"):
    os.makedirs("static")


# -----------------------------
# Mount static files
# -----------------------------
app.mount("/static", StaticFiles(directory="static"), name="static")


# -----------------------------
# Frontend Routes
# -----------------------------
@app.get("/")
async def root():
    return FileResponse("static/landing.html")


@app.get("/login")
async def login_ui():
    return FileResponse("static/login.html")


@app.get("/chat")
async def chat_ui():
    return FileResponse("static/index.html")


@app.get("/dashboard")
async def dashboard_ui():
    return FileResponse("static/dashboard.html")


@app.get("/expenses")
async def expenses_ui():
    return FileResponse("static/expenses.html")


@app.get("/interest")
async def interest_ui():
    return FileResponse("static/interest.html")


@app.get("/savings")
async def savings_ui():
    return FileResponse("static/savings.html")


@app.get("/goals")
async def goals_ui():
    return FileResponse("static/goals.html")


@app.get("/analytics")
async def analytics_ui():
    return FileResponse("static/analytics.html")


@app.get("/settings")
async def settings_ui():
    return FileResponse("static/settings.html")


@app.get("/logout")
async def logout_ui():
    return FileResponse("static/login.html")


# -----------------------------
# Run Server
# -----------------------------
if __name__ == "__main__":

    print("Starting AI Financial Chatbot Server...")

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False
    )
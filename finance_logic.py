import re
import random

def calculate_compound_interest(principal: float, rate: float, time: float, times_compounded: int = 12) -> float:
    """Calculates compound interest and returns the final amount."""
    amount = principal * ((1 + (rate / (100 * times_compounded))) ** (times_compounded * time))
    return round(amount, 2)

def generate_savings_plan(goal_amount: float, months: int) -> dict:
    """Generates a simple monthly savings plan."""
    if months <= 0:
        return {"error": "Months must be greater than zero."}
    
    monthly_savings = goal_amount / months
    return {
        "goal": goal_amount,
        "months": months,
        "monthly_savings_needed": round(monthly_savings, 2),
        "advice": f"To reach your goal of ₹{goal_amount} in {months} months, you need to save ₹{round(monthly_savings, 2)} every month."
    }

def process_financial_query(query: str) -> dict:
    """A logic router that checks if a user is asking for specific financial calculations."""
    query_lower = query.lower()
    
    # 1. Interest Calculation Logic
    if "interest" in query_lower and "calculate" in query_lower:
        # Try to find exactly 3 numbers in the query (Principal, Rate, Time)
        numbers = re.findall(r"[-+]?\d*\.\d+|\d+", query)
        if len(numbers) >= 3:
            p = float(numbers[0])
            r = float(numbers[1])
            t = float(numbers[2])
            final_amount = calculate_compound_interest(p, r, t)
            interest_earned = round(final_amount - p, 2)
            
            return {
                "handled": True, 
                "reply": f"<b>Calculation Complete!</b><br><br>If you invest <b>₹{p}</b> at an annual rate of <b>{r}%</b> for <b>{t} years</b>:<br><br>• Total Final Amount: <b>₹{final_amount}</b><br>• Total Interest Earned: <b>₹{interest_earned}</b>"
            }
        else:
            return {
                "handled": True, 
                "reply": "It looks like you want to calculate interest! To do this instantly, please provide the numbers in this format: <br><br><i>'Calculate interest for ₹1000 at 5% for 2 years'</i>."
            }
    
    # 2. Savings Plan Logic
    elif "save" in query_lower and "month" in query_lower:
        numbers = re.findall(r"[-+]?\d*\.\d+|\d+", query)
        if len(numbers) >= 2:
            goal = float(numbers[0])
            months = int(float(numbers[1]))
            plan = generate_savings_plan(goal, months)
            
            return {
                "handled": True,
                "reply": f"<b>Savings Plan Generated!</b><br><br>{plan['advice']}"
            }
        else:
            return {"handled": True, "reply": "I can help you build a savings plan! Let me know your Goal Amount and the Number of Months, like this: <br><br><i>'I want to save ₹5000 in 12 months'</i>"}
            
    # 3. Expense Detection Logic
    elif "spent" in query_lower or "paid" in query_lower or "bought" in query_lower:
        numbers = re.findall(r"[-+]?\d*\.\d+|\d+", query)
        if len(numbers) >= 1:
            amount = float(numbers[0])
            category = detect_expense(query_lower)
            return {
                "handled": True,
                "reply": f"<b>Expense Detected!</b><br><br>• Amount: <b>₹{amount}</b><br>• Category: <b>{category}</b><br><br><i>Go to the <a href='/expenses'>Expense Tracker</a> to officially log this!</i>"
            }
        
    return {"handled": True, "reply": get_finance_response(query)}

def detect_expense(text):
    text = text.lower()
    category = "Other"
    
    if "restaurant" in text or "food" in text or "swiggy" in text or "zomato" in text:
        category = "Food"
    elif "uber" in text or "ola" in text or "bus" in text or "train" in text or "flight" in text:
        category = "Transport"
    elif "shopping" in text or "amazon" in text or "flipkart" in text or "mall" in text or "shoes" in text:
        category = "Shopping"
    elif "bill" in text or "recharge" in text or "electricity" in text or "wifi" in text:
        category = "Bills"
    elif "movie" in text or "netflix" in text or "game" in text or "cinema" in text:
        category = "Entertainment"
        
    return category

def get_finance_response(message):
    msg = message.lower()

    # greetings
    if "hello" in msg or "hi" in msg:
        return "Hello! I am your AI Finance Assistant. Ask me about savings, loans, banking, or budgeting."

    # saving money
    elif "save" in msg or "saving" in msg:
        tips = [
            "Use the 50-30-20 rule: 50% needs, 30% wants, 20% savings.",
            "Track your monthly expenses to identify unnecessary spending.",
            "Automate your savings by transferring money to a savings account every month.",
            "Avoid impulse buying and create a shopping budget."
        ]
        return random.choice(tips)

    # banking
    elif "bank" in msg or "account" in msg:
        return "Choose a bank with low fees and good interest rates. Maintain an emergency fund of at least 3–6 months of expenses."

    # loan advice
    elif "loan" in msg:
        tips = [
            "Before taking a loan, check the interest rate and EMI affordability.",
            "Avoid taking loans for unnecessary expenses.",
            "Compare loan interest rates from different banks.",
            "Make sure your EMI does not exceed 40% of your monthly income."
        ]
        return random.choice(tips)

    # interest
    elif "interest" in msg:
        return "Interest is the cost of borrowing money. It is calculated using the formula: Interest = (Principal × Rate × Time) / 100."

    # credit card
    elif "credit card" in msg:
        return "Pay your credit card bill on time to avoid high interest and maintain a good credit score."

    # investment
    elif "invest" in msg or "investment" in msg:
        tips = [
            "Diversify your investments across stocks, mutual funds, and fixed deposits.",
            "Invest regularly using SIP (Systematic Investment Plan).",
            "Start investing early to benefit from compound interest."
        ]
        return random.choice(tips)

    # budgeting
    elif "budget" in msg:
        return "Create a monthly budget by listing income and expenses. Allocate money for savings first."

    # emergency fund
    elif "emergency" in msg:
        return "Maintain an emergency fund covering at least 3–6 months of living expenses."

    # default response
    else:
        return "I can help with savings tips, loans, banking, investments, and budgeting. Try asking something about finance!"

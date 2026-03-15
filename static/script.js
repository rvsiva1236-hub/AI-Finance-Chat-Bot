document.addEventListener("DOMContentLoaded", () => {

    /* =========================
       SIDEBAR MENU
    ==========================*/

    const hamburgerBtn = document.getElementById("hamburger-btn");
    const closeSidebarBtn = document.getElementById("close-sidebar");
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("sidebar-overlay");

    function openSidebar() {
        sidebar?.classList.add("active");
        overlay?.classList.add("active");
    }

    function closeSidebar() {
        sidebar?.classList.remove("active");
        overlay?.classList.remove("active");
    }

    hamburgerBtn?.addEventListener("click", openSidebar);
    closeSidebarBtn?.addEventListener("click", closeSidebar);
    overlay?.addEventListener("click", closeSidebar);


    /* =========================
       CHATBOT
    ==========================*/

    const chatForm = document.getElementById("chat-form");
    const chatInput = document.getElementById("chat-input");
    const chatBox = document.getElementById("chat-box");

    if (chatForm) {

        chatForm.addEventListener("submit", async (e) => {

            e.preventDefault();

            const message = chatInput.value.trim();
            if (!message) return;

            appendMessage("user", message);
            chatInput.value = "";

            try {

                const response = await fetch("/api/chat", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ message })
                });

                const data = await response.json();
                appendMessage("bot", data.reply || "Sorry, I couldn't respond.");

            } catch (err) {
                appendMessage("bot", "Server connection error.");
            }

        });

    }

    function appendMessage(sender, text) {

        if (!chatBox) return;

        const div = document.createElement("div");
        div.className = `message ${sender}`;

        div.innerHTML = `
        <div class="msg-icon">
        <ion-icon name="${sender === "bot" ? "robot-outline" : "person-outline"}"></ion-icon>
        </div>
        <div class="msg-bubble">${text}</div>
        `;

        chatBox.appendChild(div);
        chatBox.scrollTop = chatBox.scrollHeight;

    }


    /* =========================
       INTEREST CALCULATOR
    ==========================*/

    const calcInterestBtn = document.getElementById("calc-interest-btn");

    calcInterestBtn?.addEventListener("click", () => {

        const p = parseFloat(document.getElementById("int-p").value);
        const r = parseFloat(document.getElementById("int-r").value);
        const t = parseFloat(document.getElementById("int-t").value);

        const result = document.getElementById("interest-result");

        if (isNaN(p) || isNaN(r) || isNaN(t)) {
            alert("Enter valid numbers");
            return;
        }

        const interest = (p * r * t) / 100;
        const total = p + interest;

        result.style.display = "block";
        result.innerHTML = `
        <h4>Result</h4>
        Interest: ₹${interest.toFixed(2)} <br>
        Total Amount: ₹${total.toFixed(2)}
        `;

    });


    /* =========================
       SAVINGS CALCULATOR
    ==========================*/

    const calcSavingsBtn = document.getElementById("calc-savings-btn");

    calcSavingsBtn?.addEventListener("click", () => {

        const income = parseFloat(document.getElementById("save-income").value);
        const expense = parseFloat(document.getElementById("save-expense").value);

        const result = document.getElementById("savings-result");

        if (isNaN(income) || isNaN(expense)) {
            alert("Enter valid numbers");
            return;
        }

        const savings = income - expense;

        result.style.display = "block";
        result.innerHTML = `
        <h4>Savings</h4>
        Monthly Savings: ₹${savings.toFixed(2)}
        `;

    });

    // Load data from database
    if (document.getElementById("expenseTable")) {
        loadExpenses();
    }
    if (document.getElementById("goals-list")) {
        loadGoals();
    }

});


/* =========================
   EXPENSE TRACKER
==========================*/

let expenses = []
let budget = 10000

async function addExpense() {

    let amount = document.getElementById("expense-amount").value
    let category = document.getElementById("expense-category").value
    let date = document.getElementById("expense-date").value
    let note = document.getElementById("expense-note").value

    if (amount == "" || date == "") {
        alert("Enter amount and date")
        return
    }

    let expense = {
        amount: parseFloat(amount),
        category,
        date,
        note
    }

    try {
        const response = await fetch("/api/expenses", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(expense)
        })

        if (response.ok) {
            await loadExpenses()
            document.getElementById("expense-amount").value = ""
            document.getElementById("expense-note").value = ""
        } else {
            alert("Error adding expense")
        }
    } catch (error) {
        console.error("Error:", error)
        alert("Error adding expense")
    }
}

async function loadExpenses() {
    try {
        const response = await fetch("/api/expenses")
        if (response.ok) {
            expenses = await response.json()
            renderExpenses()
            updateBudget()
            updateChart()
        }
    } catch (error) {
        console.error("Error loading expenses:", error)
    }
}

function renderExpenses() {

    const table = document.getElementById("expenseTable")
    table.innerHTML = ""

    expenses.forEach((e) => {

        let row = `
        <tr>
        <td>${e.date}</td>
        <td>${e.category}</td>
        <td>${e.note}</td>
        <td>₹${e.amount}</td>
        <td><button onclick="deleteExpense(${e.id})">Delete</button></td>
        </tr>
        `

        table.innerHTML += row

    })
}

async function deleteExpense(id) {
    try {
        const response = await fetch(`/api/expenses/${id}`, {
            method: "DELETE"
        })
        if (response.ok) {
            await loadExpenses()
        } else {
            alert("Error deleting expense")
        }
    } catch (error) {
        console.error("Error:", error)
        alert("Error deleting expense")
    }
}

function updateBudget() {

    let spent = expenses.reduce((t, e) => t + e.amount, 0)

    document.getElementById("spent").innerText = spent

    let percent = Math.min((spent / budget) * 100, 100)

    document.getElementById("progress").style.width = percent + "%"

    document.getElementById("budget-percentage").innerText = percent.toFixed(0) + "%"

    document.getElementById("budget-text").innerText =
        `₹${spent} spent out of ₹${budget}`

}

let pieChart

window.onload = function () {

    const pieCtx = document.getElementById("categoryPieChart")

    if (pieCtx) {

        pieChart = new Chart(pieCtx, {
            type: "pie",
            data: {
                labels: ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Other"],
                datasets: [{
                    data: [0, 0, 0, 0, 0, 0],
                    backgroundColor: ["#ef4444", "#3b82f6", "#10b981", "#f59e0b", "#8b5cf6", "#6b7280"]
                }]
            }
        })

    }

}

function updateChart() {

    if (!pieChart) return

    let totals = {
        Food: 0,
        Transport: 0,
        Shopping: 0,
        Bills: 0,
        Entertainment: 0,
        Other: 0
    }

    expenses.forEach(e => {
        totals[e.category] += e.amount
    })

    pieChart.data.datasets[0].data = [
        totals.Food,
        totals.Transport,
        totals.Shopping,
        totals.Bills,
        totals.Entertainment,
        totals.Other
    ]

    pieChart.update()

}


/* =========================
   FINANCIAL GOALS
==========================*/

let goals = []

async function addGoal() {

    let name = document.getElementById("goal-name").value
    let target = document.getElementById("goal-target").value
    let saved = document.getElementById("goal-saved").value
    let category = document.getElementById("goal-category").value

    if (name == "" || target == "") {
        alert("Enter goal name and target")
        return
    }

    let goal = {
        name,
        target: parseFloat(target),
        saved: parseFloat(saved) || 0,
        category
    }

    try {
        const response = await fetch("/api/goals", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(goal)
        })

        if (response.ok) {
            await loadGoals()
            document.getElementById("goal-name").value = ""
            document.getElementById("goal-target").value = ""
            document.getElementById("goal-saved").value = ""
        } else {
            alert("Error adding goal")
        }
    } catch (error) {
        console.error("Error:", error)
        alert("Error adding goal")
    }
}

async function loadGoals() {
    try {
        const response = await fetch("/api/goals")
        if (response.ok) {
            goals = await response.json()
            renderGoals()
        }
    } catch (error) {
        console.error("Error loading goals:", error)
    }
}

function renderGoals() {

    let container = document.getElementById("goals-list")

    container.innerHTML = ""

    goals.forEach((g) => {

        let percent = Math.min((g.saved / g.target) * 100, 100)

        let card = `

<div class="goal-card">

<h3>${g.name}</h3>

<p>Category: ${g.category}</p>

<p>Target ₹${g.target}</p>

<p>Saved ₹${g.saved}</p>

<div class="progress">
<div class="progress-bar" style="width:${percent}%"></div>
</div>

<button onclick="addMoney(${g.id})">Add Money</button>

<button onclick="deleteGoal(${g.id})">Delete</button>

</div>

`

        container.innerHTML += card

    })

}

async function addMoney(id) {

    let amount = prompt("Enter amount")

    if (!amount) return

    // Find the goal and update saved amount
    const goal = goals.find(g => g.id === id)
    if (!goal) return

    const newSaved = goal.saved + parseFloat(amount)

    try {
        const response = await fetch(`/api/goals/${id}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ saved: newSaved })
        })

        if (response.ok) {
            await loadGoals()
        } else {
            alert("Error updating goal")
        }
    } catch (error) {
        console.error("Error:", error)
        alert("Error updating goal")
    }
}

async function deleteGoal(id) {
    try {
        const response = await fetch(`/api/goals/${id}`, {
            method: "DELETE"
        })
        if (response.ok) {
            await loadGoals()
        } else {
            alert("Error deleting goal")
        }
    } catch (error) {
        console.error("Error:", error)
        alert("Error deleting goal")
    }
}
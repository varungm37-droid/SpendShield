"""Core backend service layer for SpendShield."""

from datetime import date
import sqlite3
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd

from database.db import create_tables, get_connection
from modules.auth import register_user, login_user
from modules.session import initialize_session, start_session, logout_user
from modules.transactions import add_transaction, get_transactions, delete_transaction
from modules.budgets import set_budget, get_budgets, delete_budget, get_budget_summary
from modules.goals import (
    create_goals_table,
    create_goal,
    get_goal_progress,
    update_saved_amount,
    delete_goal,
)
from modules.analytics import (
    get_financial_summary,
    get_category_expenses,
    get_monthly_financial_analysis,
    get_highest_spending_category,
    get_financial_health_insights,
    get_average_monthly_expenses,
)
from modules.risk_engine import calculate_financial_health
from modules.anomaly_detector import detect_spending_anomalies
from modules.cashflow import predict_monthly_expenses
from modules.recommendations import generate_recommendations
from modules.reports import create_csv_report, create_pdf_report


class SpendShieldBackend:
    """Unified backend facade supporting both Streamlit UI calls and REST API routes."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        self.db_path = db_path

    def initialize(self, session_state: Optional[Dict[str, Any]] = None) -> None:
        create_tables()
        create_goals_table()
        if session_state is not None:
            initialize_session(session_state)

    def health_check(self) -> Dict[str, Any]:
        try:
            conn = get_connection()
            conn.execute("SELECT 1")
            conn.close()
            db_ok = True
        except sqlite3.Error:
            db_ok = False
        return {"status": "ok" if db_ok else "degraded", "database": db_ok}

    def register(self, username: str, email: str, password: str) -> Tuple[bool, str]:
        return register_user(username, email, password)

    def login(self, username: str, password: str) -> Tuple[bool, Any]:
        return login_user(username, password)

    def start_session(self, session_state: Dict[str, Any], user: Dict[str, Any]) -> None:
        start_session(session_state, user)

    def logout(self, session_state: Dict[str, Any]) -> None:
        logout_user(session_state)

    def create_transaction(
        self,
        user_id: int,
        amount: float,
        tx_type: str,
        category: str,
        description: str,
        tx_date: str,
    ) -> Tuple[bool, str]:
        return add_transaction(user_id, amount, tx_type, category, description, tx_date)

    def list_transactions(self, user_id: int) -> List[Dict[str, Any]]:
        return get_transactions(user_id) or []

    def remove_transaction(self, transaction_id: int, user_id: int) -> Tuple[bool, str]:
        return delete_transaction(transaction_id, user_id)

    def import_transactions_csv(self, uploaded_file: Any, user_id: int) -> Tuple[int, List[str]]:
        try:
            raw_df = pd.read_csv(uploaded_file)
        except Exception as exc:
            return 0, [f"Could not read CSV file: {exc}"]

        if raw_df.empty:
            return 0, ["Uploaded CSV file contains no rows."]

        df = raw_df.copy()
        df.columns = [str(col).strip().lower() for col in df.columns]

        required_cols = {"type", "amount", "category", "date"}
        missing = sorted(required_cols - set(df.columns))
        if missing:
            return 0, [f"Missing required column(s): {', '.join(missing)}"]

        imported = 0
        errors: List[str] = []

        for idx, row in df.iterrows():
            row_num = idx + 2
            tx_type = str(row.get("type", "")).strip().lower()
            tx_cat = str(row.get("category", "")).strip()
            tx_desc = "" if pd.isna(row.get("description")) else str(row.get("description")).strip()

            if tx_type not in {"income", "expense"}:
                errors.append(f"Row {row_num}: 'type' must be 'income' or 'expense'.")
                continue
            if not tx_cat:
                errors.append(f"Row {row_num}: 'category' cannot be empty.")
                continue

            try:
                amount = float(row.get("amount"))
                if pd.isna(amount) or amount <= 0:
                    errors.append(f"Row {row_num}: 'amount' must be greater than 0.")
                    continue
            except (TypeError, ValueError):
                errors.append(f"Row {row_num}: invalid 'amount' value.")
                continue

            parsed_date = pd.to_datetime(row.get("date"), errors="coerce")
            if pd.isna(parsed_date):
                errors.append(f"Row {row_num}: invalid 'date' format.")
                continue

            ok, msg = add_transaction(
                user_id,
                amount,
                tx_type,
                tx_cat,
                tx_desc,
                parsed_date.strftime("%Y-%m-%d"),
            )
            if ok:
                imported += 1
            else:
                errors.append(f"Row {row_num}: {msg}")

        return imported, errors

    def save_budget(self, user_id: int, category: str, amount: float, month: str) -> bool:
        return bool(set_budget(user_id, category, amount, month))

    def list_budgets(self, user_id: int, month: str) -> pd.DataFrame:
        return get_budgets(user_id, month)

    def remove_budget(self, user_id: int, budget_id: int) -> bool:
        return bool(delete_budget(user_id, budget_id))

    def budget_summary(self, user_id: int, month: str) -> Dict[str, Any]:
        return get_budget_summary(user_id, month) or {}

    def add_goal(
        self,
        user_id: int,
        goal_name: str,
        target_amount: float,
        target_date: Any,
        current_amount: float = 0.0,
    ) -> Any:
        return create_goal(user_id, goal_name, target_amount, target_date, current_amount=current_amount)

    def list_goal_progress(self, user_id: int) -> List[Dict[str, Any]]:
        return get_goal_progress(user_id) or []

    def set_goal_saved(self, goal_id: int, user_id: int, amount: float) -> bool:
        return bool(update_saved_amount(goal_id, user_id, amount))

    def remove_goal(self, goal_id: int, user_id: int) -> bool:
        return bool(delete_goal(goal_id, user_id))

    @staticmethod
    def compute_burn_and_runway(
        balance_val: float,
        avg_monthly_exp: Optional[float],
        total_exp: float,
    ) -> Tuple[float, Optional[float]]:
        burn = float(avg_monthly_exp or 0)
        if burn <= 0:
            burn = float(total_exp or 0)
        bal = float(balance_val or 0)
        if burn > 0 and bal > 0:
            return burn, bal / burn
        if burn > 0 and bal <= 0:
            return burn, 0.0
        return burn, None

    def dashboard_snapshot(self, user_id: int, period_label: str) -> Dict[str, Any]:
        summary = get_financial_summary(user_id) or {}
        transactions = self.list_transactions(user_id)
        current_month = date.today().strftime("%Y-%m")

        month_choices = ["This Month", "All Time"]
        if transactions:
            tx_all_df = pd.DataFrame(transactions)
            if "date" in tx_all_df.columns:
                seen = sorted(
                    {str(d)[:7] for d in tx_all_df["date"].dropna() if len(str(d)) >= 7},
                    reverse=True,
                )
                for m_str in seen:
                    if m_str != current_month and m_str not in month_choices:
                        month_choices.append(m_str)

        target_ym = (
            current_month
            if period_label == "This Month"
            else (None if period_label == "All Time" else period_label)
        )

        filtered_tx = transactions
        donut_categories = get_category_expenses(user_id)

        if target_ym and transactions:
            tx_df = pd.DataFrame(transactions)
            if "date" in tx_df.columns:
                tx_df["_ym"] = tx_df["date"].astype(str).str.slice(0, 7)
                m_df = tx_df[tx_df["_ym"] == target_ym]
                if not m_df.empty and {"type", "amount"}.issubset(m_df.columns):
                    filtered_tx = m_df.drop(columns=["_ym"]).to_dict("records")
                    inc_val = float(m_df[m_df["type"].str.lower() == "income"]["amount"].sum())
                    exp_val = float(m_df[m_df["type"].str.lower() == "expense"]["amount"].sum())
                    sav_val = inc_val - exp_val
                    exp_only = m_df[m_df["type"].str.lower() == "expense"]
                    if not exp_only.empty and "category" in exp_only.columns:
                        donut_categories = (
                            exp_only.groupby("category", as_index=False)["amount"]
                            .sum()
                            .rename(columns={"amount": "total"})
                        )
                    else:
                        donut_categories = pd.DataFrame(columns=["category", "total"])
                else:
                    filtered_tx = []
                    inc_val = exp_val = sav_val = 0.0
                    donut_categories = pd.DataFrame(columns=["category", "total"])
            else:
                inc_val = float(summary.get("total_income", 0) or 0)
                exp_val = float(summary.get("total_expenses", 0) or 0)
                sav_val = float(summary.get("balance", inc_val - exp_val) or 0)
        else:
            inc_val = float(summary.get("total_income", 0) or 0)
            exp_val = float(summary.get("total_expenses", 0) or 0)
            sav_val = float(summary.get("balance", inc_val - exp_val) or 0)

        budget_month = target_ym or current_month
        return {
            "month_choices": month_choices,
            "current_month": current_month,
            "filtered_tx": filtered_tx,
            "inc_val": inc_val,
            "exp_val": exp_val,
            "sav_val": sav_val,
            "donut_categories": donut_categories,
            "budget_df": self.list_budgets(user_id, budget_month),
            "monthly_analysis": get_monthly_financial_analysis(user_id),
            "health": calculate_financial_health(user_id) or {},
            "goals_list": self.list_goal_progress(user_id),
        }

    def analytics_bundle(self, user_id: int) -> Dict[str, Any]:
        summary = get_financial_summary(user_id) or {}
        avg_exp = get_average_monthly_expenses(user_id)
        tot_inc = float(summary.get("total_income", 0) or 0)
        tot_exp = float(summary.get("total_expenses", 0) or 0)
        net_bal = float(summary.get("balance", tot_inc - tot_exp) or 0)
        burn_val, runway_mo = self.compute_burn_and_runway(net_bal, avg_exp, tot_exp)
        return {
            "summary": summary,
            "categories": get_category_expenses(user_id),
            "monthly_analysis": get_monthly_financial_analysis(user_id),
            "highest_category": get_highest_spending_category(user_id),
            "insights": get_financial_health_insights(user_id) or [],
            "burn_rate": burn_val,
            "runway_months": runway_mo,
        }

    def risk_report(self, user_id: int) -> Dict[str, Any]:
        return calculate_financial_health(user_id) or {}

    def anomalies(self, user_id: int) -> Any:
        return detect_spending_anomalies(user_id)

    def forecast(self, user_id: int) -> Any:
        return predict_monthly_expenses(user_id)

    def recommendations(self, user_id: int) -> List[str]:
        return generate_recommendations(user_id) or []

    def export_csv(self, user_id: int) -> bytes:
        tx = self.list_transactions(user_id)
        data = create_csv_report(tx)
        if data is None:
            return b""
        return data.encode("utf-8") if isinstance(data, str) else data

    def export_pdf(self, user_id: int) -> bytes:
        summary = get_financial_summary(user_id) or {}
        tx = self.list_transactions(user_id)
        monthly = get_monthly_financial_analysis(user_id)
        categories = get_category_expenses(user_id)
        data = create_pdf_report(
            transactions=tx,
            summary=summary,
            monthly_data=monthly,
            category_data=categories,
        )
        if data is None:
            return b""
        return data.encode("latin-1") if isinstance(data, str) else data


def create_backend_app():
    """Optional FastAPI app so the backend can run as a standalone HTTP service."""
    from fastapi import FastAPI, HTTPException, UploadFile, File, Form
    from fastapi.responses import Response
    from .models import (
        BudgetSetRequest,
        GoalCreateRequest,
        GoalUpdateRequest,
        LoginRequest,
        RegisterRequest,
        TransactionCreateRequest,
    )

    api = FastAPI(title="SpendShield Backend API", version="1.0.0")
    svc = SpendShieldBackend()
    svc.initialize()

    @api.get("/health")
    def health():
        return svc.health_check()

    @api.post("/auth/register")
    def register(req: RegisterRequest):
        ok, msg = svc.register(req.username, req.email, req.password)
        if not ok:
            raise HTTPException(status_code=400, detail=msg)
        return {"ok": True, "message": msg}

    @api.post("/auth/login")
    def login(req: LoginRequest):
        ok, result = svc.login(req.username, req.password)
        if not ok:
            raise HTTPException(status_code=401, detail=result)
        return {"ok": True, "user": result}

    @api.get("/transactions/{user_id}")
    def get_tx(user_id: int):
        return {"transactions": svc.list_transactions(user_id)}

    @api.post("/transactions")
    def post_tx(req: TransactionCreateRequest):
        ok, msg = svc.create_transaction(
            req.user_id, req.amount, req.type, req.category, req.description, req.date
        )
        if not ok:
            raise HTTPException(status_code=400, detail=msg)
        return {"ok": True, "message": msg}

    @api.delete("/transactions/{user_id}/{transaction_id}")
    def del_tx(user_id: int, transaction_id: int):
        ok, msg = svc.remove_transaction(transaction_id, user_id)
        if not ok:
            raise HTTPException(status_code=400, detail=msg)
        return {"ok": True, "message": msg}

    @api.post("/transactions/import-csv")
    async def import_csv(user_id: int = Form(...), file: UploadFile = File(...)):
        count, errors = svc.import_transactions_csv(file.file, user_id)
        return {"imported": count, "errors": errors}

    @api.get("/budgets/{user_id}/{month}")
    def get_b(user_id: int, month: str):
        df = svc.list_budgets(user_id, month)
        rows = df.to_dict("records") if df is not None and not df.empty else []
        return {"budgets": rows, "summary": svc.budget_summary(user_id, month)}

    @api.post("/budgets")
    def set_b(req: BudgetSetRequest):
        ok = svc.save_budget(req.user_id, req.category, req.amount, req.month)
        if not ok:
            raise HTTPException(status_code=400, detail="Unable to save budget")
        return {"ok": True}

    @api.delete("/budgets/{user_id}/{budget_id}")
    def del_b(user_id: int, budget_id: int):
        ok = svc.remove_budget(user_id, budget_id)
        if not ok:
            raise HTTPException(status_code=400, detail="Unable to delete budget")
        return {"ok": True}

    @api.get("/goals/{user_id}")
    def get_g(user_id: int):
        return {"goals": svc.list_goal_progress(user_id)}

    @api.post("/goals")
    def create_g(req: GoalCreateRequest):
        try:
            goal = svc.add_goal(
                req.user_id, req.goal_name, req.target_amount, req.target_date, req.current_amount
            )
            return {"ok": True, "goal": goal}
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @api.patch("/goals/{goal_id}")
    def patch_g(goal_id: int, req: GoalUpdateRequest):
        ok = svc.set_goal_saved(goal_id, req.user_id, req.current_amount)
        if not ok:
            raise HTTPException(status_code=400, detail="Unable to update goal")
        return {"ok": True}

    @api.delete("/goals/{user_id}/{goal_id}")
    def del_g(user_id: int, goal_id: int):
        ok = svc.remove_goal(goal_id, user_id)
        if not ok:
            raise HTTPException(status_code=400, detail="Unable to delete goal")
        return {"ok": True}

    @api.get("/analytics/{user_id}")
    def analytics(user_id: int):
        bundle = svc.analytics_bundle(user_id)
        for key in ("categories", "monthly_analysis"):
            val = bundle.get(key)
            bundle[key] = val.to_dict("records") if val is not None and not val.empty else []
        return bundle

    @api.get("/intelligence/{user_id}")
    def intelligence(user_id: int):
        anom = svc.anomalies(user_id)
        anom_rows = anom.to_dict("records") if isinstance(anom, pd.DataFrame) else (anom or [])
        return {
            "risk": svc.risk_report(user_id),
            "anomalies": anom_rows,
            "forecast": svc.forecast(user_id),
            "recommendations": svc.recommendations(user_id),
        }

    @api.get("/reports/{user_id}/csv")
    def report_csv(user_id: int):
        return Response(
            content=svc.export_csv(user_id),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=spendshield_{user_id}.csv"},
        )

    @api.get("/reports/{user_id}/pdf")
    def report_pdf(user_id: int):
        return Response(
            content=svc.export_pdf(user_id),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=spendshield_{user_id}.pdf"},
        )

    return api

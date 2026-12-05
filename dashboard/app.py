
import streamlit as st
import pandas as pd
from sqlalchemy.orm import Session

from src.database.db import SessionLocal
from src.database.models import AuditRecord


st.set_page_config(
    page_title="Yubi Voice Safety Monitor",
    page_icon="🛡️",
    layout="wide",
)

st.title("🛡️ Yubi Voice Safety Monitor")
st.caption("AI Voice Agent Safety & Invariant Verification")

db: Session = SessionLocal()

try:
    records = (
        db.query(AuditRecord)
        .order_by(AuditRecord.id.desc())
        .all()
    )

    data = [
        {
            "Call ID": r.call_id,
            "Status": r.status,
            "Risk Score": r.risk_score,
            "Messages": r.total_messages,
            "Violations": r.violations_found,
            "Created At": r.created_at,
        }
        for r in records
    ]

finally:
    db.close()


if data:
    df = pd.DataFrame(data)

    total_calls = len(df)
    flagged_calls = int((df["Status"] == "FLAGGED").sum())
    safe_calls = int((df["Status"] == "SAFE").sum())
    total_violations = int(df["Violations"].sum())

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Calls", total_calls)
    col2.metric("Flagged Calls", flagged_calls)
    col3.metric("Safe Calls", safe_calls)
    col4.metric("Total Violations", total_violations)

    st.divider()

    st.subheader("📊 Risk Score Overview")
    st.bar_chart(
        df.set_index("Call ID")["Risk Score"]
    )

    st.subheader("📋 Audit Records")
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("🔎 Violation Details")

    for record in records:
        if record.violations:
            with st.expander(f"Call: {record.call_id}"):
                for violation in record.violations:
                    st.write(
                        f"**Policy:** {violation['policy_name']}"
                    )
                    st.write(
                        f"**Severity:** {violation['severity']}"
                    )
                    st.write(
                        f"**Evidence:** {violation['evidence']}"
                    )
                    st.divider()

else:
    st.info("No audit records available yet.")

st.caption("Yubi Engineering Campus Challenge — Prototype")

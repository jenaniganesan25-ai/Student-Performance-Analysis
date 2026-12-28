import streamlit as st
import pandas as pd  
import matplotlib.pyplot as plt

st.set_page_config(page_title="Student Success Predictor", page_icon="🎓", layout="wide")

st.title("🎓 Student Success Predictor")
st.caption("Student Performance Analysis Dashboard")

# Upload Dataset
file = st.file_uploader("Upload Student Dataset", type=["csv", "xlsx"])

if file is None:
    st.info("Please upload a CSV or Excel file.")
    st.stop()

df = pd.read_excel(file) if file.name.lower().endswith(".xlsx") else pd.read_csv(file)

# Data Validation
required = ["student_id", "name", "attendance", "internal_marks", "assignment_score"]

if not all(col in df.columns for col in required):
    st.error("Required columns are missing.")
    st.stop()

for col in required[2:]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=required[2:]).copy()

if df.empty:
    st.error("No valid student records found.")
    st.stop()

# Risk Calculation
df["risk_score"] = (
    (df["attendance"] < 75) * 40
    + (df["internal_marks"] < 50) * 35
    + (df["assignment_score"] < 60) * 25
)

df["risk_level"] = df["risk_score"].apply(
    lambda x: "High Risk" if x >= 60
    else "Medium Risk" if x >= 30
    else "Low Risk"
)

# Improvement Suggestions
def suggestions(row):
    tips = []
    if row["attendance"] < 75:
        tips.append("Improve attendance")
    if row["internal_marks"] < 50:
        tips.append("Improve internal marks")
    if row["assignment_score"] < 60:
        tips.append("Complete assignments regularly")
    return "; ".join(tips) if tips else "Maintain performance"

df["recommendations"] = df.apply(suggestions, axis=1)

# Overall Summary
st.divider()
st.header(" Overall Student Summary")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Students", len(df))
c2.metric("High Risk", (df["risk_level"] == "High Risk").sum())
c3.metric("Medium Risk", (df["risk_level"] == "Medium Risk").sum())
c4.metric("Low Risk", (df["risk_level"] == "Low Risk").sum())

# Student Risk Distribution
st.divider()
st.header(" Student Risk Distribution")

risk = df["risk_level"].value_counts().reindex(
    ["High Risk", "Medium Risk", "Low Risk"], fill_value=0
)

fig, ax = plt.subplots(figsize=(10, 4))
bars = ax.bar(
    risk.index, risk.values,
    color=["#D9534F","#F0AD4E","#2E8B57"], width=0.55
)
ax.bar_label(bars, padding=5, fontweight="bold")
ax.set_ylabel("Number of Students")
ax.set_title("Risk Category Overview", fontweight="bold")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", linestyle="--", alpha=0.25)
ax.set_axisbelow(True)
fig.tight_layout()
st.pyplot(fig)
plt.close(fig)

# Attendance Analysis
st.divider()
st.header("Attendance Analysis")

fig, ax = plt.subplots(figsize=(10, 4))
ax.bar(range(1, len(df) + 1), df["attendance"],
       color="#168AAD", width=0.65)
ax.axhline(75, color="#D9534F", linestyle="--",
           linewidth=2, label="75% Attendance Target")
ax.set_xlabel("Student Number")
ax.set_ylabel("Attendance (%)")
ax.set_title("Student Attendance Performance", fontweight="bold")
ax.legend()
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", linestyle="--", alpha=0.25)
ax.set_axisbelow(True)
fig.tight_layout()
st.pyplot(fig)
plt.close(fig)

# Internal Marks Analysis
st.divider()
st.header("Internal Marks Analysis")

fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(range(1, len(df) + 1), df["internal_marks"],
        color="#6548A3", marker="o", markersize=5, linewidth=2.5)
ax.axhline(50, color="#D9534F", linestyle="--",
           linewidth=2, label="50 Marks Target")
ax.set_xlabel("Student Number")
ax.set_ylabel("Internal Marks")
ax.set_title("Student Internal Marks Performance", fontweight="bold")
ax.legend()
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", linestyle="--", alpha=0.25)
ax.set_axisbelow(True)
fig.tight_layout()
st.pyplot(fig)
plt.close(fig)

# Student Details
st.divider()
st.header(" Student Details")

category = st.selectbox(
    "Select Risk Category",
    ["All Students", "High Risk", "Medium Risk", "Low Risk"]
)

filtered = df if category == "All Students" else df[df["risk_level"] == category]
st.caption(f"Showing {len(filtered)} students")

columns = required + ["risk_score", "risk_level", "recommendations"]
st.dataframe(filtered[columns], use_container_width=True, hide_index=True)

# Individual Student Report
st.subheader("Individual Student Report")

if not filtered.empty:
    student_id = st.selectbox("Select Student ID", filtered["student_id"].tolist())
    student = filtered[filtered["student_id"] == student_id].iloc[0]

    st.write("Student Name:", student["name"])

    a, b, c = st.columns(3)
    a.metric("Attendance", f"{student['attendance']:.1f}%")
    b.metric("Internal Marks", student["internal_marks"])
    c.metric("Assessment Score", student["assignment_score"])

    st.write("Risk Category:", student["risk_level"])
    st.write("Risk Score:", f"{student['risk_score']}/100")
    st.info(student["recommendations"])

# Download Report
st.divider()

st.download_button(
    " Download Student Report",
    filtered[columns].to_csv(index=False).encode("utf-8"),
    "student_performance_report",
    "text/csv"
)

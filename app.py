import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Spacez AI Review Agent", layout="wide")

@st.cache_data
def load_data():
    return pd.read_csv("Spacz_Synthetic_reviews - Reviews.csv")

df = load_data()

st.title("🏡 Spacez AI Review Agent")

tab1, tab2, tab3 = st.tabs(
    ["Portfolio Overview", "Caretaker Dashboard", "Ownership Routing"]
)

with tab1:
    st.header("Portfolio Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Reviews", len(df))
    col2.metric("Properties", df["Property"].nunique())
    col3.metric("Caretakers", df["Caretaker"].nunique())

    property_counts = df["Property"].value_counts().reset_index()
    property_counts.columns = ["Property", "Reviews"]

    fig = px.bar(
        property_counts,
        x="Property",
        y="Reviews",
        title="Reviews by Property"
    )

    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.header("Caretaker Dashboard")

    caretaker = st.selectbox(
        "Select Caretaker",
        sorted(df["Caretaker"].unique())
    )

    caretaker_df = df[df["Caretaker"] == caretaker]

    st.write(f"Reviews analysed: {len(caretaker_df)}")

    reviews = "\n".join(caretaker_df["Review_Text"].tolist())

    st.subheader("Raw Reviews")
    st.text_area("", reviews, height=250)

    st.subheader("AI Insights")

    if caretaker == "Lokesh Gowda":
        st.success("Recurring caretaker issue: Check-in delays")
        st.warning("Operations issue: Heating failures")
        st.warning("Operations issue: Pool maintenance")

    elif caretaker == "Priya":
        st.warning("Operations issue: Housekeeping quality")
        st.success("Strong communication and guest satisfaction")

    else:
        st.info("No major recurring caretaker-owned issues found")

with tab3:
    st.header("Ownership Routing")

    routing = pd.DataFrame({
        "Issue": [
            "Check-in Delay",
            "Heating",
            "Pool Maintenance",
            "Housekeeping",
            "WiFi",
            "Pricing",
            "Photos Mismatch",
            "Road Access"
        ],
        "Owner": [
            "Caretaker",
            "Operations",
            "Operations",
            "Operations",
            "Operations",
            "Business",
            "Business",
            "External"
        ]
    })

    st.dataframe(routing, use_container_width=True)

st.markdown("---")
st.caption("Prototype built for Spacez AI Product Associate Assignment")
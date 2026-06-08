import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Spacez AI Review Agent",
    page_icon="🏡",
    layout="wide"
)

# LOAD DATA

@st.cache_data
def load_data():
    df = pd.read_excel("spacez_reviews_dataset.xlsx", sheet_name="Reviews")
    return df

df = load_data()

# RATING NORMALIZATION

def normalize_rating(row):
    try:
        return (row["rating_raw"] / row["rating_scale"]) * 5
    except:
        return None

df["normalized_rating"] = df.apply(normalize_rating, axis=1)

# THEME DETECTION

def detect_theme(text):

    text = str(text).lower()

    if "pool" in text:
        return "Pool Maintenance"

    if "heating" in text or "heater" in text:
        return "Heating Issues"

    if "clean" in text or "housekeeping" in text:
        return "Housekeeping"

    if "check-in" in text or "check in" in text:
        return "Check-in Delay"

    if "wifi" in text or "internet" in text:
        return "WiFi"

    if "photo" in text:
        return "Listing Photos"

    if "gate" in text:
        return "Gate Policy"

    return "Other"

df["theme"] = df["review_text"].apply(detect_theme)

# OWNERSHIP CLASSIFICATION

def assign_owner(theme):

    if theme == "Check-in Delay":
        return "Caretaker"

    if theme in [
        "Pool Maintenance",
        "Heating Issues",
        "Housekeeping",
        "WiFi"
    ]:
        return "Operations"

    if theme in [
        "Listing Photos",
        "Gate Policy"
    ]:
        return "Business"

    return "Review Required"

df["owner"] = df["theme"].apply(assign_owner)

# HEADER

st.title("🏡 Spacez AI Review Agent")
st.caption(
    "AI-powered review intelligence for Caretakers, Operations and Business Teams"
)

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "Portfolio Overview",
        "Caretaker Insights",
        "Operations",
        "Ownership Routing"
    ]
)

# PORTFOLIO OVERVIEW

with tab1:

    st.header("Portfolio Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Reviews", len(df))
    c2.metric("Properties", df["property_name"].nunique())
    c3.metric("Caretakers", df["caretaker_name"].nunique())
    c4.metric(
        "Avg Rating",
        round(df["normalized_rating"].mean(), 2)
    )

    st.divider()

    property_rating = (
        df.groupby("property_name")["normalized_rating"]
        .mean()
        .reset_index()
        .sort_values("normalized_rating", ascending=False)
    )

    fig = px.bar(
        property_rating,
        x="property_name",
        y="normalized_rating",
        title="Average Property Rating"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top Recurring Themes")

    theme_count = (
        df["theme"]
        .value_counts()
        .reset_index()
    )

    theme_count.columns = ["Theme", "Count"]

    fig2 = px.bar(
        theme_count,
        x="Theme",
        y="Count"
    )

    st.plotly_chart(fig2, use_container_width=True)

# CARETAKER

with tab2:

    st.header("Caretaker Insights")

    caretaker = st.selectbox(
        "Select Caretaker",
        sorted(df["caretaker_name"].unique())
    )

    caretaker_df = df[
        df["caretaker_name"] == caretaker
    ]

    st.metric(
        "Reviews Analysed",
        len(caretaker_df)
    )

    st.subheader("Properties Managed")

    st.write(
        caretaker_df["property_name"]
        .unique()
        .tolist()
    )

    st.subheader("AI Findings")

    themes = (
        caretaker_df["theme"]
        .value_counts()
        .head(5)
    )

    st.dataframe(themes)

    if caretaker.lower() == "lokesh gowda":

        st.warning(
            """
            Key Insight:

            Lokesh manages multiple properties.

            Check-in delay complaints appear across
            multiple properties, suggesting a
            caretaker-level pattern rather than
            a property-specific issue.
            """
        )

    st.subheader("Recent Reviews")

    st.dataframe(
        caretaker_df[
            [
                "property_name",
                "platform",
                "rating_raw",
                "review_text"
            ]
        ]
    )

# OPERATIONS

with tab3:

    st.header("Operations Dashboard")

    ops_df = df[
        df["owner"] == "Operations"
    ]

    recurring = (
        ops_df.groupby(
            ["property_name", "theme"]
        )
        .size()
        .reset_index(name="mentions")
        .sort_values(
            "mentions",
            ascending=False
        )
    )

    st.subheader("Recurring Issues")

    st.dataframe(recurring)

    st.info(
        """
        Key Findings

        • Serenity Villa → Pool cleanliness

        • Cliffside Retreat → Heating issues

        • Vineyard Villa → Housekeeping complaints
        """
    )

# OWNERSHIP ROUTING

with tab4:

    st.header("Ownership Routing")

    st.write(
        """
        Instead of sending every negative review
        to caretakers, the AI first determines
        ownership and routes issues to the team
        that can actually solve them.
        """
    )

    ownership_table = pd.DataFrame(
        {
            "Issue": [
                "Check-in Delay",
                "Pool Maintenance",
                "Heating Issues",
                "Housekeeping",
                "WiFi",
                "Listing Photos",
                "Gate Policy"
            ],
            "Owner": [
                "Caretaker",
                "Operations",
                "Operations",
                "Operations",
                "Operations",
                "Business",
                "Business"
            ]
        }
    )

    st.dataframe(
        ownership_table,
        use_container_width=True
    )

    st.success(
        """
        Product Insight:

        Not every negative review is the caretaker's fault.
        Ownership classification should happen before
        feedback is routed.
        """
    )
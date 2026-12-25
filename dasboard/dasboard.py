import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0, os.path.join(BASE_DIR, "src"))

from price_prediction import train_price_model
import json
import plotly.express as px
import streamlit as st
import pandas as pd
import os
import plotly.express as px
import streamlit as st
import pandas as pd
import os

# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Bihar Real Estate Intelligence",
    page_icon="🏠",
    layout="wide"
)

# ---------------------------------
# TITLE
# ---------------------------------

st.title("🏠 Bihar Real Estate Intelligence")
st.markdown("### Bihar Property Market Analysis Dashboard")

st.divider()


# ---------------------------------
# LOAD DATA FROM MYSQL DATABASE
# ---------------------------------

import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0, os.path.join(BASE_DIR, "src"))

from db_connection import get_connection


@st.cache_data
def load_districts():

    connection = get_connection()

    try:
        query = """
        SELECT district_id, district_name, state
        FROM districts
        ORDER BY district_name
        """

        df = pd.read_sql_query(query, connection)

        # Dashboard compatibility
        df["data_status"] = "Synthetic Demo Data"

        return df

    finally:
        connection.close()


@st.cache_data
def load_properties():

    connection = get_connection()

    try:
        query = """
        SELECT
            p.property_id,
            d.district_name,
            p.location,
            p.property_type,
            p.area_sqft,
            p.price,
            p.bedrooms
        FROM properties p
        INNER JOIN districts d
        ON p.district_id = d.district_id
        ORDER BY p.property_id
        """

        df = pd.read_sql_query(query, connection)

        return df

    finally:
        connection.close()


districts_df = load_districts()
properties_df = load_properties()



# ---------------------------------
# RENAME PROPERTY COLUMNS
# ---------------------------------

properties_df = properties_df.rename(columns={
    "district": "district_name",
    "price_inr": "price",
    "bhk": "bedrooms"
})

print("PROPERTY COLUMNS:", properties_df.columns.tolist())
# ---------------------------------

# ---------------------------------
# DATA CLEANING
# ---------------------------------

districts_df["district_name"] = (
    districts_df["district_name"].astype(str).str.strip()
)

if not properties_df.empty:
    properties_df["district_name"] = (
        properties_df["district_name"].astype(str).str.strip()
    )


# ---------------------------------
# ADVANCED SIDEBAR FILTERS
# ---------------------------------

st.sidebar.header("🔍 Property Filters")

district_list = ["All Districts"] + sorted(
    districts_df["district_name"].dropna().unique().tolist()
)

selected_district = st.sidebar.selectbox(
    "Select District",
    district_list
)

property_types = ["All Types"] + sorted(
    properties_df["property_type"].dropna().unique().tolist()
)

selected_type = st.sidebar.selectbox(
    "Property Type",
    property_types
)

min_price = int(properties_df["price"].min()) if not properties_df.empty else 0
max_price = int(properties_df["price"].max()) if not properties_df.empty else 0

price_range = st.sidebar.slider(
    "Property Price Range (₹)",
    min_value=min_price,
    max_value=max_price if max_price > min_price else min_price + 1,
    value=(min_price, max_price if max_price > min_price else min_price + 1)
)

st.sidebar.caption("Data source: Synthetic Demo Data")



# ---------------------------------
# FILTER DATA
# ---------------------------------

filtered_data = properties_df.copy()

if selected_district != "All Districts":
    filtered_data = filtered_data[
        filtered_data["district_name"] == selected_district
    ]

if selected_type != "All Types":
    filtered_data = filtered_data[
        filtered_data["property_type"] == selected_type
    ]

filtered_data = filtered_data[
    filtered_data["price"].between(
        price_range[0], price_range[1]
    )
]


# ---------------------------------
# AI PROPERTY PRICE PREDICTION
# ---------------------------------

st.header("🤖 AI Property Price Prediction")

st.write(
    "Estimate property price using our demo machine learning model."
)

if len(properties_df) >= 10:

    model, mae = train_price_model(properties_df)

    col1, col2 = st.columns(2)

    with col1:
        pred_district = st.selectbox(
            "Select District",
            sorted(properties_df["district_name"].dropna().unique()),
            key="pred_district"
        )

        pred_type = st.selectbox(
            "Property Type",
            sorted(properties_df["property_type"].dropna().unique()),
            key="pred_type"
        )

    with col2:
        pred_area = st.number_input(
            "Property Area (Sq Ft)",
            min_value=100,
            max_value=100000,
            value=1000,
            step=100
        )

        pred_bhk = st.number_input(
            "Number of Bedrooms (BHK)",
            min_value=0,
            max_value=10,
            value=2
        )

    if st.button("Predict Property Price"):

        input_data = pd.DataFrame([{
            "district_name": pred_district,
            "property_type": pred_type,
            "area_sqft": pred_area,
            "bedrooms": pred_bhk
        }])

        predicted_price = model.predict(input_data)[0]

        st.success(
            f"Estimated Property Price: ₹{predicted_price:,.0f}"
        )

        st.caption(
            f"Model Mean Absolute Error (test data): ₹{mae:,.0f}"
        )

    st.warning(
        "Note: This is an experimental prediction based on synthetic demo data, "
        "not verified Bihar market prices."
    )

else:
    st.info("Not enough property data to train the prediction model.")

# ---------------------------------
# KPI CALCULATIONS
# ---------------------------------

total_districts = districts_df["district_name"].nunique()

total_properties = len(filtered_data)

if not filtered_data.empty:
    average_price = filtered_data["price"].mean()
    average_area = filtered_data["area_sqft"].mean()

    total_value = filtered_data["price"].sum()

    price_per_sqft = (
        filtered_data["price"] / filtered_data["area_sqft"]
    ).replace([float("inf"), -float("inf")], pd.NA).dropna().mean()
else:
    average_price = 0
    average_area = 0
    total_value = 0
    price_per_sqft = 0

# ---------------------------------
# PROFESSIONAL KPI CARDS
# ---------------------------------

st.subheader("📊 Bihar Real Estate Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Districts", f"{total_districts}")
col2.metric("Total Properties", f"{total_properties}")
col3.metric("Average Property Price", f"₹ {average_price:,.0f}")

col4, col5, col6 = st.columns(3)

col4.metric("Average Price / Sq Ft", f"₹ {price_per_sqft:,.0f}")
col5.metric("Average Property Area", f"{average_area:,.0f} Sq Ft")
col6.metric("Total Property Value", f"₹ {total_value:,.0f}")

st.divider()

# ---------------------------------
# DISTRICT-WISE PROPERTY COUNT
# ---------------------------------

st.subheader("📊 District-wise Property Availability")

district_counts = (
    properties_df.groupby("district_name")
    .size()
    .reset_index(name="property_count")
)

district_analysis = districts_df[
    ["district_id", "district_name", "state", "data_status"]
].merge(
    district_counts,
    on="district_name",
    how="left"
)

district_analysis["property_count"] = (
    district_analysis["property_count"].fillna(0).astype(int)
)

st.bar_chart(
    district_analysis.set_index("district_name")["property_count"]
)

# ---------------------------------
# PROPERTY DATA TABLE
# ---------------------------------

st.subheader("🏡 Available Properties")

if not filtered_data.empty:
    st.dataframe(filtered_data, use_container_width=True)
else:
    st.info(
        "Is district ya filter ke liye abhi koi property record available nahi hai."
    )

# ---------------------------------
# PROPERTY TYPE ANALYSIS
# ---------------------------------

st.subheader("🏠 Property Type Distribution")

if not filtered_data.empty:

    property_type_count = (
        filtered_data.groupby("property_type")
        .size()
        .reset_index(name="Total Properties")
    )

    col1, col2 = st.columns(2)

    with col1:
        fig = px.pie(
            property_type_count,
            names="property_type",
            values="Total Properties",
            hole=0.45,
            title="Property Category Distribution",
            color_discrete_sequence=px.colors.qualitative.Set2
        )

        fig.update_traces(
            textinfo="percent+label",
            textposition="inside"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.bar_chart(
            property_type_count.set_index("property_type")
        )

        st.dataframe(
            property_type_count,
            use_container_width=True,
            hide_index=True
        )

else:
    st.info("Property Type Analysis ke liye data available nahi hai.")

# ---------------------------------
# AVERAGE PRICE BY PROPERTY TYPE
# ---------------------------------

st.subheader("💰 Average Property Price by Type")

if not filtered_data.empty:

    price_analysis = (
        filtered_data.groupby("property_type")["price"]
        .mean()
        .reset_index(name="average_price")
    )

    col1, col2 = st.columns(2)

    with col1:
        st.bar_chart(
            price_analysis.set_index("property_type")["average_price"]
        )

    with col2:
        price_analysis["average_price"] = (
            price_analysis["average_price"].apply(
                lambda x: f"₹ {x:,.0f}"
            )
        )

        st.dataframe(
            price_analysis,
            use_container_width=True,
            hide_index=True
        )

else:
    st.info("Average Price Analysis ke liye data available nahi hai.")

# ---------------------------------
# DISTRICT-WISE PRICE COMPARISON
# ---------------------------------

st.subheader("💰 District-wise Average Property Price")

price_district_data = properties_df.copy()

if selected_type != "All Types":
    price_district_data = price_district_data[
        price_district_data["property_type"] == selected_type
    ]

if not price_district_data.empty:

    district_price = (
        price_district_data.groupby("district_name")["price"]
        .mean()
        .reset_index(name="Average Price")
        .sort_values("Average Price", ascending=False)
    )

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            district_price.head(15),
            x="district_name",
            y="Average Price",
            title="Top 15 Districts by Average Property Price",
            labels={
                "district_name": "District",
                "Average Price": "Average Price (₹)"
            },
            color="Average Price",
            color_continuous_scale="Viridis"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        display_price = district_price.copy()
        display_price["Average Price"] = display_price[
            "Average Price"
        ].apply(lambda x: f"₹ {x:,.0f}")

        st.dataframe(
            display_price,
            use_container_width=True,
            hide_index=True
        )

else:
    st.info("District-wise Price Analysis ke liye data available nahi hai.")



# ==========================================
# BIHAR INTERACTIVE DISTRICT MAP
# ==========================================

st.subheader("🗺️ Bihar Interactive District Map")

GEOJSON_FILE = os.path.join(
    BASE_DIR,
    "data",
    "maps",
    "bihar_districts.geojson"
)

if os.path.exists(GEOJSON_FILE):

    with open(GEOJSON_FILE, "r", encoding="utf-8") as file:
        bihar_geojson = json.load(file)

    # District name mapping
    district_name_mapping = {
        "East Champaran": "Purba Champaran",
        "West Champaran": "Pashchim Champaran",
        "Kaimur": "Kaimur (bhabua)"
    }

    # Apply selected property type filter
    map_properties = properties_df.copy()

    if selected_type != "All Types":
        map_properties = map_properties[
            map_properties["property_type"] == selected_type
        ]

    # District-wise property analysis
    district_map_data = (
        map_properties.groupby("district_name")
        .agg(
            property_count=("property_id", "count"),
            average_price=("price", "mean"),
            average_area=("area_sqft", "mean")
        )
        .reset_index()
    )

    # Include all 38 districts
    map_data = districts_df[["district_name"]].drop_duplicates().copy()

    map_data = map_data.merge(
        district_map_data,
        on="district_name",
        how="left"
    )

    map_data["property_count"] = (
        map_data["property_count"].fillna(0)
    )

    map_data["average_price"] = (
        map_data["average_price"].fillna(0)
    )

    map_data["average_area"] = (
        map_data["average_area"].fillna(0)
    )

    # Match GeoJSON district names
    map_data["geo_name"] = (
        map_data["district_name"]
        .replace(district_name_mapping)
    )

    # Create interactive map
    fig = px.choropleth(
        map_data,
        geojson=bihar_geojson,
        locations="geo_name",
        featureidkey="properties.dtname",
        color="property_count",
        hover_name="district_name",
        hover_data={
            "property_count": True,
            "average_price": ":,.0f",
            "average_area": ":,.0f",
            "geo_name": False
        },
        color_continuous_scale="YlOrRd",
        title="District-wise Property Availability"
    )

    # District boundaries
    fig.update_traces(
        marker_line_color="white",
        marker_line_width=1.2
    )

    # Map display settings
    fig.update_geos(
        fitbounds="locations",
        visible=False,
        projection_type="mercator",
        showcountries=False,
        showcoastlines=False,
        showland=True,
        bgcolor="white"
    )

    fig.update_layout(
        height=700,
        autosize=True,
        margin=dict(l=10, r=10, t=60, b=10),
        paper_bgcolor="white",
        font=dict(size=12)
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "scrollZoom": True,
            "displayModeBar": True,
            "responsive": True
        }
    )

    # Map summary
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Districts",
            len(map_data)
        )

    with col2:
        st.metric(
            "Districts with Properties",
            int((map_data["property_count"] > 0).sum())
        )

    with col3:
        st.metric(
            "Total Properties",
            int(map_data["property_count"].sum())
        )

    st.caption(
        "Note: Property figures are based on synthetic demo data, "
        "not verified real-world property listings."
    )

else:
    st.error(
        "Bihar GeoJSON file not found. "
        "Please check data/maps/bihar_districts.geojson"
    )






# ---------------------------------
# DISTRICT STATUS
# ---------------------------------

st.subheader("📍 Bihar District Data Status")

st.dataframe(
    district_analysis,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Note: Dashboard ke property records sample/demo data ho sakte hain. "
    "Ye actual market availability ka proof nahi hain."
)

st.subheader("District-wise Property Count")

district_counts = (
    properties_df.groupby("district_name")
    .size()
    .sort_values(ascending=False)
)

st.dataframe(district_counts)
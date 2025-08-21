import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px
import matplotlib.pyplot as plt

#Connect to the new database
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="food_waste_mgts"
)
cursor = conn.cursor()


st.title("Food Waste Managment Systems")
#st.header("waste mgt")
# ---- SIDEBAR MENU ----
st.sidebar.title("Navigation")
cursor = conn.cursor()
foodlisting_df = pd.read_csv("foodlisting.csv")
claims_df = pd.read_csv("claims.csv")
providers_df = pd.read_csv("provider.csv")
receivers_df = pd.read_csv("receiver.csv")
menu = st.sidebar.radio(
    "Go to",
    ("Home", "Food Listings", "Claims", "Receivers","Providers","Analytics")
)

# ---- MAIN CONTENT ----
if menu == "Home":
    st.subheader("Welcome to the Food Waste Management System")
    st.write("This dashboard helps track and manage food donations effectively.")
    #st.write("This dashboard helps track and manage food donations effectively.")
elif menu == "Food Listings":
    st.subheader("Food Listings")
    st.write("Display available and wasted food items here.")
    st.dataframe(foodlisting_df)
    
    st.subheader("🍲 Food Listings Search & Filter")

   
    # ---- Filtering ----
    #filtered_df = foodlisting_df.copy()
    #food_type = st.selectbox("Select Food Type", ["All"] + sorted(foodlisting_df["Food_Type"].dropna().unique()))
    #meal_type = st.selectbox("Select Meal Type", ["All"] + sorted(foodlisting_df["Meal_Type"].dropna().unique()))
    #city = st.selectbox("Select City", ["All"] + sorted(foodlisting_df["Location"].dropna().unique()))
    #provider = st.selectbox("Select Provider", ["All"] + sorted(foodlisting_df["Provider_ID"].dropna().astype(str).unique()))
    #food_id = st.selectbox("Select Food ID", ["All"] + sorted(foodlisting_df["Food_ID"].dropna().astype(str).unique()))


    # --- Initialize session_state keys ---
    for key in ["food_type", "meal_type", "city", "provider", "food_id", "last_filter"]:
      if key not in st.session_state:
        st.session_state[key] = "All" if key != "last_filter" else None

    # --- Dropdowns with keys ---
    food_type = st.selectbox(
         "Select Food Type",
        ["All"] + sorted(foodlisting_df["Food_Type"].dropna().unique()),
        key="food_type"
    )

    meal_type = st.selectbox(
        "Select Meal Type",
        ["All"] + sorted(foodlisting_df["Meal_Type"].dropna().unique()),
        key="meal_type"
    )

    city = st.selectbox(
        "Select City",
         ["All"] + sorted(foodlisting_df["Location"].dropna().unique()),
        key="city"
    )

    provider = st.selectbox(
        "Select Provider",
        ["All"] + sorted(foodlisting_df["Provider_ID"].dropna().astype(str).unique()),
        key="provider"
    )

    food_id = st.selectbox(
        "Select Food ID",
        ["All"] + sorted(foodlisting_df["Food_ID"].dropna().astype(str).unique()),
        key="food_id"
    )

    # --- Track last changed filter ---
    for key in ["food_type", "meal_type", "city", "provider", "food_id"]:
       if st.session_state[key] != "All":
         st.session_state["last_filter"] = key

    # --- Apply only the last filter ---
    filtered_df = foodlisting_df.copy()
    if st.session_state["last_filter"]:
      lf = st.session_state["last_filter"]
      value = st.session_state[lf]

      # Map keys to actual dataframe columns
      column_map = {
        "food_type": "Food_Type",
        "meal_type": "Meal_Type",
        "city": "Location",
        "provider": "Provider_ID",
        "food_id": "Food_ID"
       }
      col = column_map[lf]
      filtered_df = filtered_df[filtered_df[col].astype(str) == str(value)]

    # --- Show Result ---
    st.write(f"🔍 {len(filtered_df)} records found (filtered by {st.session_state['last_filter']} = {st.session_state.get(st.session_state['last_filter'],'All')})")
    st.dataframe(filtered_df)


elif menu == "Claims":
    st.subheader("Claims")
    st.write("Show claims data and allow CRUD operations.")
    st.dataframe(claims_df)
elif menu == "Receivers":
    st.subheader("Receivers")
    st.write("Generate and view wastage and distribution Receivers.")
    receivers_df = pd.read_csv("receiver.csv")
    #st.dataframe(receivers_df)

    # ---- Function to insert receiver ----
    def create_receiver(receiver_id, name, type, city, contact):
        
        cursor = conn.cursor()
        sql = """
           INSERT INTO receivers (Receiver_ID, Name, Type, City, Contact)
            VALUES (%s, %s, %s, %s, %s)
         """
        cursor.execute(sql, (receiver_id, name, type_, city, contact))
        conn.commit()
    

    # ---- Streamlit UI ----
    st.subheader(" Add New Receiver")

    with st.form("receiver_form"):
        receiver_id = st.text_input("Receiver ID")
        name = st.text_input("Name")
        type_ = st.selectbox("Type", ["NGO", "Charity", "Shelter", "Individual", "Other"])
        city = st.text_input("City")
        contact = st.text_input("Contact")

        submitted = st.form_submit_button("Add Receiver")

        if submitted:
           if receiver_id and name and city and contact:
            try:
                create_receiver(receiver_id, name, type_, city, contact)
                st.success(f"✅ Receiver '{name}' added successfully!")
            except Exception as e:
                st.error(f" Error: {e}")
        else:
            st.warning("⚠️ Please fill all required fields.")
    
    # ---- Function to fetch receivers ----
    def read_receivers():
   
        cursor = conn.cursor()
        cursor.execute("SELECT Receiver_ID, Name, Type, City, Contact FROM receivers")
        rows = cursor.fetchall()
    
        return pd.DataFrame(rows, columns=["Receiver_ID", "Name", "Type", "City", "Contact"])

    # ---- Streamlit UI ----
    st.subheader("📋 List of Receivers")

    if st.button("Load Receivers"):
    
           df = read_receivers()
           if not df.empty:
            st.dataframe(df)   # shows as interactive table
           else:
            st.info("No receivers found in the database.")
    
    st.subheader("🔄 Update Receiver")
    # ---- Update Receiver ----
    def update_receiver(receiver_id, name, type_, city, contact):
   
        cursor = conn.cursor()
        sql = """
              UPDATE receivers
              SET Name=%s, Type=%s, City=%s, Contact=%s
              WHERE Receiver_ID=%s
        """
        cursor.execute(sql, (name, type_, city, contact, receiver_id))
        #conn.commit()
    

         # ---- Streamlit UI ----
    #st.subheader("🔄 Update Receiver")

    # Show receivers table
    dfr = read_receivers()
    #st.dataframe(dfr)

    # Select Receiver to update
    receiver_ids = dfr["Receiver_ID"].tolist()
    selected_id = st.selectbox("Select Receiver ID to Update", receiver_ids)

    # Prefill current details
    selected_row = dfr[dfr["Receiver_ID"] == selected_id].iloc[0]

    with st.form("update_form"):
        new_name = st.text_input("Name", selected_row["Name"])
        new_type = st.text_input("Type", selected_row["Type"])
        new_city = st.text_input("City", selected_row["City"])
        new_contact = st.text_input("Contact", selected_row["Contact"])
        submitted = st.form_submit_button("Update Receiver")

        if submitted:
            update_receiver(selected_id, new_name, new_type, new_city, new_contact)
            st.success(f" Receiver {selected_id} updated successfully!")
            #conn.commit()

    # ---- Delete Receiver ----
    def delete_receiver(receiver_id):
  
        cursor = conn.cursor()
        sql = "DELETE FROM receivers WHERE Receiver_ID=%s"
        cursor.execute(sql, (receiver_id,))
        conn.commit()
    
    # ---- Streamlit UI ----
    st.subheader("🗑️ Delete Receiver")

    # Show receivers table
    dfr = read_receivers()
    #st.dataframe(df)

    # Select Receiver to delete
    receiver_ids = dfr["Receiver_ID"].tolist()
    selected_id = st.selectbox("Select Receiver ID to Delete", receiver_ids)

    if st.button("Delete Receiver"):
       delete_receiver(selected_id)
       st.success(f"✅ Receiver {selected_id} deleted successfully!")        


elif menu == "Providers":
    st.subheader("Providers")
    st.write("Generate and view wastage and distribution Providers.")
    providers_df = pd.read_csv("provider.csv")
    st.dataframe(providers_df)

    st.title("🏢 Provider Information")

    # Dropdown for Provider Name
    provider_name = st.selectbox(
    "Select Provider Name",
    ["All"] + sorted(providers_df["Name"].dropna().unique())
    )

    if provider_name != "All":
       details = providers_df[providers_df["Name"] == provider_name][["Name","Address"]]
       st.subheader("📍 Provider Address")
       st.dataframe(details)

    # Dropdown for Provider ID
    provider_id = st.selectbox(
    "Select Provider ID",
    ["All"] + sorted(providers_df["Provider_ID"].dropna().astype(str).unique())
    )

    if provider_id != "All":
       details = providers_df[providers_df["Provider_ID"].astype(str) == str(provider_id)][
        ["Provider_ID","Type", "Name", "Address", "City"]
       ]
       st.subheader("ℹ️ Provider Details")
       st.dataframe(details)

elif menu == "Analytics":
    st.subheader("Analytics")
    st.write("Generate and view wastage and distribution Analytics.")

    #st.title("Food Providers & Receivers")
    #providers_df = pd.read_csv("provider.csv")
    #receivers_df = pd.read_csv("receiver.csv")

    st.title("Food Providers & Receivers")

    # Q1: How many food providers are there in each city?
    with st.expander("▶ How many food providers are there in each city?"):
         cursor.execute("""
        SELECT city, COUNT(*) AS Providers
        FROM providers
        GROUP BY city
    """)
    providers_df1 = pd.DataFrame(cursor.fetchall(), columns=["City", "Providers"])
    st.dataframe(providers_df1)

    fig = px.bar(providers_df1, x="City", y="Providers", title="Food Providers per City",
                color="Providers", text="Providers")
    st.plotly_chart(fig)

    # Q2: How many food receivers are there in each city?    
    with st.expander("▶ How many food receivers are there in each city?"):
         cursor.execute("""
        SELECT city, COUNT(*) AS Receivers
        FROM receivers
        GROUP BY city
    """)
    receivers_df1 = pd.DataFrame(cursor.fetchall(), columns=["City", "Receivers"])
    st.dataframe(receivers_df1)   
    #merged_counts = pd.merge(providers_df1, receivers_df1, on="City", how="outer").fillna(0)
   # st.dataframe(merged_counts)
    
    fig = px.bar(receivers_df1, x="City", y="Receivers", title="Food Receivers per City",
                color="Receivers", text="Receivers")
    st.plotly_chart(fig)

    # Q3: Which type of food provider contributes the most food?
    with st.expander("▶ Which type of food provider contributes the most food?"):
         cursor.execute("""
        SELECT type, COUNT(*) AS Contribution
        FROM providers
        GROUP BY type
        ORDER BY Contribution DESC
    """)
    #st.dataframe(pd.DataFrame(cursor.fetchall(), columns=["Type", "Contributions"]))
    df = pd.DataFrame(cursor.fetchall(), columns=["Type", "Contributions"])
    st.dataframe(df)
    # Plot bar chart
    st.write("Contributions by Provider Type")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(df["Type"], df["Contributions"] )
    ax.set_xlabel("Provider Type")
    ax.set_ylabel("Number of Contributions")
    ax.set_title("Food Contributions by Provider Type")
    plt.xticks(rotation=45)
    st.pyplot(fig)

    # Q4: Contact information of food providers in a specific city
    with st.expander("▶ What is the contact information of food providers in a specific city?"):
         cursor.execute("SELECT DISTINCT city FROM providers")
    cities = [row[0] for row in cursor.fetchall()]
    selected_city = st.selectbox("Select a city", cities)

    cursor.execute("""
        SELECT name, contact
        FROM providers
        WHERE city = %s
    """, (selected_city,))
    st.dataframe(pd.DataFrame(cursor.fetchall(), columns=["Name", "Contact"]))

    # Q5: Which receivers have claimed the most food?
    with st.expander("▶ Which receivers have claimed the most food?"):
        cursor.execute("""
        SELECT r.name, COUNT(c.claim_id) AS Total_Claims
        FROM claims c
        JOIN receivers r ON c.receiver_id = r.receiver_id
        GROUP BY r.name
        ORDER BY Total_Claims DESC
    """)
    #st.dataframe(pd.DataFrame(cursor.fetchall(), columns=["Receiver Name", "Total Claims"])     
    df1 = pd.DataFrame(cursor.fetchall(), columns=["Receiver Name", "Total Claims"])
    st.dataframe(df1)

    fig = px.bar(
    df1.head(10),  # Top 10 cities for clarity
    x="Receiver Name",
    y="Total Claims",
    orientation="h",
    title="receivers have claimed the most food horizontal bar chart",
    labels={"Total Claims": "Total Claims", "City": "City"},
    color="Total Claims",
    color_continuous_scale="viridis"
      )

    st.plotly_chart(fig, use_container_width=True)
   
    st.title("Food Listings & Availability")
    
    # Q6: Total quantity of food available
    with st.expander("▶ What is the total quantity of food available from all providers?"):
       cursor.execute("""
        SELECT SUM(Quantity) AS Total_Quantity
        FROM foodlisting1
        WHERE Wasted = False;
    """)
    result = cursor.fetchone()
    st.write(f"**Total Quantity Available:** {result[0]} units")

    # Q7: City with the highest number of food listings
    with st.expander("▶ Which city has the highest number of food listings?"):
       cursor.execute("""
        SELECT Location AS City, COUNT(*) AS Total_Listings
        FROM foodlisting
        GROUP BY Location
        ORDER BY Total_Listings DESC;
        
    """)
    df2 = pd.DataFrame(cursor.fetchall(), columns=["City", "Total_Listings"])
    st.dataframe(df2)

    fig = px.bar(
    df2.head(10),  # Top 10 cities for clarity
    x="Total_Listings",
    y="City",
    orientation="h",
    title="Top Cities by Number of Food Listings horizontal bar chart",
    labels={"Total_Listings": "Number of Listings", "City": "City"},
    color="Total_Listings",
    color_continuous_scale="viridis"
      )

    st.plotly_chart(fig, use_container_width=True)

    # Q8: Most commonly available food types
    with st.expander("▶ What are the most commonly available food types?"):
       cursor.execute("""
        SELECT food_type, COUNT(*) AS Frequency
        FROM foodlisting1
        WHERE Wasted = False
        GROUP BY food_type
        ORDER BY Frequency DESC;
    """)
    df3 = pd.DataFrame(cursor.fetchall(), columns=["Food Type", "Frequency"])
    st.dataframe(df3)
    # Q9: Most common food types
    with st.expander("▶ What are the most common food types?"):
        cursor.execute("""
        SELECT food_type, COUNT(*) AS Frequency
        FROM foodlisting1
        WHERE Wasted = True
        GROUP BY food_type
        ORDER BY Frequency DESC;
    """)
    df4 = pd.DataFrame(cursor.fetchall(), columns=["Food Type", "Frequency"])
    st.dataframe(df4)

    # Plot bar chart
    st.write("Common food Type")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(df4["Food Type"], df4["Frequency"] )
    ax.set_xlabel("Food Type")
    ax.set_ylabel("Frequency")
    ax.set_title("Common Food Type")
    plt.xticks(rotation=45)
    st.pyplot(fig)

    st.title("Claims & Distribution")

    # Q10: Food claims per food item
    with st.expander("▶ How many food claims have been made for each food item?"):
        cursor.execute("""
        SELECT f.food_name, COUNT(c.claim_id) AS Total_Claims
        FROM claims c
        JOIN foodlisting f ON c.food_id = f.food_id
        GROUP BY f.food_name
        ORDER BY Total_Claims DESC;
    """)
    df5 = pd.DataFrame(cursor.fetchall(), columns=["Food Item", "Total Claims"])
    st.dataframe(df5)

    # Q11: Provider with highest successful food claims
    with st.expander("▶ Which provider has had the highest number of successful food claims?"):
        cursor.execute("""
        SELECT p.name AS Provider_Name, COUNT(c.Claim_id) AS Successful_Claims
        FROM claims c
        JOIN foodlisting f ON c.food_id = f.food_id
        JOIN providers p ON f.provider_id = p.provider_id
        WHERE c.status = 'Completed'
        GROUP BY p.name
        ORDER BY Successful_Claims DESC;
    """)
    df6 = pd.DataFrame(cursor.fetchall(), columns=["Provider Name", "Successful Claims"])
    st.dataframe(df6)

    #Q12: Percentage of claims by status
    with st.expander("▶ What percentage of food claims are completed vs. pending vs. canceled?"):
        cursor.execute("""
        SELECT status, 
               COUNT(*) * 100.0 / (SELECT COUNT(*) FROM claims) AS Percentage
        FROM claims
        GROUP BY status;
    """)
    df7 = pd.DataFrame(cursor.fetchall(), columns=["Status", "Percentage (%)"])
    st.dataframe(df7)
    
    # Plot bar chart
    st.write("Percentage of claims by status")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(df7["Status"], df7["Percentage (%)"] )
    ax.set_xlabel("Status")
    ax.set_ylabel("Percentage (%)")
    ax.set_title("Percentage of claims by status")
    plt.xticks(rotation=45)
    st.pyplot(fig)

    st.title("Analysis & Insights")

    # Q13: Average quantity of food claimed per receiver
    with st.expander("▶ What is the average quantity of food claimed per receiver?"):
        cursor.execute("""
        SELECT r.name AS Receiver_Name, 
               AVG(f.Quantity) AS Avg_Quantity_Claimed
        FROM claims c
        JOIN receivers r ON c.receiver_id = r.receiver_id
        JOIN foodlisting f ON c.food_id = f.food_id
        GROUP BY r.name
        ORDER BY Avg_Quantity_Claimed DESC;
    """)
    df8 = pd.DataFrame(cursor.fetchall(), columns=["Receiver Name", "Avg Quantity Claimed"])
    st.dataframe(df8)

    # Q14: Most claimed meal type
    with st.expander("▶ Which meal type (breakfast, lunch, dinner, snacks) is claimed the most?"):
        cursor.execute("""
        SELECT f.meal_type, COUNT(c.claim_id) AS Total_Claims
        FROM claims c
        JOIN foodlisting f ON c.food_id = f.food_id
        GROUP BY f.meal_type
        ORDER BY Total_Claims DESC
        
    """)
    df9 = pd.DataFrame(cursor.fetchall(), columns=["Meal Type", "Total Claims"])
    st.dataframe(df9)

    # Plot bar chart
    st.write("Most claimed meal type")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(df9["Meal Type"], df9["Total Claims"] )
    ax.set_xlabel("Meal Type")
    ax.set_ylabel("Total Claims")
    ax.set_title("Most claimed meal type")
    plt.xticks(rotation=45)
    st.pyplot(fig)

    # Q15: Total quantity of food donated by each provider
    with st.expander("▶ What is the total quantity of food donated by each provider?"):
        cursor.execute("""
        SELECT p.Name AS Provider_Name, SUM(f.Quantity) AS Total_Donated
        FROM foodlisting f
        JOIN providers p ON f.provider_id = p.provider_id
        GROUP BY p.Name
        ORDER BY Total_Donated DESC;
    """)
    df10 = pd.DataFrame(cursor.fetchall(), columns=["Provider Name", "Total Donated Quantity"])
    st.dataframe(df10)

    

    
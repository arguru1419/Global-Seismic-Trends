import streamlit as st
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# Function to fetch data from MySQL
def get_data(query, params=None):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="global_seismic_db"
    )
    if params:
        df = pd.read_sql_query(query, conn, params=params)
    else:
        df = pd.read_sql_query(query, conn)
    conn.close()
    return df


# --- Streamlit App Layout and Logic ---

# Set page config (must be the very first Streamlit command used)
st.set_page_config(page_title="Global Seismic Trends", layout="wide")

st.title("Global Seismic Trends Analysis")

st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Project Introduction", "Seismic Data Visualization", "SQL Queries", "Insights", "Creator Info"])

# -------------------------------- PAGE 1: Introduction --------------------------------
if page == "Project Introduction":
    st.title(":material/earthquake: Seismic Data Analysis")
    st.subheader("📊 A Streamlit App for Exploring Seismic Trends")
    col1, col2 = st.columns(2)
    with col1:
        st.write("""
        The study of global seismic trends involves an analysis of the worldwide distribution of 
        earthquakes (seismicity) to understand patterns, assess hazards, and mitigate risks. 
        Key aspects include monitoring seismic data through global networks, assessing seismic hazard and risk,
        and leveraging advanced technology and international cooperation.\n
        This project analyzes seismic data from different regions using a MySQL database.
        It provides visualizations for earthquake frequency, depth, and other seismic parameters.

        **Features:**
        - View and filter seismic data by region, month, or year.
        - Generate dynamic visualizations.
        - Run predefined SQL queries to explore insights.
        - Understand seismic trends globally.

        **Database Used:** `global_seismic_db`
       """)
    with col2:
        st.image("D:\Data_Science\Python\Global_Seismic_Trends_Project_1\Seismograph.jpg", caption="Seismograph - Measuring Earthquakes", width=400)

# -------------------------------- PAGE 2: Seismic Data Visualization --------------------------------
elif page == "Seismic Data Visualization":
    st.title("📊 Seismic Data Visualizer")


    region = get_data("SELECT DISTINCT region FROM earthquakes")["region"].tolist()


    selected_region = st.selectbox("Select region", region)
    date_option = st.radio("Filter By:", ["Specific Month of Year", "Entire Year"])

    if date_option == "Specific Month of Year":
        selected_month = st.selectbox("Select month", range(1, 13))
        selected_year = st.selectbox("Select year", range(2020, 2026))
        query = "SELECT ROW_NUMBER() OVER (ORDER BY time) as s_no, mag , magType , time , city , region , latitude , longitude , type_of_earthquake , classification_of_earthquake FROM earthquakes WHERE region = %s AND month = %s AND year = %s"
        df = get_data(query, params=(selected_region, f"{selected_month:02d}", f"{selected_year:04d}"))
    else:
        selected_year = st.selectbox("Select year", range(2020, 2026))
        query = "SELECT ROW_NUMBER() OVER (ORDER BY time) as s_no, mag , magType , time , city , region , latitude , longitude , type_of_earthquake , classification_of_earthquake FROM earthquakes WHERE region = %s AND year = %s"
        df = get_data(query, params=(selected_region, f"{selected_year:04d}"))
    if not df.empty:
        st.write("### Seismic Data", df)


        st.write("### Seismic Trends")
        plt.figure(figsize=(10, 5))
        sns.lineplot(data=df, x="time", y="mag", marker="o", label="Magnitude")
        plt.xticks(rotation=45)
        plt.title(f"Seismic Trends in {selected_region}")
        plt.xlabel("Time")
        plt.ylabel("Magnitude")
        plt.legend()
        st.pyplot(plt)
    else:
        st.warning("No data available for the selected filters.")

# -------------------------------- PAGE 3: SQL Queries --------------------------------
elif page == "SQL Queries":
    st.title("📋 SQL Query Results")

    queries = {
        "1.Top 10 Earthquakes by Magnitude": " SELECT ROW_NUMBER() OVER (ORDER BY mag DESC) as s_no, mag , magType , time , city , region , latitude , longitude , type_of_earthquake , classification_of_earthquake , alert FROM earthquakes ORDER BY mag DESC LIMIT 10; ",
        "2.Top 10 deepest earthquakes": " SELECT ROW_NUMBER() OVER (ORDER BY depth_km DESC) as s_no, depth_km , time , city , region , latitude , longitude , mag , magType , type_of_earthquake , classification_of_earthquake , alert FROM earthquakes ORDER BY depth_km DESC LIMIT 10; ",
        "3.Shallow earthquakes < 50 km and mag > 7.5": " SELECT ROW_NUMBER() OVER (ORDER BY depth_km ) as s_no, depth_km , mag , magType , time , city , region , latitude , longitude ,  type_of_earthquake , classification_of_earthquake , alert FROM earthquakes WHERE depth_km < 50 AND mag > 7.5; ",
        "4.Average depth per continent": "  SELECT ROW_NUMBER() OVER (ORDER BY AVG(depth_km) DESC) AS s_no, continent, AVG(depth_km) AS average_depth FROM earthquakes GROUP BY continent ORDER BY average_depth DESC; ",
        "5.Average magnitude per magnitude type (magType)": " SELECT ROW_NUMBER() OVER (ORDER BY AVG (mag) DESC) AS s_no, magType , AVG (mag) AS average_magnitude FROM earthquakes GROUP BY magType; ",
        "6.Year with most earthquakes": " SELECT year, COUNT(*) AS count_of_earthquakes , AVG(mag) AS Average_Magnitude , AVG(depth_km) AS Average_Depth FROM earthquakes GROUP BY year ORDER BY count_of_earthquakes DESC LIMIT 1; ",
        "7.Month with the highest number of earthquakes": " SELECT year, month, COUNT(*) AS count_of_earthquakes, AVG(mag) AS Average_Magnitude , AVG(depth_km) AS Average_Depth  FROM earthquakes GROUP BY year, month ORDER BY count_of_earthquakes DESC LIMIT 1; ",
        "8.Day of week with most earthquakes": " SELECT year, month, day, day_of_week, COUNT(*) AS count_of_earthquakes, AVG(mag) AS Average_Magnitude , AVG(depth_km) AS Average_Depth  FROM earthquakes GROUP BY year, month, day, day_of_week ORDER BY count_of_earthquakes DESC LIMIT 1 ; ",
        "9.Count of earthquakes per hour of day": " SELECT HOUR(time) AS hour , COUNT(*) AS count_of_earthquakes, AVG(mag) AS Average_Magnitude , AVG(depth_km)  FROM earthquakes GROUP BY HOUR(time) ORDER BY hour; ",
        "10.Most active seismic network (net)": " SELECT net , COUNT(*) FROM earthquakes GROUP BY net ORDER BY COUNT(*) DESC LIMIT 5; ",
        "11.Top 5 Earthquakes by Casualties (sig)": " SELECT ROW_NUMBER() OVER (ORDER BY sig DESC) AS s_no, time , sig AS Casualities, cdi , mmi , city, region , continent FROM earthquakes ORDER BY sig DESC LIMIT 5; ",
        "12.Economic loss by continent": "SELECT ROW_NUMBER() OVER (ORDER BY continent) AS s_no, continent, COUNT(CASE WHEN alert IN ('yellow', 'orange', 'red') THEN 1 ELSE NULL END) AS High_Loss_Alert_Count, COUNT(*) AS Total_Events_With_Alert, ROUND((COUNT(CASE WHEN alert IN ('yellow', 'orange', 'red') THEN 1 ELSE NULL END) * 100.0) / COUNT(*),2) AS Percent_High_Loss_Events FROM earthquakes WHERE alert IS NOT NULL GROUP BY continent ORDER BY Percent_High_Loss_Events DESC; ",
        "13.Average economic loss by alert level": " SELECT alert, COUNT(*) AS Event_Count,AVG(CASE WHEN alert = 'green' THEN 0.5E6  WHEN alert = 'yellow' THEN 50.5E6 WHEN alert = 'orange' THEN 550E6 WHEN alert = 'red' THEN 1000E6 + 1E9 ELSE NULL END) AS Average_Estimated_Loss_Proxy , AVG(mag) AS Average_Magnitude , AVG(depth_km) AS Average_Depth FROM earthquakes WHERE alert != 'Missing' GROUP BY alert ORDER BY Average_Estimated_Loss_Proxy DESC ; ",
        "14.Count of reviewed vs automatic earthquakes": " SELECT SUM(CASE WHEN status = 'reviewed' THEN 1 ELSE 0 END) AS Reviewed_Count, SUM(CASE WHEN status = 'automatic' THEN 1 ELSE 0 END) AS Automatic_Count FROM earthquakes; ",
        "15.Count of earthquakes by type": " SELECT type , COUNT(*) FROM earthquakes GROUP BY type ; ",
        "16.Count of earthquakes by data types": " WITH RECURSIVE types_cte AS (SELECT id, SUBSTRING_INDEX(types, ',', 1) AS single_type, SUBSTRING(types, LENGTH(SUBSTRING_INDEX(types, ',', 1)) + 2) AS remaining_types FROM earthquakes WHERE types IS NOT NULL AND types != '' UNION ALL SELECT id, SUBSTRING_INDEX(remaining_types, ',', 1) AS single_type, SUBSTRING(remaining_types, LENGTH(SUBSTRING_INDEX(remaining_types, ',', 1)) + 2) AS remaining_types FROM types_cte WHERE remaining_types != '') SELECT ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC) AS s_no, TRIM(single_type) AS Event_Data_Type,  COUNT(*) AS Count_of_Events FROM types_cte GROUP BY Event_Data_Type ORDER BY Count_of_Events DESC; ",
        "17.Average RMS and Gap by continent": " SELECT ROW_NUMBER() OVER (ORDER BY AVG(rms) ) AS s_no, continent, AVG(rms) AS average_rms, AVG(gap) AS average_gap FROM earthquakes GROUP BY continent ORDER BY average_rms ; ",
        "18.Earthquakes with NST > 300": " SELECT ROW_NUMBER() OVER (ORDER BY nst DESC) AS s_no, id , mag , time , city , region , nst FROM earthquakes WHERE nst > 300 ORDER BY nst DESC; ",
        "19.Number of tsunamis per year": " SELECT year , COUNT(*) FROM earthquakes WHERE tsunami = 1 GROUP BY year ORDER BY year; ",
        "20.Count of earthquakes by alert level": " SELECT alert , COUNT(*) AS count_of_earthquakes FROM earthquakes  GROUP BY alert ORDER BY count_of_earthquakes; ",
        "21.Top 5 countries by average magnitude": " SELECT ROW_NUMBER() OVER (ORDER BY AVG(mag) DESC) as s_no, AVG(mag) AS average_mag , country FROM earthquakes GROUP BY country ORDER BY average_mag DESC LIMIT 5; ",
        "22. Regions with both shallow and deep earthquakes in the same month": " WITH RegionMonthlyActivity AS ( SELECT DISTINCT year, month, country, MAX(CASE WHEN type_of_earthquake = 'shallow' THEN 1 ELSE 0 END) AS has_shallow, MAX(CASE WHEN type_of_earthquake = 'deep' THEN 1 ELSE 0 END) AS has_deep FROM earthquakes GROUP BY country, year, month) SELECT ROW_NUMBER() OVER (ORDER BY year DESC, month DESC, country ASC) AS s_no, year, month, country FROM RegionMonthlyActivity WHERE has_shallow = 1 AND has_deep = 1 ORDER BY year DESC, month DESC, country ASC; ",
        "23. Year-over-Year Growth Rate of Earthquakes": " WITH YearlyCounts AS (SELECT year ,COUNT(*) AS current_year_count FROM earthquakes GROUP BY year ORDER BY year) SELECT year, current_year_count, LAG(current_year_count, 1) OVER (ORDER BY year) AS previous_year_count, ROUND(((current_year_count - LAG(current_year_count, 1) OVER (ORDER BY year)) / NULLIF(LAG(current_year_count, 1) OVER (ORDER BY year), 0)) * 100,2) AS yoy_growth_rate_percent FROM YearlyCounts ORDER BY year DESC; ",
        "24. Top 3 Seismically Active Regions": " WITH region_stats AS( SELECT  AVG(mag) AS average_mag , COUNT(*) AS frequency , region FROM earthquakes GROUP BY region) , Ranked_stats AS (SELECT region , frequency , average_mag , RANK () OVER (ORDER BY frequency DESC) AS frequency_rank , RANK () OVER (ORDER BY average_mag DESC) AS average_mag_rank FROM region_stats) SELECT region , average_mag, frequency , frequency_rank , average_mag_rank, (frequency_rank + average_mag_rank) AS combined_rank FROM ranked_stats ORDER BY combined_rank , frequency DESC LIMIT 3; ",
        "25.Average depth of earthquakes near the equator (latitude between -5 and 5)": "SELECT ROW_NUMBER() OVER (ORDER BY AVG(depth_km) DESC) AS s_no, country, AVG(depth_km) AS average_depth FROM earthquakes WHERE latitude BETWEEN -5 AND 5 GROUP BY country ORDER BY average_depth DESC; ",
        "26.Ratio of shallow to deep earthquakes by country": " SELECT ROW_NUMBER() OVER ( ORDER BY ROUND(SUM(CASE WHEN type_of_earthquake = 'shallow' THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN type_of_earthquake = 'deep' THEN 1 ELSE 0 END), 0), 2) DESC ) AS s_no, SUM(CASE WHEN type_of_earthquake = 'shallow' THEN 1 ELSE 0 END) AS count_shallow , SUM(CASE WHEN type_of_earthquake = 'deep' THEN 1 ELSE 0 END) AS count_deep, ROUND(SUM(CASE WHEN type_of_earthquake = 'shallow' THEN 1 ELSE 0 END) / NULLIF(SUM(CASE WHEN type_of_earthquake = 'deep' THEN 1 ELSE 0 END), 0), 2) AS ratio , country FROM earthquakes GROUP BY country ORDER BY ratio DESC; ",
        "27.Average magnitude difference between earthquakes that caused tsunamis and those that did not": " SELECT AVG(CASE WHEN tsunami = 1 THEN mag ELSE NULL END) AS average_magnitude_with_tsunami, AVG(CASE WHEN tsunami = 0 THEN mag ELSE NULL END) AS average_magnitude_without_tsunami, AVG(CASE WHEN tsunami = 1 THEN mag ELSE NULL END) - AVG(CASE WHEN tsunami = 0 THEN mag ELSE NULL END) AS difference_in_avg_mag FROM earthquakes; ",
        "28.Earthquakes with high gap and RMS values": " SELECT id, mag, time, city, region, country , gap ,rms  FROM earthquakes WHERE gap AND rms != 0 ORDER BY gap DESC ; ",
        "29.Consecutive Earthquake Pairs within 1 Hour and 50 km": "WITH ConsecutivePairs AS ( SELECT id AS id1, time AS time1, latitude AS lat1, longitude AS lon1, region AS region1, LEAD(id) OVER (ORDER BY time) AS id2, LEAD(time) OVER (ORDER BY time) AS time2, LEAD(latitude) OVER (ORDER BY time) AS lat2, LEAD(longitude) OVER (ORDER BY time) AS lon2, LEAD(region) OVER (ORDER BY time) AS region2 FROM earthquakes ), FilteredPairsWithDistance AS ( SELECT *, TIMESTAMPDIFF(SECOND, time1, time2) AS time_diff_seconds, ( 6371 * 2 * ASIN(SQRT( POWER(SIN(RADIANS(lat2 - lat1) / 2), 2) + COS(RADIANS(lat1)) * COS(RADIANS(lat2)) * POWER(SIN(RADIANS(lon2 - lon1) / 2), 2) )) ) AS distance_km FROM ConsecutivePairs WHERE  TIMESTAMPDIFF(SECOND, time1, time2) <= 3600 AND id2 IS NOT NULL ) SELECT  ROW_NUMBER() OVER (ORDER BY time1) AS s_no, id1 AS EQ_ID_1, time1 AS Time_1, id2 AS EQ_ID_2, time2 AS Time_2, region1 AS Region_1, region2 AS Region_2, ROUND(distance_km, 2) AS Distance_KM, time_diff_seconds AS Time_Diff_Seconds FROM FilteredPairsWithDistance WHERE distance_km <= 50 ORDER BY time1;",
        "30.Determine the regions with the highest frequency of deep-focus earthquakes (depth > 300 km)": " SELECT count(*) AS frequency , region , depth_km FROM earthquakes WHERE depth_km >300 GROUP BY region, depth_km ORDER BY frequency DESC; ",

    }

    selected_query = st.selectbox("Choose a Query", list(queries.keys()))
    query_result = get_data(queries[selected_query])

    st.write("### Query Result:")
    st.dataframe(query_result)


# -------------------------------- PAGE 4: Insights --------------------------------

elif page == "Insights":
    st.title(":material/insights: Insights from Seismic Data Analysis") 

    st.write("""
    ## **1.Top 10 Earthquakes by Magnitude**:
      - All earthquakes in this top 10 list were measured using mww (W-phase Moment Magnitude), which is the most reliable scale for large, global events (M7.0+).
      - All recorded events are classified as shallow earthquakes.
      - All events triggered a PAGER alert (green, yellow, orange, or red), indicating they were large enough to be modeled for potential impact by the USGS.
      - The M8.8 Kamchatka (Russia) earthquake and the M7.8 Turkey earthquake both received red alerts, the highest level (indicating potential losses over $1 billion or many fatalities). In contrast, several M8.1 and M7.8 quakes in remote areas like the South Sandwich Islands or the Kermadec Islands received green alerts, signifying minimal human impact due to isolation.
      - The 2023 Pazarcik (Turkey) earthquake was only an M7.8, yet it was highly destructive (a red alert event). Its high impact stemmed from proximity to populated areas with vulnerable building structures.
      - Russia (Kamchatka region) and Alaska experienced multiple large events in this short timeframe, highlighting their location on the highly active Pacific "Ring of Fire" subduction zones.
      - The three M7.8 events show the full spectrum of alerts in this data: a green alert for the remote Alaska event, an orange for a different Russia event, and a red alert for the devastating Turkey sequence. This reinforces that the magnitude is only part of the risk equation; proximity to people is the deciding factor for PAGER alerts.
         """)
    st.image("D:\Data_Science\Python\Global_Seismic_Trends_Project_1\Ring_of_fire.jpeg",width ='stretch')



    st.write("""
    ## **2.Top 10 deepest earthquakes**:
      - Despite several high magnitudes (M7.0, M7.1), every event that received a PAGER calculation was assigned a green alert level. This is a crucial insight: deep earthquakes, even major ones, cause minimal or no shaking damage at the Earth's surface. The great distance (over 600 km) to the surface effectively dissipates the seismic energy.
      - Unlike shallow quakes that often use mww (Moment Magnitude), this deep-focused data set uses a mix: mwb (body-wave magnitude) and mb (body-wave magnitude) are used for some events. Body waves travel through the Earth's interior and are better suited for measuring energy from distant, deep sources than surface waves.
      - An M7.1 earthquake is capable of immense destruction if shallow. At 639 km deep, the M7.1 event in the Philippines was likely only felt as minor shaking on the surface, demonstrating a major disconnect between the physical size of the rupture and the human impact.
      - The M5.1 and M5.0 events have a "Missing" alert value. This is standard procedure for the USGS PAGER system; alerts are usually only calculated for earthquakes with a magnitude of 5.5 or greater, as smaller quakes generally do not meet the minimum impact thresholds.
         """)

    st.write("""
    ## **3.Shallow earthquakes < 50 km and mag > 7.5**:
      - The only red alerts in the dataset (Turkey and Burma) involved M7.7 and M7.8 quakes that occurred very close to or underneath populated cities (Pazarcik earthquake and 2025 Mandalay). This indicates immediate, severe humanitarian and economic risk.
      - Earthquakes near the Philippines, Mexico, and Jamaica received yellow alerts, suggesting a potential for millions of dollars in losses or some fatalities.
      - While all quakes were shallow (promoting strong shaking), the variability in alerts highlights the difference between an earthquake occurring in an unpopulated oceanic trench (Drake Passage, Green Alert) versus one occurring near a major urban center (Turkey, Red Alert). 
      """)

    st.write("""
    ## **4.Average depth per continent**:
      - South America has the highest average earthquake depth by a significant margin (over 80 km). This is a strong indicator of intense, active subduction where the Nazca Plate is diving deep beneath the South American Plate, creating deep-focus earthquakes in the Andean regions.
      - The Asia/Oceania region (which includes Indonesia, Japan, New Zealand, and Fiji) is second, with an average depth around 58 km. This confirms a widespread presence of deep subduction zones across the "Ring of Fire" and the complex tectonics of the Western Pacific.
      - North America's average depth is much shallower at around 27 km. While Alaska has deep subduction, much of the seismic activity in the continental U.S. (like the San Andreas Fault in California) occurs along shallower strike-slip or transform boundaries, which do not produce deep-focus quakes.
      -Continents like Africa/Europe and Antarctica, along with "Ocean/Unspecified" areas, have the lowest average depths (around 13–25 km).
      """)

    st.image("D:\Data_Science\Python\Global_Seismic_Trends_Project_1\Subduction-en.svg.png" , width = 'stretch')

    st.write("""
    ## **5.Average magnitude per magnitude type (magType)**:
      - The various "Mw" types (mw, mww, mwp, mwr) all cluster closely around an average magnitude of 5.2 to 5.6.
      - The body-wave magnitudes (mwb, mb) show average values slightly lower than the moment magnitudes but remain in a consistent range (5.1 to 5.8)
      - The standard local magnitude (ml, the original "Richter" scale) has a slightly lower average magnitude (5.32).
      - The magnitude types mwc and ms_20 (surface wave magnitude at 20 seconds period) show the highest averages in this specific dataset (6.15 and 5.8).
      - Overall, the data shows that while various magnitude scales exist, they provide compatible measurements for moderate to strong earthquakes, with the "Mw" family being the most robust and consistently used method.
      """)

    st.write("""
    ## **6.Year with most earthquakes**:
      - The average magnitude for all 2,211 recorded earthquakes was approximately 5.32. This indicates that the dataset is heavily weighted toward "light" and "moderate" earthquakes (M4.0–M6.0 range).
      - This confirms that while major (M7.0+) and great (M8.0+) earthquakes occur, they are statistically rare and are heavily outnumbered by smaller, less impactful events.
      - The average depth was 44.87 kilometers. This falls squarely into the "shallow" to "intermediate" range of earthquake depths.
      - This suggests that the majority of significant recorded seismic energy in 2021 originated relatively close to the Earth's surface.
      """)   

    st.write("""
    ## **7.Month with the highest number of earthquakes**:
      - 413 recorded earthquakes for a single month represents a very high level of activity.
      - When annualized (multiplying 413 by 12), this suggests 2025 is on track for over 4,900 events of this magnitude threshold, which is above typical long-term averages. July 2025 was a seismically active month.
      - The average magnitude for all 432 recorded earthquakes was approximately 5.32.This indicates that the dataset is heavily weighted toward "light" and "moderate" earthquakes (M4.0–M6.0 range).
      - The average depth was 40.65 kilometers. This falls squarely into the "shallow" to "intermediate" range of earthquake depths.
      """)   

    st.write("""
    ## **8.Day of week with most earthquakes**:
      - Recording 143 significant earthquakes in a single day is a major surge in seismic activity. This number is nearly half the total count for the entire month of July 2025 (413 events).
      - The average depth dropped significantly to 26.71 kilometers, substantially shallower than the July 2025 monthly average (40.6 km) and the 2021 annual average (44.87 km).
      - This suggests a specific, highly active shallow fault system was responsible for the day's activity, consistent with a major event sequence occurring near the surface where strong ground shaking is common.
      - The average magnitude was 5.26, slightly lower than the monthly average of 5.32. This is typical during an aftershock sequence, where one or two large mainshocks are followed by many smaller, numerous aftershocks that pull the overall daily average down.
      """)    

    st.write("""
    ## **9.Count of earthquakes per hour of day**:
      - The busiest hour in this sample was Hour 21 with 504 events recorded.
      - The quietest hour was Hour 12  with 361 events recorded.
      - The Average Magnitude remains remarkably stable across all 24 hours, consistently hovering around 5.30 to 5.39. This confirms that the size of earthquakes is also independent of the time of day.
        """)  

    st.write("""
    ## **10.Most active seismic network (net)**:
      - The us network (USGS National Earthquake Information Center) completely dominates the count with 10,503 events. This is because the us network is tasked with global monitoring and reporting of significant earthquakes, while the other networks are regional or local in scope.
      - ak (Alaska): 56 events. Alaska is highly seismically active (on the Ring of Fire), making this regional network crucial for local monitoring that supplements the global us data.
      - pr (Puerto Rico): 23 events. This reflects the active tectonic boundary in the Caribbean that requires dedicated local monitoring.
      - nc (Northern California): 16 events. This network monitors the San Andreas Fault system and surrounding faults.
      - ci (Southern California, Caltech): 8 events. This network monitors the complex fault systems around Los Angeles and Southern California.
      - If the data included all earthquakes (including M1.0+), the nc and ci networks would actually have tens of thousands of tiny local events.
      - The current data highlights which network manages the major events in the catalog.

        """)  

    st.write("""
    ## **11.Top 5 Earthquakes by Casualties (sig)**:
      - The events are concentrated in parts of Asia/Oceania and the Africa/Europe boundary (Turkey and Morocco), areas often associated with high population densities and infrastructure that may be more vulnerable to strong ground shaking compared to highly developed seismic regions like California or Japan.
      - The data clearly shows that high-intensity shaking (MMI > 8.0) in populated areas leads directly to high casualty counts.
      - The earthquakes with the highest MMI/CDI values (Mandalay and Pazarcik) also registered the highest number of casualties.
      - The data captures two separate, major events (Pazarcik and Elbistan) that were part of the same devastating earthquake sequence in Turkey. Both caused over 2,600 casualties and intense shaking, highlighting the compounding disaster effect of a major mainshock followed quickly by a powerful aftershock.
        """)  

    st.write("""
    ## **12.Economic loss by continent**:
      - The Africa/Europe region has the highest percentage of high-loss events (7.64%). This suggests that when a significant earthquake occurs in this region (e.g., in Italy, Turkey, or Morocco), it is statistically more likely to result in substantial economic loss or fatalities compared to other regions.
      - This highlights a greater vulnerability in infrastructure and population exposure relative to the frequency of quakes.
      - Antarctica registered zero high-loss alerts (Percent High Loss Events: 0.0%). This is expected due to its extremely low population density and lack of complex human infrastructure.
      - North America (5.73%) and South America (3.40%) show moderate relative risk. This reflects active tectonic boundaries (Andes, San Andreas Fault) but also varying levels of preparedness and infrastructure resilience across the continents.
      - Asia/Oceania experienced by far the largest number of high-loss events (86 total), reflecting the intense seismic activity along the "Ring of Fire" and dense populations.
      - However, its percentage is relatively low (1.18%) because this region also experiences thousands of smaller, non-impactful quakes. 
      - The Ocean/Unspecified category has a very low percentage (1.13%). Most powerful oceanic earthquakes occur far from people, generating tsunamis that might hit land later, but the initial PAGER alert for the epicenter location is typically green or yellow because the immediate impact is minimal.
        """)

    st.write("""
    ## **13.Average economic loss by alert level**:
      - There is a clear positive correlation between average magnitude and the alert level.
      - Green alerts averaged M5.66. Yellow, Orange, and Red alerts progressively increased, with Red alerts averaging the highest magnitude (M6.69).
      - Depth is a Major Mitigation Factor , Green alerts had a significantly higher average depth of 61.82 km. Red, Orange, and Yellow alerts all clustered around shallow depths (15–22 km).
      - This strongly demonstrates that deep earthquakes are significantly less impactful to human life and infrastructure. An earthquake that is identical in magnitude can be a "Red Alert" if shallow or a "Green Alert" if deep because the energy dissipates before reaching the surface.
      - The primary difference between a yellow alert (potential regional impact) and a green alert (little to no impact) in this data is primarily depth. The yellow events averaged M6.0 at ~22 km deep, while green events averaged M5.6 at ~62 km deep. The 40 km depth difference is critical.
        """)

    st.write("""
    ## **14.Count of reviewed vs automatic earthquakes**:
      - The "automatic" status is the initial, rapid calculation generated by algorithms immediately after an earthquake occurs. The "reviewed" status means that a human seismologist has verified the location, magnitude, depth, and other parameters, or the data has passed through a robust automated quality control system that marks it as verified.
         """)

    st.write("""
    ## **15.Count of earthquakes by type**:
      - The inclusion of one landslide and one volcanic eruption event is notable.
      - These events usually do not produce the typical seismic P and S waves that standard earthquakes do.
        """)

    st.write("""
    ## **16.Count of earthquakes by data types**:
      - origin (location, time, depth) and phase-data (arrival times of seismic waves at stations). This confirms that every single entry in the database is a fully localized seismic event with raw data to back it up.
      - The moment-tensor data type appears for 4,907 events (about 46% of the total). This sophisticated data describes the physics of the fault rupture and is primarily calculated for earthquakes above a certain magnitude threshold ). The absence for other events means they were likely too small or too distant for a reliable calculation.
      - PAGER-related data types are only available for a subset of events (around 4,000 to 4,100) , i.e. ,shakemap (4,150) , losspager (4,011) , dyfi (Did You Feel It?) (4,071).
      - This confirms that the USGS only runs rapid impact assessments (like PAGER and ShakeMap) for earthquakes likely to be felt or cause damage .
      - Highly specific data types like finite-fault (75 events, calculation of the actual slip distribution on the fault plane) or shake-alert (22 events, specific early warning system data) are only generated for a tiny fraction of the largest and most complex earthquakes.
        """)

    st.write("""
    ## **17.Average RMS and Gap by continent**:
      - The RMS (Root-Mean-Square) value indicates the average consistency of the seismic wave arrival times. A lower number indicates better consistency and location accuracy.
      - All continents show very low average RMS values, clustering tightly between 0.71 and 0.79.
      - These low RMS values are an excellent sign of overall data quality. They confirm that for all reviewed events in this catalog, the physical models used to locate the earthquakes worked consistently well.
      - The Gap measures the largest empty wedge of coverage between monitoring stations around the epicenter. A lower number indicates better geometric coverage and accuracy.
      - Africa/Europe has the lowest average gap (46.6 degrees). A gap under 90 degrees is considered excellent coverage. This indicates dense local monitoring for the significant events that occurred in this region .
         """)

    st.write("""
    ## **18.Earthquakes with NST > 300**:
      - The number of stations used for analysis is more closely tied to the density of the regional network than the magnitude of the earthquake. The M5.4 in Japan used the most stations (619), while the largest quake (M7.2 in Alaska) used fewer stations (410), illustrating excellent Japanese local network coverage.
      - NST Does Not Directly Correlate with Magnitude , his suggests that the location and density of local/regional stations determines the NST count more than the energy released.
      - Earthquakes near dense networks (like Japan or highly monitored US regions) will always have higher NST counts. 
         """)

    st.write("""
    ## **19.Number of tsunamis per year**:
      - The year 2020 recorded the highest number of tsunami events (81), while 2024 was the quietest year with 62 recorded events.
         """)

    st.write("""
    ## **20.Count of earthquakes by alert level**:
      - The overwhelming majority of events (6,618) have a Missing alert status, meaning they were too small (M < 5.5) or too remote to even warrant a full impact calculation by the USGS PAGER system.
      - A green alert means the estimated economic loss is less than $1 million USD and fatalities are minimal. This strongly suggests that most significant earthquakes occur in remote oceanic or unpopulated land areas.
      - Red alerts (requiring international response) and Orange alerts (national impact) are extremely rare in the overall catalog, totaling only 53 events combined (24 red, 29 orange).
      - The yellow alert level (142 events) is the most frequent non-green alert. This represents the common scenario where an earthquake causes regional concern, with potential losses between $1 million and $100 million.
         """)

    st.write("""
    ## **21.Top 5 countries by average magnitude**:
      - Brazil has the highest average magnitude in this list (5.8). This is notable because Brazil sits on the stable South American continental craton and experiences relatively few earthquakes.
      - The high average likely means the country has experienced only a small number of events, which happened to be moderate-sized, skewing the average higher than seismically active areas that experience thousands of tiny quakes that lower the average.
      - Fiji is located in one of the most complex tectonic regions globally (the Tonga-Kermadec subduction system). Its average magnitude of 5.43 is consistent with frequent, moderate to strong seismic activity in that highly active zone.
         """)

    st.write("""
    ## **22. Regions with both shallow and deep earthquakes in the same month**:
      - The data overwhelmingly confirms that seismic activity in this catalog is concentrated along the boundaries of the Pacific Plate. The top recurring countries—Fiji, Japan, Indonesia, Papua New Guinea, and the Kermadec Islands—are all situated directly on or adjacent to major subduction zones.
      - Fiji appears more frequently in this list than any other location. This points to a highly complex and continuously active tectonic region, known for producing a wide range of earthquake depths and frequencies.
         """)

    st.write("""
    ## **23. Year-over-Year Growth Rate of Earthquakes**:
      - The data shows substantial year-to-year swings in the number of recorded earthquakes (likely M4.5+ or M5.5+), with growth rates ranging from a high of +54.08% in 2021 to a low of -21.94% in 2022.
      - This high volatility is typical of natural phenomena like earthquakes; the timing of one or two "great" (M8.0+) earthquake sequences in a given year can significantly alter the annual count compared to a quieter year.
      - The year 2021 saw the highest single-year count (2,211 events) and the largest growth rate (+54.08%), marking an unusually active period in global seismicity within this timeframe.
      - The year 2025 (data current as of December 2025) has experienced a strong +30.72% growth rate over 2024, reaching 1,970 events. This indicates that 2025 was a notably active year, approaching the high counts of 2021.
      - The data suggests a cycle of activity: a very active year (2021) is followed by a sharp drop in activity (2022), which then stabilizes for a year (2023) before ramping up again (2025). 

         """)

    st.write("""
    ## **24. Top 3 Seismically Active Regions:**
      - Both the "Macquarie Island region" and the area "west of Macquarie Island" demonstrate a balanced, high level of activity. They have relatively high average magnitudes (around M5.6), placing them highly in average magnitude rank (30th to 38th globally). 
      - Their moderate frequency ranks (43rd to 55th globally) indicate they are consistently active areas, producing reliably strong, intermediate-sized earthquakes in the Southern Ocean.
      - Panama sits just below the Macquarie regions in this analysis. It has a slightly lower average magnitude (M5.55) but a nearly identical frequency rank (42nd globally). 
      - This points to a different tectonic environment than Macquarie Island—likely a more consistent, moderate-level interaction between the Cocos, Nazca, and Caribbean plates that generates frequent M5.0+ events.
      - The "Combined Rank" effectively balances the two metrics.The insight here is that these specific regions are not global extremes (like the M8.0+ zones that would top the magnitude rank, or California/Japan which would top the frequency rank with M1.0+ events), but rather represent solid, persistent sources of significant global seismicity that require constant monitoring.
         """)

    st.write("""
    ## **25.Average depth of earthquakes near the equator (latitude between -5 and 5):**
      - Although all these countries are close to the equator, their average earthquake depths vary dramatically, ranging from 10 km in Panama to nearly 80 km in the Philippines. This indicates a variety of tectonic plate boundary interactions in the equatorial region.
      - Countries with high average depths, such as the Philippines (79.6 km) and Peru (65.9 km), are clearly dominated by active subduction zones. In these areas, one tectonic plate is forced beneath another, generating earthquakes that penetrate deep into the Earth's mantle.
      - Countries with very low average depths, such as Panama (10 km) and Unknown/Ocean (13.6 km), typically experience seismicity along shallow systems, such as mid-ocean ridges, transform faults, or continental rift zones, where ruptures are confined to the upper crust.
      - The list heavily features countries that are part of the Pacific "Ring of Fire" (Philippines, Indonesia, Papua New Guinea, Ecuador, Peru). The average depths confirm the complex and highly active nature of plate interactions in this belt.
      - Most countries cluster in the shallow-to-intermediate range (30 km to 60 km). This suggests that across the equatorial belt, the most common type of significant seismic activity is associated with ongoing processes where plates are starting to converge or diverge, but major deep-focus activity is localized to specific areas like the Philippines and Peru.
         """)

    st.write("""
    ## **26.Ratio of shallow to deep earthquakes by country:**
      - The most basic insight is that shallow earthquakes vastly outnumber deep earthquakes globally. All countries show a high ratio of shallow to deep events, confirming that most seismic activity occurs in the Earth's brittle upper crust.
      - Countries with the lowest ratios (most balanced mix of shallow and deep quakes)—Tonga, Indonesia, and the Kermadec Islands—are located in regions of intense, mature subduction where the oceanic plate sinks far into the mantle. A lower ratio in these areas confirms the presence of robust deep-focus seismicity.
      - Regions like New Zealand (highest ratio of 114:1) and Peru (113:1) have very active shallow fault systems or segments of subduction zones where deep activity is less common within this dataset's magnitude range.
      - The vast majority of oceanic earthquakes happen along mid-ocean ridges, which are extremely shallow. This is reflected in the high shallow-to-deep ratio for the Unknown/Ocean category (66:1).
      - Countries appearing lower down the list, like Romania and Kazakhstan (with deep counts of 0), are primarily continental regions where seismicity is almost exclusively confined to shallow crustal faults.
         """)

    st.write("""
    ## **27.Average magnitude difference between earthquakes that caused tsunamis and those that did not:**
      - The primary insight is the substantial difference in average magnitude. Earthquakes with associated tsunamis had an average magnitude of 6.14, while those without tsunamis averaged just 5.29. The difference of 0.85 magnitude units is highly significant.
      - The average magnitude for tsunami-generating events is right around the M6.0 to M6.5 threshold. This suggests that while M5.0-M6.0 quakes are common, it generally takes an M6.0+ event to displace enough water to be recorded as a tsunami (even a small, non-destructive one).
         """)

    st.write("""
    ## **28.Earthquakes with high gap and RMS values:**
      - Earthquakes with extremely high Gap values (e.g., 278 degrees in Hawaii and California, meaning stations were concentrated in one direction) still show surprisingly good RMS values (0.12 to 0.29). 
      - This suggests that while the geographical spread of stations was poor, the stations that did record the event had highly consistent arrival times. The location might be slightly biased in one direction, but the timing is reliable.
      - Earthquakes with very low Gap values (e.g., 8 degrees in the Kermadec Islands) confirm excellent station coverage around the epicenter, leading to the most robust and accurate location solutions.
      - The highest gaps are found in remote oceanic areas or offshore regions where stations are inherently sparse.
      - In contrast, events within robust regional networks (like those in California nc or Hawaii hv) still managed relatively low RMS values despite high gaps, showing the benefit of high-quality local instrumentation.
         """)

    st.write("""
    ## **29.Consecutive Earthquake Pairs within 1 Hour and 50 km:**
      - The majority of the location pairs are in known active tectonic regions: Puerto Rico, Kermadec Islands, Alaska, Mexico, Japan, and Tajikistan. This confirms that these types of clustered seismic events occur where tectonic stress is highest.
      - Multiple entries feature Puerto Rico with extremely short time differences (322s, 253s, 1004s, 97s), showing that the region experienced a sequence of rapid seismic activity in January 2020.
      - Most related events are extremely close geographically (Distance_KM is often single-digit numbers like 3.28 km, 2.2 km), as they occur on the same fault structure. The slightly larger distances (e.g., 29.42 km in Kermadec Islands) might indicate related quakes occurring on adjacent, secondary fault lines.
      - The final entry for Eritrea (S.No 1021) has a Distance_KM of 0. This suggests these two events occurred at the exact same location, likely indicating a magnitude jump or an almost simultaneous double rupture.
         """)

    st.write("""
    ## **30.Determine the regions with the highest frequency of deep-focus earthquakes (depth > 300 km):**
      - The area surrounding the Fiji Islands (including "south of the Fiji Islands" and "Fiji region") is the most frequent location for these extremely deep earthquakes. Multiple entries confirm this region's unique geological status as the premier location for deep-focus seismic activity on Earth.
          """)







# -------------------------------- PAGE 5: Creator Info --------------------------------
elif page == "Creator Info":
    st.title("👩‍💻 Creator of this Project")
    st.write("""
    **Developed by:** Guru Prakash S  
    **Skills:** Python, SQL, Data Analysis,Streamlit, Pandas ,matplotlib, seaborn  
    **GitHub:** [github.com/Guru Prakash S](https://github.com/dashboard)  
    """)



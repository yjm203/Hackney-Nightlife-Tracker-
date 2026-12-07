import re
import pandas as pd
import folium

# 1. Load cleaned dataset
df = pd.read_csv("clean_hackney.csv")
map_df = df.dropna(subset=["Latitude", "Longitude"]).copy()

# 2. Extract readable activities & hours from legal descriptions
def summarize_details(text):
    t = str(text)
    low = t.lower()

    activities = []
    if "sale by retail of alcohol" in low or "supply of alcohol" in low or "alcohol" in low:
        if "on and off" in low:
            activities.append("Alcohol (On & Off Premises)")
        elif "off the premises" in low:
            activities.append("Alcohol (Off-Sales)")
        elif "on the premises" in low:
            activities.append("Alcohol (On-Sales)")
        else:
            activities.append("Alcohol")
    if "recorded music" in low:
        activities.append("Recorded Music")
    if "live music" in low:
        activities.append("Live Music")
    if "late night refreshment" in low:
        activities.append("Late Night Refreshment")
    if "plays" in low or "films" in low or "dance" in low:
        activities.append("Performance / Film / Dance")
    if "review" in low:
        activities.append("Licence Review Hearing")

    hours = re.findall(
        r"\b\d{1,2}[:.]\d{2}\s*(?:to|-|–|and)\s*\d{1,2}[:.]\d{2}\b",
        t,
        flags=re.IGNORECASE,
    )
    unique_hours = list(dict.fromkeys(hours))
    return activities, unique_hours

# 3. Create map centered on Hackney
hackney_map = folium.Map(
    location=[51.545, -0.055],
    zoom_start=13,
    tiles="OpenStreetMap",
)

color_map = {
    "New Licence": "green",
    "Variation (Hours/Terms)": "blue",
    "Licence Review": "red",
    "Other": "gray",
}

shown_cols = {
    "Premises Name", "Premises Address 1", "Premises Address 2",
    "Postcode", "Clean Postcode", "Ward", "Applicant",
    "Details of Application", "Display Name", "Application Category",
    "Latitude", "Longitude",
}
extra_cols = [c for c in map_df.columns if c not in shown_cols]

# 4. Add clickable pins with structured popups
for _, row in map_df.iterrows():
    name = row.get("Display Name", "Unknown Venue")
    category = row.get("Application Category", "Other")
    postcode = row.get("Clean Postcode", "")
    ward = row.get("Ward", "")
    applicant = row.get("Applicant", "Not listed")
    details = str(row.get("Details of Application", ""))

    activities, hours = summarize_details(details)
    activities_html = ", ".join(activities) if activities else "See notice below"
    hours_html = f"<b>Hours Mentioned:</b> {', '.join(hours)}<br>" if hours else ""

    extra_html = ""
    for col in extra_cols:
        val = row.get(col, "")
        if pd.notna(val) and str(val).strip() != "":
            extra_html += f"<b>{col}:</b> {val}<br>"

    popup_html = f"""
    <div style="font-family: Arial, sans-serif; font-size: 13px; line-height: 1.45; max-height: 270px; overflow-y: auto; padding-right: 4px;">
        <div style="font-size: 15px; font-weight: bold; color: #111;">{name}</div>
        <div style="color: {color_map.get(category, '#555')}; font-weight: bold; margin-bottom: 8px;">{category}</div>

        <b>Applicant:</b> {applicant}<br>
        <b>Location:</b> {ward} ({postcode})<br>
        {extra_html}
        <hr style="border: 0; border-top: 1px solid #eee; margin: 8px 0;">

        <b>Activities:</b> {activities_html}<br>
        {hours_html}

        <details style="margin-top: 8px; color: #444;">
            <summary style="cursor: pointer; font-weight: bold; color: #0066cc;">Read full legal notice</summary>
            <div style="margin-top: 6px; font-size: 12px; color: #333;">{details}</div>
        </details>
    </div>
    """

    folium.CircleMarker(
        location=[row["Latitude"], row["Longitude"]],
        radius=7,
        color=color_map.get(category, "gray"),
        weight=2,
        fill=True,
        fill_opacity=0.85,
        popup=folium.Popup(popup_html, max_width=360),
        tooltip=f"{name} ({category})",
    ).add_to(hackney_map)

# 5. Plain-English Legend with live counts
counts = map_df["Application Category"].value_counts().to_dict()
n_new = counts.get("New Licence", 0)
n_var = counts.get("Variation (Hours/Terms)", 0)
n_rev = counts.get("Licence Review", 0)
n_oth = counts.get("Other", 0)

legend_html = f"""
<div id="hackney-legend" style="
    position: fixed;
    bottom: 25px;
    left: 25px;
    z-index: 9999;
    background-color: white;
    padding: 13px 15px;
    border: 1px solid #d0d7de;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.15);
    font-family: Arial, sans-serif;
    font-size: 12.5px;
    line-height: 1.45;
    max-width: 270px;
    color: #1f2328;
">
    <div style="font-size: 14px; font-weight: bold; margin-bottom: 2px;">
        Hackney Nightlife Licences
    </div>
    <div style="font-size: 11.5px; color: #57606a; margin-bottom: 10px;">
        Active council applications ({len(map_df)} mapped venues)
    </div>

    <div style="margin-bottom: 7px;">
        <span style="color: green; font-size: 14px;">●</span>
        <b>New Licence ({n_new})</b><br>
        <span style="color: #57606a; font-size: 11.5px; padding-left: 15px; display: inline-block;">
            New venue applying for alcohol/music
        </span>
    </div>

    <div style="margin-bottom: 7px;">
        <span style="color: blue; font-size: 14px;">●</span>
        <b>Hours or Rule Change ({n_var})</b><br>
        <span style="color: #57606a; font-size: 11.5px; padding-left: 15px; display: inline-block;">
            Existing venue changing hours or terms
        </span>
    </div>

    <div style="margin-bottom: 7px;">
        <span style="color: red; font-size: 14px;">●</span>
        <b>Licence Review ({n_rev})</b><br>
        <span style="color: #57606a; font-size: 11.5px; padding-left: 15px; display: inline-block;">
            Formal review over noise, safety or rules
        </span>
    </div>

    <div>
        <span style="color: gray; font-size: 14px;">●</span>
        <b>Other Notice ({n_oth})</b><br>
        <span style="color: #57606a; font-size: 11.5px; padding-left: 15px; display: inline-block;">
            Other minor or special applications
        </span>
    </div>

    <div style="margin-top: 10px; padding-top: 8px; border-top: 1px solid #eaeef2; font-size: 11px; color: #57606a;">
        Tip: Click any dot to see venue & hours.
    </div>
</div>
"""
hackney_map.get_root().html.add_child(folium.Element(legend_html))

# 6. Save interactive HTML map
hackney_map.save("hackney_licensing_map.html")
print(f"Map updated with {len(map_df)} mapped venues!")

# Hackney Nightlife Licensing Tracker

**[View the Live Interactive Map](https://yjm203.github.io/Hackney-Nightlife-Tracker-/)**

An interactive geospatial map tracking active premises licensing applications across the London Borough of Hackney (**Data Snapshot: December 2026**).

## Key Findings (December 2026)
- **Scale:** Geocoded and mapped **32 of 33** active premises licensing applications across Hackney (97% geocoding match rate).
- **Application Breakdown:** **16 New Licences** (48%), **14 Hours or Rule Changes** (42%), and **3 Licence Reviews** (9%).
- **Nightlife Hotspots:** Activity is tightly concentrated across four core nightlife wards—**Dalston**, **London Fields**, **Hackney Central**, and **Hoxton East and Shoreditch** (5 applications each), followed by **Stoke Newington** (3).
- **Compliance Spotlight:** Two of the borough's three formal **Licence Reviews** (*The BBE Store* and *The Dolphin*) are concentrated in **London Fields**, alongside *Shoreditch Food & Wine* in **Hoxton East and Shoreditch**.

## How It Was Built
- **Data Cleaning & Geocoding (`clean_data.py`):** Standardized postcodes, classified application types, and batch-geocoded venue coordinates using Python (`pandas`, `requests`) and the Postcodes.io API.
- **Interactive Mapping (`make_map.py`):** Parsed licensing activities and operating hours using Regex (`re`) and built an interactive OpenStreetMap visualization with custom popups and a plain-English legend using `folium`.
- **Exploratory Analysis (`stats.py`):** Summarized application categories, ward-level concentrations, and venues undergoing formal review.

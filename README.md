# Hackney Nightlife Licensing Tracker

**[View the Live Interactive Map](https://yjm203.github.io/Hackney-Nightlife-Tracker-/)**

An interactive geospatial map tracking active premises licensing applications across the London Borough of Hackney.

## What It Shows
- **New Licences:** New venues applying to sell alcohol or host live/recorded music.
- **Hours or Rule Changes:** Existing venues requesting extended hours or varied licence terms.
- **Licence Reviews:** Premises undergoing formal council review over noise, safety, or compliance concerns.

## How It Was Built
- **Data Cleaning & Geocoding (`clean_data.py`):** Standardized postcodes, classified application types, and batch-geocoded venue coordinates using Python (`pandas`, `requests`) and the Postcodes.io API.
- **Interactive Mapping (`make_map.py`):** Parsed licensing activities and operating hours using Regex (`re`) and built an interactive OpenStreetMap visualization with custom popups and a plain-English legend using `folium`.

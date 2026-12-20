# MargRakshak Synthetic Data Dictionary

All values are simulated and intended for software development, testing, and demonstration.

## Columns

| Column | Type | Description |
|---|---|---|
| `timestamp` | datetime string | Hourly timestamp in ISO format. |
| `date` | date string | Calendar date. |
| `year` | integer | Year. |
| `month` | integer | Month number. |
| `day` | integer | Day of month. |
| `day_of_week` | integer | Python weekday index, where Monday = 0. |
| `hour` | integer | Hour of day, 0 to 23. |
| `is_weekend` | integer | 1 if Saturday or Sunday, else 0. |
| `is_rush_hour` | integer | 1 during morning/evening congestion windows, else 0. |
| `location_id` | string | Synthetic junction or road-segment ID. |
| `location_name` | string | Synthetic Nagpur-style location label. |
| `zone` | string | Broad synthetic city zone. |
| `ward` | string | Synthetic ward label. |
| `latitude` | float | Simulated geographic latitude. |
| `longitude` | float | Simulated geographic longitude. |
| `road_type` | string | Road class such as arterial, local, ring_road, market_road. |
| `intersection_type` | string | Junction form such as signalized, roundabout, or four_way. |
| `lanes` | integer | Number of lanes. |
| `speed_limit_kmph` | integer | Synthetic posted speed limit. |
| `distance_to_police_station_km` | float | Simulated distance to nearest police station. |
| `distance_to_hospital_km` | float | Simulated distance to nearest hospital. |
| `weather_condition` | string | Simulated weather category. |
| `temperature_c` | float | Simulated temperature in Celsius. |
| `rainfall_mm` | float | Simulated rainfall during the hour. |
| `visibility_km` | float | Simulated visibility in kilometers. |
| `traffic_density_veh_per_hr` | integer | Simulated traffic volume per hour. |
| `avg_speed_kmph` | float | Simulated average traffic speed. |
| `congestion_index` | float | Density-to-capacity ratio, clipped to a practical range. |
| `accidents_count` | integer | Simulated accident count for the hour. |
| `breakdowns_count` | integer | Simulated vehicle breakdown count. |
| `incident_count` | integer | Aggregate incident count from accidents, breakdowns, and obstruction. |
| `violations_count` | integer | Simulated traffic violation count. |
| `road_obstruction_count` | integer | Simulated obstruction count from debris, stalls, blockage, etc. |
| `roadwork_flag` | integer | 1 when planned roadwork is active, else 0. |
| `public_event_flag` | integer | 1 when a local event is active, else 0. |
| `event_type` | string | Event category; `none` when inactive. |
| `police_required` | integer | Estimated police units needed for the location-hour. |
| `police_deployed` | integer | Simulated deployed police units. |
| `police_coverage_pct` | float | Deployment coverage relative to requirement. |
| `police_gap` | integer | Required minus deployed units. Negative means surplus deployment. |
| `risk_score` | float | Synthetic risk score from 0 to 100. |
| `risk_level` | string | Risk class derived from `risk_score`: low, moderate, high, critical. |

## Modeling notes

- `risk_score` is the most natural regression target.
- `risk_level` is suitable for classification.
- `traffic_density_veh_per_hr`, `avg_speed_kmph`, incidents, weather, and police coverage are intentionally correlated so a tree-based model can learn useful patterns.
- The generator includes seasonal weather, rush-hour waves, event spikes, roadwork windows, and redeployment behavior to make the dataset feel dynamic.


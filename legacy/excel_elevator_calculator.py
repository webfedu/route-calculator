import openpyxl
from geopy.distance import geodesic
import requests

def distance_haversine(lat1, lon1, lat2, lon2):
    return geodesic((lat1, lon1), (lat2, lon2)).km

def get_route_dist(lat1, lon1, lat2, lon2):
    url = f"http://router.project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}?overview=false"
    try:
        response = requests.get(url)
        data = response.json()
        if "routes" in data and len(data["routes"]) > 0:
            return round(data["routes"][0]["distance"] / 1000, 2)  # meters to km
    except:
        pass
    return distance_haversine(lat1, lon1, lat2, lon2)

def get_hrn_value(distance_km):
    return round(distance_km * 50, 2)  # умовний тариф

# Завантаження файлу
wb = openpyxl.load_workbook("testpy.xlsx")
sheet_farmers = wb["Господарства"]
sheet_elevators = wb["Елеватори"]

# Зчитування заголовків
headers_farmers = {cell.value: idx + 1 for idx, cell in enumerate(sheet_farmers[1])}
headers_elevators = {cell.value: idx + 1 for idx, cell in enumerate(sheet_elevators[1])}

# Назви колонок
col_coord_idx = headers_farmers["Координати"] - 1
col_cm_km_idx = headers_farmers["ЧМ, км"] - 1
col_cm_hrn_idx = headers_farmers["ЧМ, грн"] - 1

col_el1_name_idx = headers_farmers["Ел1, назва"] - 1
col_el1_dist_idx = headers_farmers["Ел1, км"] - 1
col_el1_hrn_idx = headers_farmers["Ел1, грн"] - 1
col_farm_el1_cm_idx = headers_farmers["ГЕл1ЧМ, грн"] - 1

col_el2_name_idx = headers_farmers["Ел2, назва"] - 1
col_el2_dist_idx = headers_farmers["Ел2, км"] - 1
col_el2_hrn_idx = headers_farmers["Ел2, грн"] - 1
col_farm_el2_cm_idx = headers_farmers["ГЕл2ЧМ, грн"] - 1

col_el3_name_idx = headers_farmers["Ел3, назва"] - 1
col_el3_dist_idx = headers_farmers["Ел3, км"] - 1
col_el3_hrn_idx = headers_farmers["Ел3, грн"] - 1
col_farm_el3_cm_idx = headers_farmers["ГЕл3ЧМ, грн"] - 1

col_coord_elev_idx = headers_elevators["Координати"] - 1
col_elev_names_idx = headers_elevators["Назва"] - 1
col_elev_price_total_idx = headers_elevators["НТВ"] - 1
col_cando_el_idx = headers_elevators["Пускають"] - 1

CM_lat, CM_lon = 47.8508, 35.1176  # ЧМ

# Обробка фермерів
for farmers_row in sheet_farmers.iter_rows(min_row=2):
    farm_coord_str = farmers_row[col_coord_idx].value
    if type(farm_coord_str) is not str or farm_coord_str.strip() == '':
        continue

    try:
        farm_lat, farm_lon = map(float, farm_coord_str.split(','))
    except:
        continue

    dist_to_CM = get_route_dist(farm_lat, farm_lon, CM_lat, CM_lon)
    farmers_row[col_cm_km_idx].value = dist_to_CM
    hrn_to_CM = get_hrn_value(dist_to_CM)
    farmers_row[col_cm_hrn_idx].value = hrn_to_CM

    valid_elevators = []
    for elevs_row in sheet_elevators.iter_rows(min_row=2):
        elevs_coord_str = elevs_row[col_coord_elev_idx].value
        if type(elevs_coord_str) is not str or elevs_coord_str == '' or elevs_row[col_cando_el_idx].value != 'так':
            continue
        try:
            elev_lat, elev_lon = map(float, elevs_coord_str.split(','))
        except:
            continue
        if elev_lat == 0 or elev_lon == 0:
            continue

        distance = distance_haversine(farm_lat, farm_lon, elev_lat, elev_lon)
        elev_name = elevs_row[col_elev_names_idx].value
        elev_price = float(elevs_row[col_elev_price_total_idx].value)
        valid_elevators.append((distance, elev_name, elev_price, elev_lat, elev_lon))

    valid_elevators.sort(key=lambda x: x[0])
    top3 = valid_elevators[:3]

    for i, (dist_straight, elev_name, elev_price, elev_lat, elev_lon) in enumerate(top3):
        dist_route = get_route_dist(farm_lat, farm_lon, elev_lat, elev_lon)
        hrn_to_el = get_hrn_value(dist_route)
        full_cost = hrn_to_el + elev_price

        if i == 0:
            farmers_row[col_el1_name_idx].value = elev_name
            farmers_row[col_el1_dist_idx].value = dist_route
            farmers_row[col_el1_hrn_idx].value = hrn_to_el
            farmers_row[col_farm_el1_cm_idx].value = full_cost
        elif i == 1:
            farmers_row[col_el2_name_idx].value = elev_name
            farmers_row[col_el2_dist_idx].value = dist_route
            farmers_row[col_el2_hrn_idx].value = hrn_to_el
            farmers_row[col_farm_el2_cm_idx].value = full_cost
        elif i == 2:
            farmers_row[col_el3_name_idx].value = elev_name
            farmers_row[col_el3_dist_idx].value = dist_route
            farmers_row[col_el3_hrn_idx].value = hrn_to_el
            farmers_row[col_farm_el3_cm_idx].value = full_cost

# Зберегти зміни
wb.save("testpy.xlsx")
print("Готово! Збережено як testpy.xlsx")

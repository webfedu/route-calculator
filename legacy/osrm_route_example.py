import requests
import time
import openpyxl


# Координати: Львів -> Київ
start_lat, start_lon  = 50.12728380300644, 27.495415507186067
end_lat, end_lon = 50.17242601767893, 27.06371017446992

url = f"https://router.project-osrm.org/route/v1/driving/{start_lon},{start_lat};{end_lon},{end_lat}?overview=false"

response = requests.get(url)
data = response.json()

# Отримати дистанцію та час
route = data['routes'][0]
distance_m = route['distance']
duration_s = route['duration']

# Перевести у зручний формат
distance_km = distance_m / 1000
duration_min = duration_s / 60

print(f"Відстань: {distance_km:.2f} км")
print(f"Час у дорозі: {duration_min:.1f} хв")

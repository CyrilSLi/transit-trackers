import requests as r, threading, time

headers = {
    "Referrer": "https://live.goswift.ly/",
    "Host": "api.goswift.ly",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest",
    "Authorization": "a083dc68622b251fd4fa2a63e055c3c9"
}
models = ( # Update from and/or contribute to the CPTDB Wiki

    (131, 140, "LF 40'"),
    (141, 150, "LF 40'"),
    (151, 160, "LF 40'"),
    (161, 166, "LF 40'"),
    (1501, 1501, "Trolley"),
    (1800, 1809, "LF 40'"),
    (1810, 1816, "BE40"),
    (1901, 1901, "Trolley"),
    (2000, 2005, "LF 40'"),
    (2006, 2009, "LF 35'"),
    (2101, 2101, "Streetcar"),
    (2300, 2310, "BRT+ 40'"),
    (2500, 2508, "BRT+ 40'")

)

models = {k: v for start, end, v in models for k in range(start, end + 1)}
routes = r.get("https://api.goswift.ly/info/duluth-transit/routes?verbose=true", headers=headers).json()["data"]["routes"]

vehicles = {}
def get_line(route):
    global vehicles
    for v in r.get(f"https://api.goswift.ly/real-time/duluth-transit/vehicles?route={route['id']}&requestTime={time.time_ns() // 1000000}", headers=headers).json()["data"]["vehicles"]:
        vehicles[int(v["id"])] = f"{v['routeShortName']} {v['headsign']}"
    print("*", end="", flush=True)

threads = [threading.Thread(target=get_line, args=(route,)) for route in routes]
for t in threads:
    t.start()
while any(t.is_alive() for t in threads):
    time.sleep(0.1)

print("\nBus    Model      Route\n" + "\n".join(f'{str(k).ljust(7)}{models.get(k, "N/A").ljust(11)}{v}' for k, v in sorted(vehicles.items())))
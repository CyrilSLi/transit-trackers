import html, requests as r

headers = {
    "Referrer": "https://umn.rider.peaktransit.com/",
    "Host": "api.peaktransit.com",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest"
}

routes = r.get("https://api.peaktransit.com/v5/index.php?app_id=_RIDER&key=c620b8fe5fdbd6107da8c8381f4345b4&controller=route2&action=list&agencyID=88", headers=headers).json()["routes"]
routes = {i["routeID"]: i["longName"] for i in routes}
vehicles = r.get("https://api.peaktransit.com/v5/index.php?app_id=_RIDER&key=c620b8fe5fdbd6107da8c8381f4345b4&controller=vehicles2&action=list&agencyID=88", headers=headers).json()["vehicles"]
max_model_len = max(len(html.unescape(i["vehicleType"])) for i in vehicles)

print(f"\nBus   Model{" " * (max_model_len - 3)}Route\n" + "\n".join(f'{i["vehicleName"].ljust(6)}{html.unescape(i["vehicleType"]).ljust(max_model_len + 2)}{routes.get(i["routeID"], "N/A")}' for i in vehicles))
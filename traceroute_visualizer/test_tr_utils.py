from traceroute_utils import perform_traceroute, geo_resolve

def printDetails(ip):
    res = DbIpCity.get(ip, api_key="free")
    print(f"IP Address: {res.ip_address}")
    print(f"Location: {res.city}, {res.region}, {res.country}")
    print(f"Coordinates: (Lat: {res.latitude}, Lng: {res.longitude})")

def traceroute(host: str):
    hops = perform_traceroute(host)
    #hops = geo_resolve(hops)
    printDetails(hop["ip"])
    return hops


h=traceroute("google.com")
print (h)

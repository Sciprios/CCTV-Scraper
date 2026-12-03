from urllib.request import urlopen
import json

urls = [
    "https://thecfh.org/bristolavon.php",
    "https://thecfh.org/brueaxe.php",
    "https://thecfh.org/parretttonewsom.php",
    "https://thecfh.org/tidal.php"]

sites = {}

for url in urls:
    sites[url] = {}
    with urlopen(url) as response:
        if response.status != 200:
            print(f"    Error: {response.status}")
        # Extract image URL
        body = response.read()
    start = 0
    end = 1
    while True:
        # Find the start of the next site
        start = body.find(b'campath=sites/', end)
        if start == -1:
            break
        else:
            # Get the end of the site
            end = body.find(b'/&name=', start)
            contents = str(body[start:end], 'utf-8')
            contents = contents.split("/")
            site_name = contents[1]
            camera_name = contents[2]
            print(f"Found site: {site_name}, camera: {camera_name}")
            if len(site_name) > 45 or len(camera_name) > 5:
                print(f"Error: Site/camera name is too long: {site_name}")
                continue
            # Check if the site already exists in the list
            if site_name not in sites[url]:
                sites[url][site_name] = []
            # Add the camera to the site
            sites[url][site_name].append(camera_name) 

with open("camera_sites.json", "w") as f:
    json.dump(sites, f, indent=4)
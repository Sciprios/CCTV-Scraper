from urllib.request import urlopen
from google.cloud import storage
import datetime
import requests
import json
import os
import argparse

def upload_blob( source_file_name=None, destination_blob_name=None):
    """Uploads a file to the bucket."""
    if source_file_name is None or destination_blob_name is None:
        print("Source file name and destination blob name must be provided.")
        return

    storage_client = storage.Client()
    bucket = storage_client.bucket(BUCKET_NAME)
    blob = bucket.blob(destination_blob_name)

    try:
        blob.upload_from_filename(source_file_name, if_generation_match=0)
    except Exception as e:
        print(f"File already exists {destination_blob_name}.. Skipping")

SITE_URL = "https://thecfh.org/"
IMAGE_FOLDER = "./images/"
PROJECT_ID = ""
BUCKET_NAME = ""

def download_image(img_url, file_name):
    #print(f"##### Downloading new image: {file_name}")
    image_data = requests.get(img_url).content
    with open(file_name, "wb") as f:
        f.write(image_data)

def check_sites(origins):
    print("--------------------------------------------------")
    print("Current time: " + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("Performing check...")
    for origin in origins:
        for site in origins[origin]:
            #print(f"## Checking site: {site}")
            for camera in origins[origin][site]:
                #print(f"#### Checking camera: {camera}")
                url = f"https://thecfh.org/common/gallerylatestpic.php?campath=sites/{site}/{camera}/"
                with urlopen(url) as response:
                    if response.status != 200:
                        print(f"    Error: {response.status}")
                        continue
                    # Extract image URL
                    body = response.read()
                    start = body.find(b'<img src="')
                    end = body.find(b'"', start + 10)
                    img = SITE_URL + str(body[start+2 + 10:end], 'utf-8')
                    image_name = img.split('/')[-1]
                    # Setup image file name to check if it already exists
                    file_name = f"./{site}_{camera}_{image_name}"
                    if not os.path.exists(file_name):
                        try:
                            # Download image
                            download_image(img, file_name)
                            # Upload the image to GCS
                            try:
                                upload_blob(source_file_name=file_name, destination_blob_name=f"{site}/{camera}/{image_name}")
                            except Exception as e:
                                print(f"##### Error uploading image ({file_name}): {e}")
                            os.remove(file_name)
                        except Exception as e:
                            print(f"##### Error downloading image ({file_name}): {e}")
                        
    print("Current time: " + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("Finished checking all sites.")
    print("--------------------------------------------------")

def main():
    with open('camera_sites.json') as json_file:
        origins = json.load(json_file)
    check_sites(origins)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("project_id", help="Your Google Cloud Project ID.")
    parser.add_argument("bucket_name", help="Your Google Cloud Storage Bucket Name.")

    args = parser.parse_args()

    PROJECT_ID = args.project_id
    BUCKET_NAME = args.bucket_name

    main()
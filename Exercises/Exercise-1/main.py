import requests
from pathlib import Path
from zipfile import ZipFile

download_uris = [
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2018_Q4.zip",
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2019_Q1.zip",
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2019_Q2.zip",
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2019_Q3.zip",
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2019_Q4.zip",
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2020_Q1.zip",
    "https://divvy-tripdata.s3.amazonaws.com/Divvy_Trips_2220_Q1.zip",
]


def main():
    downloads = Path("downloads")
    downloads.mkdir(parents=True, exist_ok=True)
    for uri in download_uris:
        path = downloads / Path(uri).name
        csv = path.with_suffix(".csv")
        if csv.exists():
            print(f"{csv.name} already exists. Skipping download.")
            continue
        print(f"Downloading {uri}...")
        with requests.get(uri, stream=True, timeout=20) as r:
            if r.status_code != 200:
                print(f"Failed to download {uri}. Status code: {r.status_code}")
                continue
            part = path.with_suffix(".zip.part")
            with open(part, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        part.replace(path)
    for file in downloads.glob("*.zip"):
        print(f"Processing {file}...")
        with ZipFile(file, "r") as zip_ref:
            for info in zip_ref.infolist():
                if info.filename.endswith(".csv") and not info.filename.startswith("__MACOSX"):
                    print(f"Extracting {info.filename}...")
                    zip_ref.extract(info, downloads)
    for file in downloads.glob("*.zip"):
        print(f"Deleting {file}...")
        file.unlink()


if __name__ == "__main__":
    main()
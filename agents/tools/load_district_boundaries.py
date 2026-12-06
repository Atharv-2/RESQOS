
import os
import json
import urllib.request
import urllib.error
import ssl
import certifi

import psycopg
from dotenv import load_dotenv

load_dotenv()

ADM1_URL = (
    "https://www.geoboundaries.org/api/current/"
    "gbOpen/IND/ADM1/"
)

ADM2_URL = (
    "https://www.geoboundaries.org/api/current/"
    "gbOpen/IND/ADM2/"
)

TABLE_NAME = "public.uttarakhand_district_boundaries"

SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())

REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json"
}


def get_db_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "resqos"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD")
    )


def fetch_json(url, timeout=120):
    request = urllib.request.Request(
        url,
        headers=REQUEST_HEADERS
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=timeout,
            context=SSL_CONTEXT
        ) as response:
            return json.loads(response.read().decode("utf-8"))

    except urllib.error.HTTPError as error:
        print(f"HTTP error {error.code}: {url}")
        raise

    except urllib.error.URLError as error:
        print(f"Connection error: {error.reason}")
        raise


def fetch_boundary_level(api_url, level_name):
    print(f"\nFetching {level_name} metadata...")

    metadata = fetch_json(api_url)

    if isinstance(metadata, list):
        if not metadata:
            raise RuntimeError(f"No {level_name} metadata returned.")
        metadata = metadata[0]

    download_url = metadata.get("simplifiedGeometryGeoJSON")

    if not download_url:
        raise RuntimeError(
            f"{level_name} GeoJSON download URL not found."
        )

    print(f"Downloading {level_name} geometries...")

    geojson = fetch_json(download_url)

    if not geojson.get("features"):
        raise RuntimeError(f"No {level_name} features found.")

    return geojson


def get_uttarakhand_geometry(adm1_geojson):
    print("\nIdentifying Uttarakhand state boundary...")

    for feature in adm1_geojson.get("features", []):
        properties = feature.get("properties", {})
        state_name = str(properties.get("shapeName", "")).strip()

        if state_name.lower() == "uttarakhand":
            geometry = feature.get("geometry")

            if geometry:
                print("Uttarakhand state boundary found.")
                return geometry

    print("Available state names:")

    for feature in adm1_geojson.get("features", []):
        properties = feature.get("properties", {})
        print("-", properties.get("shapeName"))

    raise RuntimeError("Uttarakhand state boundary not found.")


def load_boundaries():
    # Fetch both administrative levels.
    adm1_geojson = fetch_boundary_level(ADM1_URL, "ADM1")
    adm2_geojson = fetch_boundary_level(ADM2_URL, "ADM2")

    print("\nTotal Indian states:", len(adm1_geojson["features"]))
    print("Total Indian districts:", len(adm2_geojson["features"]))

    # Find Uttarakhand's state polygon.
    state_geometry = get_uttarakhand_geometry(adm1_geojson)
    state_geometry_json = json.dumps(state_geometry)

    # Keep only district features that have geometry.
    district_features = []

    for feature in adm2_geojson["features"]:
        properties = feature.get("properties", {})
        district_name = str(
            properties.get("shapeName", "")
        ).strip()

        geometry = feature.get("geometry")

        if district_name and geometry:
            district_features.append({
                "name": district_name,
                "geometry": geometry
            })

    print("\nDistrict polygons ready:", len(district_features))

    conn = get_db_connection()

    try:
        with conn:
            with conn.cursor() as cur:

                cur.execute("""
                    CREATE TABLE IF NOT EXISTS
                    public.uttarakhand_district_boundaries (
                        district_name TEXT PRIMARY KEY,
                        geom geometry(MULTIPOLYGON, 4326)
                    );
                """)

                # Replace only after both datasets are downloaded
                # and Uttarakhand's geometry is identified.
                cur.execute("""
                    TRUNCATE TABLE
                    public.uttarakhand_district_boundaries;
                """)

                inserted = 0

                for item in district_features:
                    geometry_json = json.dumps(item["geometry"])

                    cur.execute("""
                        WITH district AS (
                            SELECT
                                ST_Multi(
                                    ST_CollectionExtract(
                                        ST_MakeValid(
                                            ST_SetSRID(
                                                ST_GeomFromGeoJSON(%s),
                                                4326
                                            )
                                        ),
                                        3
                                    )
                                )::geometry(MULTIPOLYGON, 4326) AS geom
                        ),
                        state AS (
                            SELECT
                                ST_MakeValid(
                                    ST_SetSRID(
                                        ST_GeomFromGeoJSON(%s),
                                        4326
                                    )
                                ) AS geom
                        )
                        INSERT INTO
                        public.uttarakhand_district_boundaries
                        (district_name, geom)
                        SELECT %s, district.geom
                        FROM district, state
                        WHERE ST_Covers(
                            state.geom,
                            ST_PointOnSurface(district.geom)
                        )
                        ON CONFLICT (district_name)
                        DO UPDATE SET geom = EXCLUDED.geom;
                    """, (
                        geometry_json,
                        state_geometry_json,
                        item["name"]
                    ))

                    inserted += cur.rowcount

                cur.execute("""
                    SELECT district_name
                    FROM public.uttarakhand_district_boundaries
                    ORDER BY district_name;
                """)

                districts = cur.fetchall()

        print("\nSuccessfully loaded Uttarakhand districts:")

        for district in districts:
            print("-", district[0])

        print("\nTotal districts loaded:", len(districts))

    finally:
        conn.close()


if __name__ == "__main__":
    load_boundaries()

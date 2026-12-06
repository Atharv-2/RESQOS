# import rasterio
# from rasterio.warp import transform
# from langchain_core.tools import tool


# SLOPE_RASTER = r"C:\Users\himap\OneDrive\Documents\qgis\uttarakhand_slope_final.tif"

# @tool
# def get_slope(latitude: float, longitude: float):
#     """
#     Get terrain slope in degrees for a given latitude and longitude.
#     """

#     with rasterio.open(SLOPE_RASTER) as src:

#         # Convert WGS84 coordinates to the raster CRS
#         x, y = transform(
#             "EPSG:4326",
#             src.crs,
#             [longitude],
#             [latitude]
#         )

#         # Get the raster row and column
#         row, col = src.index(x[0], y[0])

#         # Check whether the location is inside the raster
#         if (
#             row < 0
#             or row >= src.height
#             or col < 0
#             or col >= src.width
#         ):
#             return {
#                 "latitude": latitude,
#                 "longitude": longitude,
#                 "slope_degrees": None,
#                 "message": "Location is outside the slope raster."
#             }

#         # Read slope value
#         slope_value = src.read(
#             1,
#             window=((row, row + 1), (col, col + 1))
#         )[0, 0]

#         # Handle NoData
#         if src.nodata is not None and slope_value == src.nodata:
#             return {
#                 "latitude": latitude,
#                 "longitude": longitude,
#                 "slope_degrees": None,
#                 "message": "No slope data available at this location."
#             }

#         return {
#             "latitude": latitude,
#             "longitude": longitude,
#             "slope_degrees": round(float(slope_value), 2)
#         }


# if __name__ == "__main__":

#     result = get_slope.invoke({
#         "latitude": 30.3165,
#         "longitude": 78.0322
#     })

#     print("\n--- SLOPE ---")
#     print(result)


import os
import rasterio
from rasterio.warp import transform
from langchain_core.tools import tool
from dotenv import load_dotenv

load_dotenv()

# Read raster path from environment variables
SLOPE_RASTER = os.getenv("SLOPE_RASTER")


@tool
def get_slope(latitude: float, longitude: float):
    """
    Get terrain slope in degrees for a given
    latitude and longitude.
    """

    if not SLOPE_RASTER or not os.path.isfile(SLOPE_RASTER):
        return {
            "latitude": latitude,
            "longitude": longitude,
            "slope_degrees": None,
            "message": "Slope raster is unavailable."
        }

    with rasterio.open(SLOPE_RASTER) as src:

        x, y = transform(
            "EPSG:4326",
            src.crs,
            [longitude],
            [latitude]
        )

        row, col = src.index(x[0], y[0])

        if (
            row < 0 or row >= src.height
            or col < 0 or col >= src.width
        ):
            return {
                "latitude": latitude,
                "longitude": longitude,
                "slope_degrees": None,
                "message": "Location is outside the slope raster."
            }

        slope_value = src.read(
            1,
            window=((row, row + 1), (col, col + 1))
        )[0, 0]

        if (
            src.nodata is not None
            and slope_value == src.nodata
        ):
            return {
                "latitude": latitude,
                "longitude": longitude,
                "slope_degrees": None,
                "message": "No slope data available at this location."
            }

        return {
            "latitude": latitude,
            "longitude": longitude,
            "slope_degrees": round(float(slope_value), 2)
        }
    
if __name__ == "__main__":

    result = get_slope.invoke({
        "latitude": 30.3165,
        "longitude": 78.0322
    })

    print("\n--- SLOPE ---")
    print(result)
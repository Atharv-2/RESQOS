
# from fastapi import FastAPI, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel, Field
# import traceback
# import time

# from agents.monitoring.weather_agent import check_rainfall_threshold
# from agents.monitoring.risk_agent import assess_risk


# # Initialize FastAPI
# app = FastAPI(
#     title="RESQOS API",
#     description="AI-Powered Disaster Risk Assessment and Preparedness System",
#     version="1.0.0"
# )


# # Allow frontend requests
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=False,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# # Request model
# class LocationRequest(BaseModel):
#     location: str = Field(..., min_length=1)
#     latitude: float = Field(..., ge=-90, le=90)
#     longitude: float = Field(..., ge=-180, le=180)


# # Health check
# @app.get("/")
# def root():
#     return {
#         "message": "Welcome to RESQOS API",
#         "status": "running"
#     }


# @app.get("/health")
# def health():
#     return {
#         "status": "healthy"
#     }


# # Risk assessment endpoint
# @app.post("/api/assess-risk")
# def assess_location(request: LocationRequest):

#     request_started = time.perf_counter()

#     try:
#         region = {
#             "name": request.location,
#             "latitude": request.latitude,
#             "longitude": request.longitude
#         }

#         # Step 1: Weather assessment
#         weather_started = time.perf_counter()

#         weather_result = check_rainfall_threshold(region)

#         weather_time = time.perf_counter() - weather_started

#         print(f"Weather processing time: {weather_time:.2f} seconds")

#         # Step 2: AI-powered risk assessment
#         ai_started = time.perf_counter()

#         risk_result = assess_risk(weather_result)

#         ai_time = time.perf_counter() - ai_started

#         print(f"AI risk assessment time: {ai_time:.2f} seconds")

#         # Step 3: Extract agent messages
#         messages = risk_result.get("messages", [])

#         agent_response = []

#         for message in messages:
#             content = getattr(message, "content", None)

#             if content:
#                 agent_response.append({
#                     "role": getattr(message, "type", "unknown"),
#                     "content": content
#                 })

#         total_time = time.perf_counter() - request_started

#         print(f"Total API processing time: {total_time:.2f} seconds")
#         print("-----------------------------------")

#         return {
#             "success": True,
#             "location": request.location,
#             "weather": weather_result,
#             "risk_assessment": agent_response,
#             "processing_time_seconds": round(total_time, 2)
#         }

#     except Exception as e:
#         print("RESQOS API Error:")
#         traceback.print_exc()

#         raise HTTPException(
#             status_code=500,
#             detail=f"Risk assessment failed: {str(e)}"
#         )




from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from datetime import datetime, timezone
import traceback
import time

from agents.monitoring.weather_agent import (
    check_rainfall_threshold,
    monitor_all_locations
)

from agents.monitoring.risk_agent import assess_risk

# Resources module
from agents.tools.resources import (
    get_resource_summary,
    get_resource_districts,
    get_district_resources
)


# Initialize FastAPI
app = FastAPI(
    title="RESQOS API",
    description="AI-Powered Disaster Risk Assessment and Preparedness System",
    version="1.1.0"
)


# Allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request model
class LocationRequest(BaseModel):
    location: str = Field(..., min_length=1)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


# --------------------------------------------------
# BASIC API ROUTES
# --------------------------------------------------

# Health check
@app.get("/")
def root():
    return {
        "message": "Welcome to RESQOS API",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# --------------------------------------------------
# STATEWIDE WEATHER MONITORING
# --------------------------------------------------

@app.get("/api/monitoring")
def get_statewide_monitoring():

    request_started = time.perf_counter()

    try:
        monitoring_result = monitor_all_locations()

        total_time = time.perf_counter() - request_started

        monitoring_result["success"] = (
            monitoring_result["failed_locations"] == 0
        )

        monitoring_result["status"] = (
            "success"
            if monitoring_result["failed_locations"] == 0
            else "partial"
        )

        monitoring_result["monitored_at"] = (
            datetime.now(timezone.utc).isoformat()
        )

        monitoring_result["processing_time_seconds"] = round(
            total_time, 2
        )

        print("\n--- RESQOS STATEWIDE MONITORING API ---")
        print(
            "Successful locations:",
            monitoring_result["successful_locations"]
        )
        print(
            "Failed locations:",
            monitoring_result["failed_locations"]
        )
        print(f"Processing time: {total_time:.2f} seconds")
        print("--------------------------------------")

        return monitoring_result

    except Exception as e:
        print("RESQOS Monitoring API Error:")
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"Statewide monitoring failed: {str(e)}"
        )


# --------------------------------------------------
# INDIVIDUAL RISK ASSESSMENT
# --------------------------------------------------

@app.post("/api/assess-risk")
def assess_location(request: LocationRequest):

    request_started = time.perf_counter()

    try:
        region = {
            "name": request.location,
            "latitude": request.latitude,
            "longitude": request.longitude
        }

        # Step 1: Weather assessment
        weather_started = time.perf_counter()

        weather_result = check_rainfall_threshold(region)

        weather_time = time.perf_counter() - weather_started

        print(f"Weather processing time: {weather_time:.2f} seconds")

        # Step 2: AI-powered risk assessment
        ai_started = time.perf_counter()

        risk_result = assess_risk(weather_result)

        ai_time = time.perf_counter() - ai_started

        print(f"AI risk assessment time: {ai_time:.2f} seconds")

        # Step 3: Extract agent messages
        messages = risk_result.get("messages", [])

        agent_response = []

        for message in messages:
            content = getattr(message, "content", None)

            if content:
                agent_response.append({
                    "role": getattr(message, "type", "unknown"),
                    "content": content
                })

        total_time = time.perf_counter() - request_started

        print(f"Total API processing time: {total_time:.2f} seconds")
        print("-----------------------------------")

        return {
            "success": True,
            "location": request.location,
            "weather": weather_result,
            "risk_assessment": agent_response,
            "processing_time_seconds": round(total_time, 2)
        }

    except Exception as e:
        print("RESQOS API Error:")
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"Risk assessment failed: {str(e)}"
        )


# --------------------------------------------------
# RESOURCES API
# --------------------------------------------------

# 1. Live resource summary
@app.get("/api/resources/summary")
def resources_summary():

    try:
        summary = get_resource_summary()

        return {
            "success": True,
            "summary": summary
        }

    except Exception as e:
        print("Resources Summary API Error:")
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch resource summary: {str(e)}"
        )


# 2. Available districts
@app.get("/api/resources/districts")
def resources_districts():

    try:
        districts = get_resource_districts()

        return {
            "success": True,
            "districts": districts
        }

    except Exception as e:
        print("Resources Districts API Error:")
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch districts: {str(e)}"
        )


# 3. District-wise resources
@app.get("/api/resources/district/{district_name}")
def resources_by_district(district_name: str):

    try:
        available_districts = get_resource_districts()

        matched_district = next(
            (
                district for district in available_districts
                if district.lower() == district_name.lower()
            ),
            None
        )

        if not matched_district:
            raise HTTPException(
                status_code=404,
                detail="District not found"
            )

        resources = get_district_resources(matched_district)

        return {
            "success": True,
            "resources": resources
        }

    except HTTPException:
        raise

    except Exception as e:
        print("District Resources API Error:")
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch district resources: {str(e)}"
        )

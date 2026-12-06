import os
import json
import time
from langchain_core.tools import StructuredTool
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.agents import create_agent

from agents.monitoring.weather_agent import check_rainfall_threshold
from agents.config.regions import REGIONS

from agents.tools.elevation import get_elevation
from agents.tools.slope import get_slope
from agents.tools.river import (
    get_nearby_waterways,
    get_nearest_waterway_distance
)
from agents.tools.hospital import get_nearby_hospitals
from agents.tools.police import get_nearby_police_stations
from agents.tools.shelter import get_nearby_emergency_points


# Load environment variables
load_dotenv()


# Initialize LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)


# Convert all tool outputs into JSON strings
def make_string_tool(original_tool):

    def wrapped_tool(**kwargs):
        started = time.perf_counter()

        try:
            result = original_tool.invoke(kwargs)

            return json.dumps(
                result,
                default=str,
                ensure_ascii=False
            )

        finally:
            elapsed = time.perf_counter() - started

            print(
                f"[TOOL TIMING] {original_tool.name}: "
                f"{elapsed:.2f} seconds"
            )

    return StructuredTool.from_function(
        func=wrapped_tool,
        name=original_tool.name,
        description=original_tool.description,
        args_schema=original_tool.args_schema
    )


# Tools available to the agent
original_tools = [
    get_elevation,
    get_slope,
    get_nearby_waterways,
    get_nearest_waterway_distance,
    get_nearby_hospitals,
    get_nearby_police_stations,
    get_nearby_emergency_points
]

# Register normalized tools
tools = [
    make_string_tool(tool)
    for tool in original_tools
]


# Agent instructions
system_prompt = """
You are the RESQOS environmental risk assessment agent
for Uttarakhand.

Assess heavy-rainfall and flood-related environmental hazards
using supplied weather information and geographical tools.

AVAILABLE TOOLS:
- get_elevation: Returns elevation in metres.
- get_slope: Returns terrain slope in degrees.
- get_nearby_waterways: Finds mapped nearby waterways.
- get_nearest_waterway_distance: Returns nearest waterway and distance.
- get_nearby_hospitals: Finds nearby hospitals.
- get_nearby_police_stations: Finds nearby police stations.
- get_nearby_emergency_points: Finds emergency points.

ASSESSMENT RULES:

1. RAINFALL
- Compare forecast rainfall with the supplied threshold.
- Clearly state whether the threshold is breached.
- Rainfall below the threshold generally indicates LOW hazard
  unless other geographical evidence suggests concern.
- A threshold breach does not automatically mean HIGH risk.

2. TERRAIN
- Report actual elevation and slope values when available.
- Treat elevation as geographical context.
- Treat slope as terrain and runoff context.
- Do not invent safety thresholds or classifications.

3. WATERWAYS
- Report the nearest mapped waterway and its actual distance.
- Distinguish nearest-waterway results from waterways within
  the search radius.
- Missing information does not prove that no waterway exists.
- Distance from a river does not prove that flooding is impossible.

4. EMERGENCY RESOURCES
- Report actual hospital, police station and emergency-point counts.
- Count records returned by their respective tools.
- Do not estimate, invent or duplicate counts.
- If a tool returns an empty list, report zero.
- If a tool fails, report the count as unavailable.
- Mention facility names only when returned by the tools.
- Emergency resources must not affect the environmental risk level.

5. DATA ACCURACY
- Use actual tool outputs and supplied weather values.
- Never invent values, distances, counts or observations.
- Distinguish unavailable information from a measured zero.
- Identify important missing datasets when relevant, including
  floodplain maps, drainage density, land use, soil properties,
  historical flood extent and rainfall intensity-duration data.

6. RISK CLASSIFICATION

LOW:
Rainfall is below the supplied threshold and no other strong
geographical evidence of elevated hazard is identified.

MODERATE:
Rainfall and available geographical evidence indicate
meaningful environmental exposure or runoff potential.

HIGH:
Rainfall substantially exceeds the threshold and available
geographical evidence indicates significant flood or runoff exposure.

Do not assign a risk level without supporting evidence.
LOW does not mean zero risk.
Do not generate numerical risk scores.

REQUIRED RESPONSE FORMAT:

**Risk level:** LOW / MODERATE / HIGH

**Main environmental factors**
- Forecast rainfall.
- Rainfall threshold.
- Threshold breached.
- Elevation and slope when available.

**Waterway exposure**
- Nearest mapped waterway and distance.
- Nearby waterway information when available.

**Available emergency resources**
- Hospitals: actual count.
- Police stations: actual count.
- Emergency points: actual count.

**Data limitations**
- Missing geographical datasets that could improve assessment.

**Reasoning**
- Brief explanation of the assigned risk level based on
  actual environmental evidence.

Keep the response concise, professional and factual.
This is a preliminary environmental hazard assessment,
not a guarantee of safety.
"""

# Create the agent
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_prompt
)


def assess_risk(weather_result):
    """
    Send live weather information to the Risk Assessment Agent.
    """

    message = f"""
Assess the following heavy-rainfall situation:

Region: {weather_result["region"]}
Latitude: {weather_result["latitude"]}
Longitude: {weather_result["longitude"]}
Forecast rainfall: {weather_result["rainfall"]} mm
Rainfall threshold: {weather_result["threshold"]} mm
Threshold breached: {weather_result["breached"]}

Use your reasoning to determine whether additional geographic
information is necessary.

Use the available tools when they provide useful information.
"""


    result = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": message
            }
        ]
    })

    return result


if __name__ == "__main__":

    # Select the region to monitor
    region = next(
        region for region in REGIONS
        if region["name"] == "Dehradun"
    )


    # Get LIVE weather data from Open-Meteo
    print("\nFetching live weather data...\n")

    weather_result = check_rainfall_threshold(region)


    # Display weather information
    print("Region:", weather_result["region"])
    print("Forecast rainfall:", weather_result["rainfall"], "mm")
    print("Threshold:", weather_result["threshold"], "mm")
    print("Threshold breached:", weather_result["breached"])


    # Run Risk Assessment Agent
    print("\nRunning Risk Assessment Agent...\n")

    result = assess_risk(weather_result)


    # Display agent response
    print("\n--- RESQOS RISK AGENT ---\n")

    for msg in result["messages"]:

        if hasattr(msg, "content") and msg.content:
            print(msg.content)

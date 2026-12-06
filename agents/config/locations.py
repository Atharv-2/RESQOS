
LOCATIONS = [
    # Dehradun
    {"name": "Dehradun", "district": "Dehradun", "latitude": 30.3165, "longitude": 78.0322, "enabled": True},
    {"name": "Mussoorie", "district": "Dehradun", "latitude": 30.4598, "longitude": 78.0644, "enabled": True},
    {"name": "Rishikesh", "district": "Dehradun", "latitude": 30.0869, "longitude": 78.2676, "enabled": True},
    {"name": "Vikasnagar", "district": "Dehradun", "latitude": 30.4690, "longitude": 77.7740, "enabled": True},

    # Haridwar
    {"name": "Haridwar", "district": "Haridwar", "latitude": 29.9457, "longitude": 78.1642, "enabled": True},
    {"name": "Roorkee", "district": "Haridwar", "latitude": 29.8543, "longitude": 77.8880, "enabled": True},
    {"name": "Laksar", "district": "Haridwar", "latitude": 29.7580, "longitude": 78.0410, "enabled": True},

    # Nainital
    {"name": "Nainital", "district": "Nainital", "latitude": 29.3919, "longitude": 79.4542, "enabled": True},
    {"name": "Haldwani", "district": "Nainital", "latitude": 29.2183, "longitude": 79.5130, "enabled": True},
    {"name": "Ramnagar", "district": "Nainital", "latitude": 29.3945, "longitude": 79.1260, "enabled": True},
    {"name": "Bhimtal", "district": "Nainital", "latitude": 29.3440, "longitude": 79.5630, "enabled": True},

    # Almora
    {"name": "Almora", "district": "Almora", "latitude": 29.5971, "longitude": 79.6591, "enabled": True},
    {"name": "Ranikhet", "district": "Almora", "latitude": 29.6434, "longitude": 79.4322, "enabled": True},
    {"name": "Dwarahat", "district": "Almora", "latitude": 29.7770, "longitude": 79.4270, "enabled": True},

    # Pauri Garhwal
    {"name": "Pauri", "district": "Pauri Garhwal", "latitude": 30.1469, "longitude": 78.7808, "enabled": True},
    {"name": "Kotdwar", "district": "Pauri Garhwal", "latitude": 29.7460, "longitude": 78.5260, "enabled": True},
    {"name": "Srinagar", "district": "Pauri Garhwal", "latitude": 30.2220, "longitude": 78.7830, "enabled": True},

    # Tehri Garhwal
    {"name": "New Tehri", "district": "Tehri Garhwal", "latitude": 30.3780, "longitude": 78.4800, "enabled": True},
    {"name": "Chamba", "district": "Tehri Garhwal", "latitude": 30.3440, "longitude": 78.3860, "enabled": True},
    {"name": "Narendra Nagar", "district": "Tehri Garhwal", "latitude": 30.1630, "longitude": 78.3000, "enabled": True},

    # Chamoli
    {"name": "Gopeshwar", "district": "Chamoli", "latitude": 30.4040, "longitude": 79.3200, "enabled": True},
    {"name": "Joshimath", "district": "Chamoli", "latitude": 30.5669, "longitude": 79.5663, "enabled": True},
    {"name": "Karnaprayag", "district": "Chamoli", "latitude": 30.2590, "longitude": 79.2330, "enabled": True},

    # Rudraprayag
    {"name": "Rudraprayag", "district": "Rudraprayag", "latitude": 30.2844, "longitude": 78.9811, "enabled": True},
    {"name": "Ukhimath", "district": "Rudraprayag", "latitude": 30.5220, "longitude": 79.2000, "enabled": True},
    {"name": "Guptkashi", "district": "Rudraprayag", "latitude": 30.5190, "longitude": 79.0820, "enabled": True},

    # Uttarkashi
    {"name": "Uttarkashi", "district": "Uttarkashi", "latitude": 30.7268, "longitude": 78.4354, "enabled": True},
    {"name": "Barkot", "district": "Uttarkashi", "latitude": 30.8080, "longitude": 78.2050, "enabled": True},
    {"name": "Purola", "district": "Uttarkashi", "latitude": 30.8760, "longitude": 78.0780, "enabled": True},

    # Pithoragarh
    {"name": "Pithoragarh", "district": "Pithoragarh", "latitude": 29.5829, "longitude": 80.2182, "enabled": True},
    {"name": "Dharchula", "district": "Pithoragarh", "latitude": 29.8500, "longitude": 80.5370, "enabled": True},
    {"name": "Didihat", "district": "Pithoragarh", "latitude": 29.7660, "longitude": 80.2500, "enabled": True},

    # Bageshwar
    {"name": "Bageshwar", "district": "Bageshwar", "latitude": 29.8376, "longitude": 79.7716, "enabled": True},
    {"name": "Kapkot", "district": "Bageshwar", "latitude": 29.9810, "longitude": 79.9020, "enabled": True},

    # Champawat
    {"name": "Champawat", "district": "Champawat", "latitude": 29.3362, "longitude": 80.0910, "enabled": True},
    {"name": "Tanakpur", "district": "Champawat", "latitude": 29.0740, "longitude": 80.1050, "enabled": True},
    {"name": "Lohaghat", "district": "Champawat", "latitude": 29.4030, "longitude": 80.0910, "enabled": True},

    # Udham Singh Nagar
    {"name": "Rudrapur", "district": "Udham Singh Nagar", "latitude": 28.9845, "longitude": 79.4150, "enabled": True},
    {"name": "Kashipur", "district": "Udham Singh Nagar", "latitude": 29.2104, "longitude": 78.9619, "enabled": True},
    {"name": "Kichha", "district": "Udham Singh Nagar", "latitude": 28.9110, "longitude": 79.5080, "enabled": True},
    {"name": "Khatima", "district": "Udham Singh Nagar", "latitude": 28.9210, "longitude": 79.9700, "enabled": True},
]
from agents.config.regions import REGIONS

district_names = {
    region["name"]
    for region in REGIONS
}

for location in LOCATIONS:
    if location["district"] not in district_names:
        raise ValueError(
            f"Unknown district: {location['district']}"
        )
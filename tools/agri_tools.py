from langchain_core.tools import StructuredTool


def simulate_pests(crop_name: str, location: str = "general") -> str:
    """
    Simulates pest and disease activity for a given crop and location.
    Provides identification and control measures.
    """
    pest_data = {
        "rice": "Possible Blast disease or Stem Borer activity detected. Treatment: Use Tricyclazole for blast and Chlorantraniliprole for stem borer.",
        "wheat": "Risk of Rust disease. Maintain proper irrigation and use fungicides if yellow spots appear.",
        "tomato": "Early Blight likely due to humidity. Increase spacing and apply copper-based fungicides.",
        "cotton": "Pink Bollworm alert! Use pheromone traps and avoid late sowing.",
    }
    result = pest_data.get(
        crop_name.lower(),
        f"No specific pest simulation data for {crop_name}. Advice: Monitor regularly for unusual leaf patterns or insects.",
    )
    return f"Pest Simulation Results for {crop_name} in {location}: {result}"


def get_government_schemes(state: str = "India") -> str:
    """
    Retrieves information on agricultural government schemes and subsidies.
    """
    schemes = [
        "PM-KISAN: Financial support of Rs 6,000 per year to small and marginal farmers.",
        "PM Fasal Bima Yojana: Affordable crop insurance for farmers against natural calamities.",
        "Soil Health Card Scheme: Helps farmers understand soil nutrient status and recommended dosage of fertilizers.",
        "Kisan Credit Card (KCC): Provides timely credit to farmers for their cultivation and other needs.",
    ]
    return f"Active Government Schemes for {state}: " + " | ".join(schemes)


pest_simulation_tool = StructuredTool.from_function(
    func=simulate_pests,
    name="simulate_pests",
    description="Simulates pest and disease activity for a given crop and location.",
)

government_schemes_tool = StructuredTool.from_function(
    func=get_government_schemes,
    name="government_schemes",
    description="Retrieves information on agricultural government schemes and subsidies.",
)

AGRI_TOOLS = [pest_simulation_tool, government_schemes_tool]

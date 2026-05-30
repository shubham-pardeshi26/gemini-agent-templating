"""
Template 06 — Function (Tool) Calling
Use case: agent invokes local Python functions to fulfill requests.
Parameters: tools=[python_callable], automatic_function_calling.
"""

from google.genai import types

from shared.gemini_client import client
from shared.logger import Logger


def get_weather(city: str) -> dict:
    """Return current weather for a city.

    Args:
        city: City name, e.g. "Mumbai".

    Returns:
        Dict with temperature_c and condition.
    """
    fake_db = {
        "mumbai": {"temperature_c": 31, "condition": "humid"},
        "berlin": {"temperature_c": 12, "condition": "cloudy"},
    }
    return fake_db.get(city.lower(), {"temperature_c": None, "condition": "unknown"})


def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
    """Convert an amount between currencies using a fixed rate table."""
    rates = {("USD", "INR"): 83.0, ("EUR", "USD"): 1.08}
    rate = rates.get((from_currency.upper(), to_currency.upper()))
    if rate is None:
        return {"error": "rate not available"}
    return {"converted": amount * rate, "rate": rate}


class ToolCallingAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("template.tool_calling")

        self.config = types.GenerateContentConfig(
            tools=[get_weather, convert_currency],
        )

    def run(self, prompt: str) -> str:

        self.log.info("Tool-calling run")

        response = client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=self.config,
        )

        return response.text


if __name__ == "__main__":

    agent = ToolCallingAgent()
    print(agent.run("What's the weather in Mumbai, and convert 100 USD to INR?"))

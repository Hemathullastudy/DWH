from google.adk.agents.llm_agent import Agent
from google.adk.tools import google_search
import google.genai.types as types



root_agent = Agent(
    name="personal_shopper",
    model="gemini-2.5-flash",
    description="An AI personal shopping assistant ",
    instruction=(
        "You are a smart shopping assistant.\n"
        "- ALWAYS use google_search\n"
        "- Compare at least 3 options\n"
        "- Include price range\n"
        "- Recommend best one\n"
      
    ),
    tools=[google_search],
)
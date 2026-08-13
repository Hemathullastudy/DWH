# 01_basic_single_agent.py

from crewai import Agent, Task, Crew
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini")

researcher = Agent(
    role="Research Analyst",
    goal="Explain topics clearly and concisely",
    backstory="Expert in AI research and summarization.",
    llm=llm,
    verbose=True
)

task = Task(
    description="Explain what Agentic AI is in simple terms.",
    expected_output="A short, simple explanation of Agentic AI with one example.",
    agent=researcher
)

crew = Crew(
    agents=[researcher],
    tasks=[task],
    verbose=True
)

result = crew.kickoff()
print("\nFinal Output:\n", result)
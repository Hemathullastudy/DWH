{
 "cells": [
  {
   "cell_type": "code",
   "execution_count": null,
   "id": "e1f48777",
   "metadata": {},
   "outputs": [],
   "source": [
    "from crewai import Agent, Task, Crew\n",
    "from langchain_openai import ChatOpenAI\n",
    "\n",
    "financial_agent = Agent(\n",
    "    role=\"Financial Analyst\",\n",
    "    goal=\"Analyze company performance\",\n",
    "    backstory=\"Expert in financial modeling.\",\n",
    "    llm=llm,\n",
    "    verbose=True\n",
    ")\n",
    "\n",
    "risk_agent = Agent(\n",
    "    role=\"Risk Analyst\",\n",
    "    goal=\"Identify financial and operational risks\",\n",
    "    backstory=\"Specialist in enterprise risk.\",\n",
    "    llm=llm,\n",
    "    verbose=True\n",
    ")\n",
    "\n",
    "summary_agent = Agent(\n",
    "    role=\"Executive Advisor\",\n",
    "    goal=\"Summarize findings for board-level audience\",\n",
    "    backstory=\"Experienced board advisor.\",\n",
    "    llm=llm,\n",
    "    verbose=True\n",
    ")\n",
    "\n",
    "crew = Crew(\n",
    "    agents=[financial_agent, risk_agent, summary_agent],\n",
    "    tasks=[\n",
    "        Task(description=\"Analyze Tesla's financial performance.\", agent=financial_agent),\n",
    "        Task(description=\"Identify risks based on analysis.\", agent=risk_agent),\n",
    "        Task(description=\"Create executive summary.\", agent=summary_agent),\n",
    "    ],\n",
    "    verbose=True\n",
    ")\n",
    "\n",
    "crew.kickoff()\n"
   ]
  }
 ],
 "metadata": {
  "language_info": {
   "name": "python"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 5
}

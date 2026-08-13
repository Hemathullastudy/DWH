"""
maps_chat.py — Google Maps MCP chat. Compatible with langchain-mcp-adapters 0.1.0+

Install:
    pip install streamlit langchain-openai langchain-mcp-adapters python-dotenv

.env:
    OPENAI_API_KEY=sk-...
    GOOGLE_MAPS_API_KEY=AIza...

Run:
    streamlit run maps_chat.py
"""

import os
import asyncio
import queue
import threading
import time
import streamlit as st
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

SYSTEM = SystemMessage(content=(
    "You are a helpful local assistant. "
    "Use tools for places, routes, and weather. "
    "When listing places show name, address, rating, and a Google Maps link. "
    "Keep replies concise."
))


# ── Background MCP session ────────────────────────────────────────────────────

class MCPSession:
    """
    Runs a persistent asyncio loop in a background thread.
    Keeps the MCP client and tools alive for the full Streamlit session.
    """

    def __init__(self):
        self._q      = queue.Queue()
        self._ready  = threading.Event()
        self._error  = None
        self.tools   = []
        self._llm    = None

        t = threading.Thread(target=lambda: asyncio.run(self._main()), daemon=True)
        t.start()

        if not self._ready.wait(timeout=30):
            raise RuntimeError("MCP session timed out during connect.")
        if self._error:
            raise RuntimeError(self._error)

    async def _main(self):
        google_key = os.getenv("GOOGLE_MAPS_API_KEY", "")
        if not google_key:
            self._error = "Missing GOOGLE_MAPS_API_KEY in .env"
            self._ready.set()
            return

        try:
            # ── v0.1.0 API: no context manager ────────────────────────────────
            client     = MultiServerMCPClient({
                "google_maps": {
                    "transport": "streamable_http",
                    "url": "https://mapstools.googleapis.com/mcp",
                    "headers": {"X-Goog-Api-Key": google_key},
                }
            })
            self.tools = await client.get_tools()          # option 1 from the docs
            self._llm  = ChatOpenAI(model="gpt-4o-mini").bind_tools(self.tools)
            self._ready.set()

            # Keep this coroutine (and the client) alive, processing queries
            loop = asyncio.get_event_loop()
            while True:
                item = await loop.run_in_executor(None, self._q.get)
                if item is None:
                    break
                history, user_text, future = item
                try:
                    result = await self._ask(history, user_text)
                    future.get_loop().call_soon_threadsafe(future.set_result, result)
                except Exception as e:
                    future.get_loop().call_soon_threadsafe(future.set_exception, e)

        except Exception as e:
            self._error = str(e)
            self._ready.set()

    async def _ask(self, history: list, user_text: str) -> str:
        tool_map = {t.name: t for t in self.tools}
        messages = [SYSTEM] + history + [HumanMessage(content=user_text)]

        while True:
            response = await self._llm.ainvoke(messages)
            messages.append(response)

            if not response.tool_calls:
                return response.content

            for tc in response.tool_calls:
                tool   = tool_map.get(tc["name"])
                result = await tool.ainvoke(tc["args"]) if tool else "Tool not found."
                messages.append(ToolMessage(content=str(result), tool_call_id=tc["id"]))

    def ask(self, history: list, user_text: str) -> str:
        """Blocking call from the Streamlit thread."""
        bg_loop = asyncio.new_event_loop()
        future  = bg_loop.create_future()
        self._q.put((history, user_text, future))
        while not future.done():
            time.sleep(0.05)
        return future.result()


# ── Streamlit UI ──────────────────────────────────────────────────────────────

st.set_page_config(page_title="Maps Chat", page_icon="🗺️")
st.title("🗺️ Google Maps Chat")

for key, val in [("messages", []), ("lc_history", []), ("session", None), ("conn_error", None)]:
    if key not in st.session_state:
        st.session_state[key] = val

with st.sidebar:
    if st.button("🔌 Connect", use_container_width=True):
        with st.spinner("Connecting..."):
            try:
                st.session_state.session    = MCPSession()
                st.session_state.conn_error = None
                st.success(f"Connected — {len(st.session_state.session.tools)} tools")
            except Exception as e:
                st.session_state.conn_error = str(e)
                st.error(str(e))

    if st.button("🧹 Clear chat", use_container_width=True):
        st.session_state.messages   = []
        st.session_state.lc_history = []
        st.rerun()

    if st.session_state.session:
        with st.expander("Available tools"):
            for t in st.session_state.session.tools:
                st.write(f"• `{t.name}`")

    st.markdown("---")
    st.markdown("""
**Try asking:**
- coffee shops near Downtown Minneapolis
- route from Minneapolis to Saint Paul
- vegetarian restaurants near 55401
""")

# Auto-connect on first load
if st.session_state.session is None and st.session_state.conn_error is None:
    with st.spinner("Connecting to Google Maps MCP..."):
        try:
            st.session_state.session = MCPSession()
        except Exception as e:
            st.session_state.conn_error = str(e)
            st.error(f"Auto-connect failed: {e}")

if st.session_state.conn_error:
    st.error(st.session_state.conn_error)

# Render history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("Ask about places, routes, or weather…"):
    if not st.session_state.session:
        st.error("Not connected. Click **Connect** in the sidebar.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.lc_history.append(HumanMessage(content=prompt))
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                reply = st.session_state.session.ask(
                    st.session_state.lc_history,
                    prompt,
                )
            except Exception as e:
                reply = f"⚠️ {e}"
        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.session_state.lc_history.append(AIMessage(content=reply))

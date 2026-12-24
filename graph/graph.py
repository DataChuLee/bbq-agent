"""
BBQ Agent LangGraph StateGraph.

Flow:
    START -> intent_classifier
          -> menu_agent -> (order_browser_agent | END)
          -> cs_agent   -> END
          -> fallback   -> END
"""

from __future__ import annotations

from typing import Literal

from langgraph.graph import END, START, StateGraph

from graph.intent import looks_like_order_request
from graph.messages import latest_user_message
from graph.nodes.classifier import intent_classifier_node
from graph.nodes.cs import cs_agent_node
from graph.nodes.fallback import fallback_node
from graph.nodes.menu import menu_agent_node, menu_followup_node
from graph.nodes.order import order_browser_agent_node
from graph.state import AgentState


def route_intent(
    state: AgentState,
) -> Literal["menu_agent", "menu_followup", "cs_agent", "fallback"]:
    intent = state.get("intent", "unknown")
    if intent == "menu":
        return "menu_agent"
    if intent == "menu_followup":
        return "menu_followup"
    if intent == "cs":
        return "cs_agent"
    return "fallback"


def route_after_menu(state: AgentState) -> Literal["order_browser_agent", "end"]:
    if state.get("selected_order"):
        return "order_browser_agent"
    if looks_like_order_request(latest_user_message(state)):
        return "order_browser_agent"
    return "end"


def build_graph():
    builder = StateGraph(AgentState)

    builder.add_node("intent_classifier", intent_classifier_node)
    builder.add_node("menu_agent", menu_agent_node)
    builder.add_node("menu_followup", menu_followup_node)
    builder.add_node("cs_agent", cs_agent_node)
    builder.add_node("order_browser_agent", order_browser_agent_node)
    builder.add_node("fallback", fallback_node)

    builder.add_edge(START, "intent_classifier")
    builder.add_conditional_edges(
        "intent_classifier",
        route_intent,
        {
            "menu_agent": "menu_agent",
            "menu_followup": "menu_followup",
            "cs_agent": "cs_agent",
            "fallback": "fallback",
        },
    )
    builder.add_conditional_edges(
        "menu_agent",
        route_after_menu,
        {
            "order_browser_agent": "order_browser_agent",
            "end": END,
        },
    )
    builder.add_edge("menu_followup", END)
    builder.add_edge("cs_agent", END)
    builder.add_edge("order_browser_agent", END)
    builder.add_edge("fallback", END)

    return builder.compile()


graph = build_graph()

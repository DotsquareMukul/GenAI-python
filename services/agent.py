from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver
from services.geminiClient import llm
from data import data
from typing import Annotated, Optional
from langchain_core.tools import tool, InjectedToolCallId
from langgraph.prebuilt import InjectedState
from langgraph.graph import MessagesState
from langgraph.types import Command


class AgentState(MessagesState):
    selected_product: Optional[dict] = None
    last_order_summary: Optional[dict] = None


TAX_RATE = 0.18


def _avg_rating(product):
    reviews = product.get("reviews", [])
    if not reviews:
        return 0
    return sum(r["rating"] for r in reviews) / len(reviews)


@tool
def find_product_by_name(name: str):
    """Find all products matching `name` across different brands."""
    matches = [p for p in data if p["name"].lower() == name.lower()]
    return [
        {
            "product_id": p["id"],
            "product_name": p["name"],
            "product_brand": p["brand"],
            "price": p["price"],
            "rating": round(_avg_rating(p), 2),
        }
        for p in matches
    ]


@tool
def filter_by_rating(name: str, rating: float):
    """Find products matching `name` with average rating >= `rating`."""
    matches = [p for p in data if p["name"].lower() == name.lower()]
    results = []
    for product in matches:
        avg = _avg_rating(product)
        if avg >= rating:
            results.append({
                "product_id": product["id"],
                "product_name": product["name"],
                "product_brand": product["brand"],
                "price": product["price"],
                "rating": round(avg, 2),
            })
    results.sort(key=lambda p: p["rating"], reverse=True)
    return results


@tool
def select_product(
    product_id: int,
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    """Mark a specific product (by id) as the user's selected product."""
    product = next((p for p in data if p["id"] == product_id), None)
    if not product:
        return Command(update={
            "messages": [
                {"role": "tool", "content": f"No product found with id {product_id}", "tool_call_id": tool_call_id}
            ]
        })

    selected = {
        "product_id": product["id"],
        "product_name": product["name"],
        "product_brand": product["brand"],
        "price": product["price"],
        "rating": round(_avg_rating(product), 2),
    }

    return Command(update={
        "selected_product": selected,
        "messages": [
            {
                "role": "tool",
                "content": f"Selected {selected['product_brand']} {selected['product_name']} (${selected['price']}, rating {selected['rating']}).",
                "tool_call_id": tool_call_id,
            }
        ],
    })


@tool
def calculate_total(
    quantity: int,
    state: Annotated[dict, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    """Calculate the final price for the selected product, including 18% tax."""
    selected = state.get("selected_product")

    if not selected:
        return Command(update={
            "messages": [
                {"role": "tool", "content": "No product selected yet. Please select a product first.", "tool_call_id": tool_call_id}
            ]
        })
    if quantity <= 0:
        return Command(update={
            "messages": [
                {"role": "tool", "content": "Quantity must be at least 1.", "tool_call_id": tool_call_id}
            ]
        })

    unit_price = selected["price"]
    subtotal = unit_price * quantity
    tax_amount = round(subtotal * TAX_RATE, 2)
    final_price = round(subtotal + tax_amount, 2)

    breakdown = {
        "product_name": selected["product_name"],
        "product_brand": selected["product_brand"],
        "unit_price": unit_price,
        "quantity": quantity,
        "subtotal": round(subtotal, 2),
        "tax_rate": f"{int(TAX_RATE * 100)}%",
        "tax_amount": tax_amount,
        "final_price": final_price,
    }

    summary = (
        f"{quantity} x {selected['product_brand']} {selected['product_name']} "
        f"(${unit_price} each) = ${breakdown['subtotal']} subtotal, "
        f"+ ${tax_amount} tax (18%) = ${final_price} total."
    )

    return Command(update={
        "last_order_summary": breakdown,
        "messages": [{"role": "tool", "content": summary, "tool_call_id": tool_call_id}],
    })



@tool
def filter_by_brand(brand: str, name: str = None):
    """
    Find products matching `brand`, optionally narrowed further by `name`
    (product category). If `name` is omitted, returns all products from
    that brand across every category.

    Example: filter_by_brand("Apple")
    Example: filter_by_brand("Apple", "Smartphone")
    """
    matches = [p for p in data if p["brand"].lower() == brand.lower()]

    if name:
        matches = [p for p in matches if p["name"].lower() == name.lower()]

    results = []
    for product in matches:
        results.append({
            "product_id": product["id"],
            "product_name": product["name"],
            "product_brand": product["brand"],
            "price": product["price"],
            "rating": round(_avg_rating(product), 2),
        })

    results.sort(key=lambda p: p["rating"], reverse=True)
    return results

# Checkpointer holds message history + selected_product/last_order_summary
# per thread_id, in memory, for the process lifetime.
checkpointer = MemorySaver()

agent = create_agent(
    model=llm,
    tools=[find_product_by_name, filter_by_rating, select_product, calculate_total, filter_by_brand],
    system_prompt=(
        "You are a helpful assistant for a tech store. "
      "Use filter_by_brand when the user asks about a specific brand. "
        "When the user picks a product, call select_product with its id. "
        "When they specify a quantity or ask for a total/checkout price, "
        "call calculate_total with that quantity."
    ),
    state_schema=AgentState,
    checkpointer=checkpointer,
)
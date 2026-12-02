from datetime import datetime

from google import genai
from google.genai import errors

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from query_menu import check_allergen
from reservations import check_availability, save_reservation

from datetime import date, datetime, time
from pydantic import BaseModel, StrictBool


API_KEY = "YOUR_GEMINI_API_KEY_HERE"  
MODEL = "gemini-3.5-flash-lite"

# These descriptions tell Gemini which lookups it can ask Python to run:
TOOLS = [
    {
        "type": "function",
        "name": "check_availability",
        "description": "Check whether a party fits at a specific date and time.",
        "parameters": {
            "type": "object",
            "properties": {
                "reservation_date": {"type": "string", "description": "YYYY-MM-DD"},
                "reservation_time": {"type": "string", "description": "24-hour HH:MM"},
                "party_size": {"type": "integer"},
            },
            "required": ["reservation_date", "reservation_time", "party_size"],
        },
    },
    {
        "type": "function",
        "name": "check_allergen",
        "description": "Look up one allergen for one named menu dish.",
        "parameters": {
            "type": "object",
            "properties": {
                "dish_name": {"type": "string"},
                "allergen": {"type": "string"},
            },
            "required": ["dish_name", "allergen"],
        },
    },
]


def run_tool(tool_name, arguments):
    # Gemini chooses a lookup. Python checks the inputs and runs it:
    if tool_name == "check_availability":
        date = arguments.get("reservation_date")
        time = arguments.get("reservation_time")
        party_size = arguments.get("party_size")

        # Catch invalid dates or times before querying SQLite:
        try:
            slot = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        except ValueError:
            return "Please give me a valid reservation date and time."

        if type(party_size) is not int or party_size < 1:
            return "Please give me a positive whole number of guests."

        date = slot.strftime("%Y-%m-%d")
        time = slot.strftime("%H:%M")
        can_book, seats_left = check_availability(date, time, party_size)

        if can_book:
            return f"We have room for {party_size} guests on {date} at {time}."

        return (
            f"We have {seats_left} seats left on {date} at {time}, "
            f"so we can't fit a party of {party_size}."
        )

    if tool_name == "check_allergen":
        dish_name = arguments.get("dish_name", "")
        allergen = arguments.get("allergen", "")

        if not isinstance(dish_name, str) or not isinstance(allergen, str):
            return "Which dish and allergen would you like me to check?"

        dish_name = dish_name.strip()
        allergen = allergen.strip()

        if not dish_name or not allergen:
            return "Which dish and allergen would you like me to check?"

        result = check_allergen(dish_name, allergen)

        # If there is no record, explain that I can't verify the answer:
        if not result["record_found"]:
            return (
                "I can't verify that from our records. "
                "Please check with restaurant staff."
            )

        ingredient = result["ingredient_status"]
        contact = result["cross_contact_status"]

        if ingredient == "contains":
            reply = f"Our records list {allergen} in {dish_name}."
        elif ingredient == "not_listed":
            reply = f"Our records don't list {allergen} as an ingredient in {dish_name}."
        else:
            reply = f"I can't verify whether {dish_name} contains {allergen}."

        if contact == "possible":
            reply += " Our records flag possible cross-contact."
        elif contact == "unknown":
            reply += " I can't verify cross-contact from our records."

        if ingredient != "contains" or contact != "not_identified":
            reply += " Please check with restaurant staff before ordering."

        return reply

    return "That lookup is not available."


def answer_question(client, question):
    # Combine the instructions with whatever the customer typed:
    prompt = (
        "Route customer questions for a restaurant demo. "
        "You are a friendly restaurant phone concierge for TableTone. "
        "If the customer only says a greeting (like hello or good morning), "
        "reply with a warm greeting and ask how you can help with reservations or menu allergens. "
        "Otherwise, request a tool for each complete lookup. "
        "For availability, require a full date including year, a clear time, "
        "and a party size. For allergens, require a dish and an allergen. "
        "Never guess missing details.\n\n"
        f"Customer question: {question}"
    )

    interaction = client.interactions.create(
        model=MODEL,
        input=prompt,
        tools=TOOLS,
    )

    replies = []

    # One customer question can lead to more than one lookup.
    for step in interaction.steps or []:
        if step.type == "function_call":
            arguments = step.arguments or {}
            reply = run_tool(step.name, arguments)
            replies.append(reply)
        elif getattr(step, "text", None):
            # Keep Gemini's text when it replies directly, such as to "hello."
            replies.append(step.text)

    if not replies and interaction.output_text:
        return interaction.output_text

    if not replies:
        return (
            "For availability, tell me the date, time, and party size. "
            "For allergens, tell me the dish and allergen."
        )

    return "\n".join(replies)

## FAST API SETUP:
app = FastAPI(title="TableTone")


class AskRequest(BaseModel):
    # The request should have one field named "question" that contains text.
    question: str


@app.post("/ask")
def ask(request: AskRequest):
    # Read the question from the request and remove extra spaces.
    question = request.question.strip()

    if not question:
        raise HTTPException(status_code=400, detail="Please type a question.")

    # The terminal key check is skipped when Uvicorn imports this file.
    if not API_KEY.strip() or API_KEY == "PASTE_YOUR_GEMINI_API_KEY_HERE":
        raise HTTPException(
            status_code=503,
            detail="Add your Gemini API key in app.py.",
        )

    try:
        # Reuse the same function that answers questions in the terminal.
        with genai.Client(api_key=API_KEY) as client:
            reply = answer_question(client, question)
    except errors.APIError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Gemini request failed. Gemini status: {error.code}",
        ) from error

    return {"reply": reply}



if __name__ == "__main__":
    if not API_KEY.strip() or API_KEY == "PASTE_YOUR_GEMINI_API_KEY_HERE":
        raise SystemExit("Replace the API_KEY placeholder at the top of app.py.")

    client = genai.Client(api_key=API_KEY)

    print("Restaurant: Thank you for calling TableTone! How can I help you today?")
    question = input("Customer: ").strip()

    if not question:
        raise SystemExit("Please type a question.")

    try:
        reply = answer_question(client, question)
        print(f"\nRestaurant:\n{reply}")
    except errors.APIError as error:
        print(f"\nGemini API request failed. Status: {error.code}")

# QUESTIONS TO TRY -->>>
# Good Morning!
# Do you have room for two on June 15, 2030 at 7:30 p.m.,
# Does Pesto Pasta contain milk?
# Does Lemon Sorbet contain peanut?
# Do you have room for two on June 15, 2030 at 7:30 p.m., and does Pesto Pasta contain milk?
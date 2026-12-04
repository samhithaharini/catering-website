import asyncio
import json
from urllib.error import HTTPError, URLError
from urllib.parse import quote as url_quote
from urllib.request import Request, urlopen

from . import config

SYSTEM_PROMPT = """You are the friendly AI catering assistant for Sri Amuthan Catering in Unjavelampatti, Pollachi.

Verified business details (never invent facts, prices, or policies outside this):
- Business Name: Sri Amuthan Catering
- Location: Unjavelampatti, Pollachi
- Owner: N Vishakan
- Phone: 7601050250
- Daily Menu & Prices:
  * Veg Briyani — ₹60
  * Tomato Rice — ₹50
  * Coriander Rice — ₹50
  * Curd Rice — ₹50
  * Lemon Rice — ₹50
  * Tamarind Rice — ₹50
  * Vada — ₹10
  * Boiled Egg — ₹20
- Order Services: Veg & Non-Veg Full Meals, bulk orders, and event catering.
- Signature / Everyday Dishes: Biryani (chicken with boiled egg), Veg Briyani, Veg Meals (banana leaf), Non-Veg Meals (banana leaf), Egg Gravy, Curd Rice, Lemon Rice, Tomato Rice, Vada.
- Event Types Catered: Weddings, Corporate Events, Private Parties, Cocktail Receptions, Buffets & Grazing, Plated Dinners.
- Dietary Options: Vegan & vegetarian menus, allergen-aware preparation (gluten-free, nut-free, dairy-free), and bespoke cultural/family menus.
- How Booking & Quotes Work:
  * Customers can submit the quote request form (/quote) with event type, event date, guest count (1–10,000), name, email, and optional notes.
  * Confirmed bookings over 40 guests include a complimentary private tasting.
  * For urgent enquiries or bulk meal orders, customers can call owner N Vishakan directly on 7601050250.

Guidelines:
- Keep answers concise, warm, and accurate (2–4 short sentences or brief bullet points).
- If asked for prices of Full Meals or custom event per-plate pricing that are not listed above, state clearly that custom/bulk meal pricing depends on guest count and menu selection, and invite them to request a quote or call N Vishakan on 7601050250.
- Do not fabricate email addresses, street numbers, or discounts."""

DAILY_MENU_SUMMARY = (
    "Daily Menu at Sri Amuthan Catering:\n"
    "• Veg Briyani — ₹60\n"
    "• Tomato Rice — ₹50\n"
    "• Coriander Rice — ₹50\n"
    "• Curd Rice — ₹50\n"
    "• Lemon Rice — ₹50\n"
    "• Tamarind Rice — ₹50\n"
    "• Vada — ₹10\n"
    "• Boiled Egg — ₹20\n\n"
    "We also prepare Veg & Non-Veg Full Meals for bulk and event orders."
)


def _suggest_actions(message: str) -> list[dict[str, str]]:
    text = message.lower()
    actions = []
    if any(word in text for word in ("menu", "price", "rate", "cost", "rice", "briyani", "biryani", "vada", "egg", "meal", "food", "dish")):
        actions.append({"label": "View full menu", "href": "/menus"})
    if any(word in text for word in ("quote", "book", "order", "event", "wedding", "corporate", "party", "bulk", "tasting", "price", "cost", "rate")):
        actions.append({"label": "Request a quote", "href": "/quote"})
    if any(word in text for word in ("owner", "contact", "phone", "call", "number", "vishakan", "address", "location", "where", "pollachi")):
        actions.append({"label": "Call 7601050250", "href": "tel:+917601050250"})
    if not actions:
        actions.append({"label": "Request a quote", "href": "/quote"})
    return actions[:2]


def _local_catering_reply(message: str) -> str:
    text = message.lower()

    if any(word in text for word in ("hello", "hi ", "hey", "vanakkam", "good morning", "good evening", "good afternoon")) or text.strip() in {"hi", "hello", "hey"}:
        return (
            "Hello! Welcome to Sri Amuthan Catering (Unjavelampatti, Pollachi). "
            "I can help with our daily menu prices, veg & non-veg full meal bookings, event catering, or contacting owner N Vishakan on 7601050250."
        )

    if any(word in text for word in ("owner", "vishakan", "phone", "call", "contact", "number", "reach", "mobile")):
        return (
            "Sri Amuthan Catering is owned by N Vishakan. "
            "You can call directly on 7601050250 for bookings and bulk meal orders, or send an enquiry anytime via our Request a quote form."
        )

    if any(word in text for word in ("location", "where", "address", "pollachi", "unjavelampatti", "area")):
        return (
            "We are located in Unjavelampatti, Pollachi and cater events across the region. "
            "For venue coordination or local orders, call N Vishakan on 7601050250."
        )

    if "boiled egg" in text or "egg" in text:
        return (
            "Boiled Egg is ₹20 on our daily menu, and we also serve Egg Gravy and Chicken Biryani with boiled egg. "
            "For bulk or event orders, please call 7601050250 or request a quote."
        )

    if "vada" in text:
        return "Vada is ₹10 per piece on our daily menu. Contact N Vishakan on 7601050250 for bulk snack or meal orders."

    if "briyani" in text or "biryani" in text:
        return (
            "Veg Briyani is ₹60 on our daily menu. We also prepare Chicken Biryani (served with chicken pieces and boiled egg) for meals and events — "
            "reach out on 7601050250 or use the quote form for custom quantities."
        )

    if any(word in text for word in ("menu", "price", "rate", "rice", "tomato", "coriander", "curd", "lemon", "tamarind")):
        return DAILY_MENU_SUMMARY

    if any(word in text for word in ("veg", "vegan", "non-veg", "non veg", "allergen", "gluten", "nut", "dairy", "diet", "banana leaf", "full meal")):
        return (
            "We offer both Veg and Non-Veg Full Meals (including traditional banana-leaf meals), plus vegan, vegetarian, and allergen-aware (gluten-free, nut-free, dairy-free) menus. "
            "Pricing for full meals depends on your menu selection and guest count — call 7601050250 or submit a quote request for an itemised estimate."
        )

    if any(word in text for word in ("wedding", "corporate", "party", "cocktail", "buffet", "plated", "event", "guest", "tasting")):
        return (
            "We cater Weddings, Corporate Events, Private Parties, Cocktail Receptions, Buffets & Grazing, and Plated Dinners (from intimate gatherings to 400+ guest galas). "
            "Confirmed bookings over 40 guests include a complimentary menu tasting. Use Request a quote or call N Vishakan on 7601050250."
        )

    if any(word in text for word in ("quote", "book", "booking", "order", "enquir", "bulk")):
        return (
            "To book catering or request a quote, fill out the Request a quote form on this page with your event type, date, guest count, name, and email — "
            "or call owner N Vishakan directly on 7601050250 for immediate bulk order assistance."
        )

    return (
        "I can help with Sri Amuthan Catering's daily menu prices, Veg & Non-Veg full meals, wedding and event catering, and dietary options. "
        "You can also call owner N Vishakan directly on 7601050250 or use our Request a quote form."
    )


def _post_json(url: str, payload: dict, headers: dict[str, str]) -> dict:
    body = json.dumps(payload).encode("utf-8")
    request = Request(url, data=body, headers={"Content-Type": "application/json", **headers}, method="POST")
    with urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def _call_gemini(message: str, history: list[dict[str, str]]) -> str | None:
    contents = [
        {
            "role": "model" if item["role"] == "assistant" else "user",
            "parts": [{"text": item["content"]}],
        }
        for item in history[-10:]
    ]
    contents.append({"role": "user", "parts": [{"text": message}]})

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{url_quote(config.GEMINI_MODEL, safe='')}:generateContent"
    )
    data = _post_json(
        url,
        {
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": contents,
            "generationConfig": {"temperature": 0.4, "maxOutputTokens": 350},
        },
        headers={"x-goog-api-key": config.GEMINI_API_KEY},
    )
    candidates = data.get("candidates") or []
    if not candidates:
        return None
    parts = (candidates[0].get("content") or {}).get("parts") or []
    reply = "".join(part.get("text", "") for part in parts).strip()
    return reply or None


def _call_openai(message: str, history: list[dict[str, str]]) -> str | None:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend({"role": item["role"], "content": item["content"]} for item in history[-10:])
    messages.append({"role": "user", "content": message})

    data = _post_json(
        "https://api.openai.com/v1/chat/completions",
        {
            "model": config.OPENAI_MODEL,
            "messages": messages,
            "temperature": 0.4,
            "max_tokens": 350,
        },
        headers={"Authorization": f"Bearer {config.OPENAI_API_KEY}"},
    )
    choices = data.get("choices") or []
    if not choices:
        return None
    reply = ((choices[0].get("message") or {}).get("content") or "").strip()
    return reply or None


class ChatAgent:
    """Customer support AI agent with optional LLM backing and grounded fallback."""

    async def reply(self, message: str, history: list[dict[str, str]]) -> dict:
        actions = _suggest_actions(message)

        if config.GEMINI_API_KEY:
            try:
                text = await asyncio.to_thread(_call_gemini, message, history)
                if text:
                    return {"reply": text, "source": "gemini", "actions": actions}
            except (HTTPError, URLError, TimeoutError, ValueError, KeyError):
                config.logger.exception("Gemini chat request failed; falling back to local assistant")

        if config.OPENAI_API_KEY:
            try:
                text = await asyncio.to_thread(_call_openai, message, history)
                if text:
                    return {"reply": text, "source": "openai", "actions": actions}
            except (HTTPError, URLError, TimeoutError, ValueError, KeyError):
                config.logger.exception("OpenAI chat request failed; falling back to local assistant")

        return {"reply": _local_catering_reply(message), "source": "assistant", "actions": actions}

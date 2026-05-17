import streamlit as st
import httpx
import json
from typing import Any, Dict

try:
    API_URL = st.secrets["API_URL"]
except Exception:
    API_URL = "http://localhost:8000"


def render_section_header(title: str, subtitle: str = ""):
    st.markdown(f"## {title}")
    if subtitle:
        st.markdown(f"_{subtitle}_")


def render_plan_header(plan: Dict[str, Any]):
    render_section_header("Your Travel Plan", plan.get("subtitle", ""))
    st.markdown(
        f"**Destination:** {plan.get('destination', 'Unknown')}  |  "
        f"**Duration:** {plan.get('duration_days', 0)} days  |  "
        f"**Travel Style:** {plan.get('travel_style', 'balanced').title()}"
    )
    if plan.get('preferences'):
        prefs = plan['preferences']
        st.markdown(f"**Preferences:** {', '.join([f'{k}: {v}' for k, v in prefs.items()])}")


def _format_amount(amount: Any, currency: str = "") -> str:
    try:
        # format as integer if no fractional part, otherwise show one decimal
        num = float(amount)
        if abs(num - int(num)) < 0.01:
            formatted = f"{int(num):,}"
        else:
            formatted = f"{num:,.1f}"
    except Exception:
        return str(amount)
    if currency:
        if currency.upper() in ("INR", "RS", "₹"):
            return f"₹{formatted}"
        return f"{formatted} {currency}"
    return formatted


def render_status(status: list):
    if not status:
        return
    with st.expander("Workflow Progress", expanded=True):
        for s in status:
            checked = s.get("completed", False)
            st.checkbox(f"{s.get('step').title()}: {s.get('message')}", value=checked)


def render_overview(plan: Dict[str, Any]):
    st.subheader("Overview")
    overview = plan.get("overview", "No overview available.")
    st.write(overview)


def render_details(plan: Dict[str, Any]):
    st.subheader("Trip Details")
    cols = st.columns(3)
    cols[0].metric("Destination", plan.get("destination", "Unknown"))
    cols[1].metric("Duration", f"{plan.get('duration_days', 0)} days")
    cols[2].metric("Style", plan.get("travel_style", "balanced"))

    prefs = plan.get("preferences", {})
    if prefs:
        st.markdown("**Preferences:**")
        st.write(", ".join([f"{k}: {v}" for k, v in prefs.items()]))


def render_weather(weather: Dict[str, Any]):
    st.subheader("Weather Snapshot")
    if not weather:
        st.info("Weather details are unavailable.")
        return
    cols = st.columns(3)
    cols[0].metric("Temperature", f"{weather.get('temperature_c', 'N/A')} °C")
    cols[1].metric("Condition", weather.get('description', 'N/A').title())
    cols[2].metric("Source", weather.get('source', 'OpenWeatherMap'))
    forecast = weather.get('forecast', [])
    if forecast:
        st.write("**Forecast:**")
        for item in forecast:
            st.write(f"- {item.get('day')}: {item.get('description')} ({item.get('temperature')}°C)")


def render_local_insights(plan: Dict[str, Any]):
    st.subheader("Local Insights")
    insights = plan.get("local_insights", [])
    if not insights:
        st.write("No insights available.")
        return
    for insight in insights:
        st.write(f"- {insight}")


def render_recommendations(plan: Dict[str, Any]):
    recs = plan.get("recommendations", [])
    if recs:
        st.subheader("Travel Recommendations")
        for item in recs:
            st.write(f"- {item}")


def render_summary_cards(plan: Dict[str, Any]):
    currency = plan.get('budget', {}).get('currency', '')
    hotel = _format_amount(plan.get('budget', {}).get('hotel', 0), currency)
    food = _format_amount(plan.get('budget', {}).get('food', 0), currency)
    transport = _format_amount(plan.get('budget', {}).get('transportation', 0), currency)
    total = _format_amount(plan.get('budget', {}).get('total_estimate', 0), currency)

    render_section_header("Budget Summary")
    cols = st.columns(4)
    cols[0].metric("Hotel", hotel)
    cols[1].metric("Food", food)
    cols[2].metric("Transport", transport)
    cols[3].metric("Total", total)


def render_itinerary(itinerary: Dict[str, Any]):
    st.subheader("Itinerary")
    days = itinerary.get("days", [])
    for d in days:
        with st.expander(f"Day {d.get('day')}: {d.get('summary')}"):
            st.markdown("**Activities:**")
            for a in d.get("activities", []):
                st.write(f"- {a}")
            st.markdown("**Meals:**")
            for m in d.get("meals", []):
                st.write(f"- {m}")
            st.markdown("**Transit:**")
            st.write(d.get("transit_notes"))
            if d.get('notes'):
                st.markdown("**Notes:**")
                st.write(d.get('notes'))


def render_resources(plan: Dict[str, Any]):
    links = plan.get("resource_links", [])
    if not links:
        return
    render_section_header("Resource Links")
    for link in links:
        st.markdown(f"- [{link}]({link})")


def show_response(data: Dict[str, Any]):
    final_plan = data.get("final_plan", {})
    if not final_plan:
        st.error("No plan data received.")
        return

    render_plan_header(final_plan)
    render_status(data.get("status", []))
    st.markdown("---")

    left, right = st.columns([3, 1])
    with left:
        render_overview(final_plan)
        render_summary_cards(final_plan)
        render_itinerary(final_plan.get("itinerary", {}))
        render_recommendations(final_plan)
    with right:
        render_weather(final_plan.get("weather", {}))
        render_local_insights(final_plan)
        render_resources(final_plan)

    st.markdown("---")
    render_section_header("Session Memory")
    st.json(data.get("memory_snapshot", {}))


def main():
    st.set_page_config(page_title="Travel Planner AI", layout="wide")
    st.title("Travel Planner AI")
    st.write("Build your trip plan with destination details, budget, weather, itinerary, and local insights.")

    with st.sidebar:
        st.header("Trip Builder")
        session_id = st.text_input("Session ID", value="user123")
        st.text_input("Backend URL", value=API_URL, disabled=True)
        st.markdown("---")
        st.subheader("Need inspiration?")
        st.write("Try these prompts:")
        st.markdown("- Plan a 5-day Goa trip under ₹20,000 for two, beaches and vegetarian options.")
        st.markdown("- Plan a 3-day trip from Agra to Ujjain Mahakaleshwar Mandir.")
        st.markdown("- Create a 4-day Delhi heritage tour with low budget.")
        st.markdown("---")
        st.subheader("Instructions")
        st.write("1. Describe your travel request clearly.\n2. Click Plan Trip.\n3. Review the itinerary, budget, and insights.")

    st.markdown("## Enter your trip request")
    query = st.text_area(
        "Describe your travel plan",
        value="Plan a 5-day Goa trip under ₹20,000 for two, beaches and vegetarian options.",
        height=150,
    )

    if st.button("Plan Trip", type="primary"):
        payload = {"session_id": session_id, "query": query}
        with st.spinner("Requesting plan from backend..."):
            try:
                with httpx.Client(timeout=60) as client:
                    resp = client.post(f"{API_URL}/plan-trip", json=payload)
                    resp.raise_for_status()
                    data = resp.json()
            except Exception as exc:
                st.error(f"Planning failed: {exc}")
                return

        show_response(data)


if __name__ == "__main__":
    main()

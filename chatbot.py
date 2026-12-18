"""Stock Metrics Chatbot.

This file follows the professor's bot examples: a Streamlit chat
interface that calls the search and display functions from
scrapedata.py and builds the reply as a string from the dictionary
elements. Run it with: streamlit run chatbot.py

One part is NOT from the professor's examples: the examples never
mention Firebase, so the Firebase logging below is added for
assignment question 3. Every chat message is saved to Google
Firebase Realtime Database (current date/time, user prompt, chatbot
response). If Firebase is not configured, the app shows a warning
and keeps working.
"""

from datetime import datetime

import requests
import streamlit as st

from scrapedata import display_results, search_company


def log_to_firebase(prompt, response):
    """Save one search to Firebase Realtime Database via REST.

    Expects Streamlit secrets (in .streamlit/secrets.toml or Streamlit
    Cloud): firebase_database_url = "https://<project>.firebaseio.com"
    and optionally firebase_api_key = "<web API key>" (used as ?auth=).
    Returns True if saved, False if Firebase is not configured (warns
    only, the app keeps working).
    """
    try:
        db_url = st.secrets["firebase_database_url"].rstrip("/")
    except Exception:
        st.warning(
            "Firebase is not configured (no firebase_database_url in secrets), "
            "so this search was not saved. Add the secret to enable logging."
        )
        return False

    api_key = ""
    try:
        api_key = st.secrets.get("firebase_api_key", "")
    except Exception:
        pass

    record = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "prompt": prompt,
        "response": response,
    }
    url = f"{db_url}/searches.json"
    if api_key:
        url += f"?auth={api_key}"
    try:
        r = requests.post(url, json=record, timeout=10)
        r.raise_for_status()
        return True
    except Exception as e:
        st.warning(f"Could not save this search to Firebase: {e}")
        return False


st.title("📈 Stock Metrics Chatbot")
st.caption("Ask me about any company! Just type the company name.")

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display the existing conversation history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Handle new user input
if prompt := st.chat_input("Type a company name..."):
    # Display and save the user's message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call the search and generate a bot reply
    results = search_company(prompt)

    if results:
        # Get the individual results from the output dictionary
        # in the previous file
        output = display_results(results)
        company = output["Company"][0]

        if company == "Anthropic":
            reply = (
                "Anthropic is a private company, so it has no public stock and no "
                "stock price data in Google Finance. I can only show metrics for "
                "the four publicly traded companies in this project: NVIDIA (NVDA), "
                "Apple (AAPL), Microsoft (MSFT), and Meta (META)."
            )
        else:
            ticker = output["Ticker"][0]
            beginning_price = output["BeginningPrice"][0]
            ending_price = output["EndingPrice"][0]
            year_return = output["YearSimpleReturn"][0]
            volatility = output["AnnualizedVolatility"][0]

            reply = (
                # ** makes the text bold
                f"**Company:** {company} ({ticker})\n\n"
                f"**Beginning Price:** ${beginning_price:,.2f}\n\n"
                f"**Ending Price:** ${ending_price:,.2f}\n\n"
                f"**Year Simple Return:** {year_return:.2%}\n\n"
                f"**Annualized Volatility:** {volatility:.2%}"
            )
    else:
        reply = f"Sorry, I couldn't find anything for **'{prompt}'**. Try another company!"

    # Save the search to Firebase (assignment question 3)
    log_to_firebase(prompt, reply)

    # Display and save the bot's reply
    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.markdown(reply)

# Clear chat button
if st.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

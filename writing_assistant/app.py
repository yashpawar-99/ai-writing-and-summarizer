import os
import streamlit as st
from google import genai
from google.genai import types

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")  # honours temperature

TEMPLATES = {
    "Blog post": ("You are an experienced blog writer.",
        "Write a blog post about: {topic}\nAudience: {audience}\nTone: {tone}\nLength: about {words} words.\nInclude a title, introduction, subheadings and a conclusion.", 600),
    "Email": ("You write clear, polite emails.",
        "Draft an email about: {topic}\nRecipient: {audience}\nTone: {tone}\nLength: under {words} words.\nStart with a subject line. Use [placeholders] for unknown details.", 150),
    "Code explanation": ("You are a patient programming tutor.",
        "Explain this code:\n{topic}\nAudience: {audience}\nTone: {tone}\nLength: about {words} words.\nGive the purpose, a step-by-step walkthrough, and pitfalls.", 300),
    "Social media post": ("You are a social media copywriter.",
        "Write a social post about: {topic}\nAudience: {audience}\nTone: {tone}\nLength: under {words} words.\nStart with a hook and end with 3-5 hashtags.", 80),
}

st.set_page_config(page_title="AI Writing Assistant")
st.title("AI Writing Assistant")

kind = st.sidebar.selectbox("Task", list(TEMPLATES))
system, template, default_words = TEMPLATES[kind]
tone = st.sidebar.selectbox("Tone", ["Professional", "Friendly", "Persuasive", "Casual"])
words = st.sidebar.slider("Target words", 30, 1500, default_words, key=f"words_{kind}")
temperature = st.sidebar.slider("Temperature", 0.0, 2.0, 0.7, 0.1, help="Low: predictable. High: varied.")
fmt = st.sidebar.radio("Output format", ["Markdown", "Plain text"])

topic = st.text_area("Paste code" if kind == "Code explanation" else "Topic / key points", height=200)
audience = st.text_input("Audience / recipient", "General readers")

if st.button("Generate", type="primary"):
    if not topic.strip():
        st.warning("Please enter some input.")
    elif len(topic) > 20000:
        st.warning("Input is too long (limit: 20,000 characters).")
    elif not os.getenv("GEMINI_API_KEY"):
        st.error("Set the GEMINI_API_KEY environment variable and restart.")
    else:
        prompt = template.format(topic=topic, audience=audience, tone=tone, words=words)
        rule = "Format the answer in Markdown." if fmt == "Markdown" else "Use plain text only, no Markdown symbols."
        try:
            with st.spinner("Writing..."):
                client = genai.Client()  # keep a reference so it stays open
                response = client.models.generate_content(
                    model=MODEL, contents=prompt,
                    config=types.GenerateContentConfig(system_instruction=f"{system} {rule}", temperature=temperature))
            if response.text:
                st.session_state.result = (response.text, fmt)
            else:
                st.error("The model returned no text. Try rewording the input.")
        except Exception as e:
            st.error(f"Request failed: {e}")

if "result" in st.session_state:
    text, used = st.session_state.result
    if used == "Markdown":
        st.markdown(text)
    else:
        st.text_area("Result", text, height=350)
    st.download_button("Download", text, "output.md" if used == "Markdown" else "output.txt")
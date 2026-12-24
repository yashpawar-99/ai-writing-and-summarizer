# AI Writing Assistant
1. `pip install -r requirements.txt`
2. Set your key: `export GEMINI_API_KEY=...` (PowerShell: `$env:GEMINI_API_KEY="..."`)
3. `streamlit run app.py`

Four prompt templates (blog, email, code explanation, social post), a temperature slider, and Markdown or plain-text output.
`gemini-3.1-flash-lite` is used because newer Gemini models ignore temperature. Google lists it for shutdown on 7 May 2027.

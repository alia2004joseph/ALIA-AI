# ALIA AI

A Streamlit chat assistant powered by Google's Gemini API. The recovered application includes streaming text responses, image input, optional Google Search grounding, chat history for the current Streamlit session, and a responsive dark interface.

## Requirements

- Python 3.10 or newer
- Packages listed in `requirements.txt`
- One or more Gemini API keys

## Windows setup (PowerShell)

```powershell
cd path\to\ALIA-AI
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, use the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Configure Gemini API keys

Create `.streamlit\secrets.toml` locally. You can copy `.streamlit\secrets.toml.example` and replace the placeholders:

```toml
GEMINI_KEY_1 = "your-key"
GEMINI_KEY_2 = "your-key"
GEMINI_KEY_3 = "your-key"
GEMINI_KEY_4 = "your-key"
GEMINI_KEY_5 = "your-key"
```

The recovered code currently reads all five keys when the app starts, so define all five entries. If you only have fewer keys, the application code must be adjusted before running.

**Security:** `secrets.toml` is excluded by `.gitignore`. Never commit API keys, `.env` files, or screenshots containing secrets. If a key has ever been exposed, revoke it and create a replacement.

## Run locally

```powershell
streamlit run app.py
```

## Deploy to Streamlit Community Cloud

1. Push this project to a GitHub repository.
2. Create/select the app in Streamlit Community Cloud and set the entry point to `app.py`.
3. Add the five `GEMINI_KEY_1` through `GEMINI_KEY_5` values in the app's Streamlit Secrets settings (TOML format).
4. Deploy and test text chat, image upload, and optional search.

## Notes about the recovered source

- The app currently requests the model ID `gemini-3.5-flash`. Confirm that this model ID is available to your Gemini API project; change it to a currently supported model if necessary.
- The app uses Google Search through Gemini's `GoogleSearch` tool when the Web search toggle is enabled. Availability and billing/usage limits depend on Google's current API offering.
- Chat history is held in Streamlit session state and is not persisted to a database.

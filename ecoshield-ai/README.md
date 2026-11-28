# EcoShield AI

EcoShield AI is a Streamlit MVP for personalized winter smog and urban air-pollution decisions.
The interface uses short sentences, familiar pictures, and written labels together so people
can follow the key actions even if they find technical language difficult.

## Problem and objectives

Air pollution affects exposure, health, mobility, household energy use, and community wellbeing.
The app helps users understand AQI, plan lower-exposure routines, improve indoor air practices,
compare greener alternatives, estimate emissions avoided, and record anonymous community actions.

## Features

- US EPA AQI classification and manual verified-AQI entry
- Gemini AI assistant with offline fallback
- Personalized daily routine planner
- Indoor air optimizer
- Green alternative finder
- Transparent environmental impact calculator
- SQLite anonymous community dashboard
- Picture-led quick-start guide, icon-labeled navigation, and simple action cards
- Responsive sidebar navigation, keyboard focus indicators, and reduced-motion support
- Text descriptions and a data table alternative for AQI and community charts

## Technology

- Streamlit
- Python
- Google Gemini API
- Google Gen AI Python SDK (`google-genai`)
- Pandas
- Plotly
- SQLite
- Pytest

## Project structure

```text
ecoshield-ai/
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── .streamlit/
│   └── config.toml
├── assets/
│   └── quick-start.svg
├── modules/
├── database/
├── utils/
├── tests/
```

Feature logic lives in `modules/`, database code in `database/`, shared validation in `utils/`,
and UI interaction checks in `tests/test_app.py`. `ECOSHIELD_DATABASE_PATH` can point to an
alternate SQLite file for isolated testing.

## Installation

Open PowerShell in the project directory.

```powershell
cd "c:\Users\LATHA SRI\OneDrive\Desktop\eco sheild vprompt ch-6\ecoshield-ai"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Add your Gemini API key (Windows)

1. Get a Gemini API key from Google AI Studio. Treat it like a password; do not paste it into
   chat, screenshots, source code, or a public repository.
2. In PowerShell, go to the `ecoshield-ai` project folder and create your private `.env` file:

```powershell
cd "c:\Users\LATHA SRI\OneDrive\Desktop\eco sheild vprompt ch-6\ecoshield-ai"
Copy-Item .env.example .env
notepad .env
```

3. Replace `your_gemini_api_key_here` with your key, keeping this format:

```text
GEMINI_API_KEY=your_real_key_goes_here
GEMINI_MODEL=gemini-3.8-flash
```

Save and close Notepad, then start or restart the app:

```powershell
py -m streamlit run app.py
```

4. Open the **Ask EcoShield** page and try one of its example questions. The configured key
   enables Gemini responses. If you see the offline-answer notice, check that the `.env` file
   is in the `ecoshield-ai` folder, the key is copied correctly, and the key is enabled for
   Gemini API access. Restart Streamlit after editing `.env`.

Alternatively, add a `.streamlit\secrets.toml` file in the project directory:

```toml
GEMINI_API_KEY = "your_real_key_goes_here"
GEMINI_MODEL = "gemini-3.8-flash"
```

Streamlit secrets take precedence over `.env`. Both `.env` and `.streamlit/secrets.toml` are
ignored by Git. Never commit them or share your key. If you accidentally expose a key, revoke
it in Google AI Studio and create another one. The app still works without a key using the
offline responses.

## Run

```powershell
streamlit run app.py
```

Open the local URL shown in the terminal, normally `http://localhost:8501`.

## Tests

```powershell
py -m pytest -q
py -m pytest --cov=modules --cov=database --cov=utils --cov=app --cov-report=term-missing
```

## Live data and AI behavior

EcoShield does not fabricate live environmental readings. Enter AQI only when it comes from a
verified source and record the source and timestamp. Gemini is optional and calls use a timeout.
If the key is missing or the API fails, the app returns an offline fallback.

## Security

- No hardcoded API key
- Environment/Streamlit secret configuration
- Length limits and input cleanup
- Parameterized SQLite statements
- No arbitrary code execution
- No personal data in public community totals
- API request timeout
- SQLite inputs have length and finite-number checks in addition to parameterized queries

## Calculation transparency

The impact calculator is an estimate. It uses a vehicle factor of 0.192 kg CO2 per kilometre,
a grid factor of 0.82 kg CO2 per kWh, and 0.5 kg CO2 per sustainable action. Actual factors
vary by region and behavior. These estimates are not measured air-quality improvements.

## Accessibility

- Pages have text labels as well as icons; pictures are paired with plain-language explanations.
- AQI levels are presented in words and numbers, not color alone.
- AQI and community charts have a text/data-table alternative.
- Inputs have descriptive labels and keyboard focus is highlighted.
- Decorative hover transitions respect the operating system's reduced-motion preference.
- Browser screen readers and browser translation can be used with the semantic Streamlit controls.

The picture guide is supportive, not a replacement for written safety instructions. The current
interface is English-only; translated copy and recorded audio guidance are future enhancements.

## Future enhancements

- Verified live AQI provider integration
- Location search and geocoding
- Persistent user preferences
- HEPA purifier sizing guidance
- Localized language support
- Additional interface languages and recorded audio guidance
- Verified live AQI provider integration with local health guidance

# ⚽ AI Football Analyst Platform
**Powered by Google Gemini · Built with Flask + Vanilla JS**

---

## 📁 Project Structure

```
football-analyst/
├── app.py                  ← Flask backend (all routes)
├── requirements.txt        ← Python dependencies
├── README.md               ← This file
└── static/
    ├── index.html          ← Single-page dashboard
    ├── style.css           ← Dark tactical board theme
    └── app.js              ← API calls & interactivity
```

---

## ⚙️ Setup (5 Minutes)

### Step 1 — Get a Gemini API Key
1. Go to https://aistudio.google.com/app/apikey
2. Click **"Create API Key"**
3. Copy the key

### Step 2 — Install Python dependencies
```bash
cd football-analyst
pip install -r requirements.txt
```

### Step 3 — Set your API Key

**Option A (recommended): Environment variable**
```bash
# macOS / Linux
export GEMINI_API_KEY="your_key_here"

# Windows (Command Prompt)
set GEMINI_API_KEY=your_key_here

# Windows (PowerShell)
$env:GEMINI_API_KEY="your_key_here"
```

**Option B: Edit app.py directly**
Open `app.py` and replace:
```python
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY_HERE")
```
with:
```python
GEMINI_API_KEY = "your_actual_key_here"
```

### Step 4 — Run the app
```bash
python app.py
```

### Step 5 — Open in browser
```
http://localhost:5000
```

---

## 🔌 API Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Serves the frontend dashboard |
| `/analyze` | POST | Match stats → tactical breakdown |
| `/predict` | POST | Team data → match prediction |
| `/chat` | POST | Football question → expert answer |
| `/analyze-image` | POST | Formation image → tactical analysis |

---

## 🎯 Demo Script (Hackathon Presentation)

### Opening (30 seconds)
> "What if you had a world-class football analyst available 24/7?
> That's what we built — AI Football Analyst, powered by Google Gemini.
> It can analyze any match, predict outcomes, chat about football,
> and even read tactical formations from images."

### Demo Flow

**1. Match Analyzer (1.5 min)**
- Click "Match Analyzer" tab
- Click "Premier League Example" to auto-fill
- Hit "Analyze Match"
- While loading: *"Gemini is processing match stats like a real pundit"*
- Show result: *"Notice how it breaks down tactics, player impact, and manager ratings"*

**2. Match Predictor (1.5 min)**
- Click "Predictor" tab
- Click "UCL Final" to auto-fill
- Hit "Generate Prediction"
- Show result: *"It gives win probabilities, a scoreline, and explains the key matchup"*

**3. The Gaffer Chatbot (1.5 min)**
- Click "The Gaffer AI" tab
- Ask: *"Why is Manchester United struggling?"*
- While typing: *"This is a conversational AI football expert"*
- Then click the quick-question: "Explain 4-3-3"
- Show how it keeps context across messages

**4. Formation Vision — SHOWSTOPPER (2 min)**
- Click "Formation Vision" tab
- Upload a football formation image
  (draw one quickly on paper and take a phone photo, or use a screenshot)
- Hit "Analyze Formation"
- Show result: *"This is Gemini's multimodal capability — it reads the actual image"*
- Say: *"No other tool does this for football tactics"*

### Closing (30 seconds)
> "In just 30 lines of Flask and Google Gemini's API,
> we've built a complete football intelligence platform.
> This could be used by coaches, journalists, fans, betting analysts.
> The AI backbone is Gemini — accurate, fast, multimodal."

---

## 🧠 Gemini Prompts Used

All prompts use **role prompting** — Gemini is told it's a professional analyst.
Each prompt requests **structured output** with emoji headers for readability.

### Match Analyzer Prompt Key Elements:
- Role: "world-class football analyst with 20+ years experience"
- Structured sections: Summary → Why result happened → Tactics → Players → Stats → Manager verdict
- Tone: "TV panel delivery — confident, specific, insightful"

### Predictor Prompt Key Elements:
- Role: "senior predictions analyst — Opta + FiveThirtyEight + BBC Sport"
- Output: Winner → Scoreline → Probabilities → Key matchup → Tactical preview → X-factor → Confidence
- Instruction: "Be decisive, not wishy-washy"

### Chatbot Prompt Key Elements:
- Persona: "The Gaffer" — elite pundit with encyclopaedic knowledge
- Personality: Confident, witty, backs opinions with reasoning
- Conversation history included for context (last 3 exchanges)

### Image Analyzer Prompt Key Elements:
- Role: "UEFA Pro Licence coach and formation analyst"
- Output: Formation ID → Strengths → Weaknesses → In possession → Out of possession → Style → Teams → Verdict
- Uses Gemini's vision capability (gemini-1.5-flash)

---

## 🚀 Bonus Tips

- For best image analysis, use clear formation diagrams
- The chatbot remembers the last 3 exchanges for context
- All "Quick fill" examples are demo-ready — use them!
- The ticker at the top adds a professional broadcast feel

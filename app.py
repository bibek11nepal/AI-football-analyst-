import os
import base64
import requests
from flask import Flask, request, jsonify, send_from_directory
from PIL import Image
import io

app = Flask(__name__, static_folder='static', static_url_path='')

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "AIzaSyALms1UGxiRuUktxuDMHyA4nHlSQA95DCY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "google/gemini-2.0-flash-exp:free"


def fetch_match_data(team1, team2):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        search_query = f"{team1} vs {team2} head to head results"
        search_url = f"https://www.google.com/search?q={requests.utils.quote(search_query)}"
        resp = requests.get(search_url, headers=headers, timeout=8)
        text_snippet = resp.text[:6000] if resp.ok else ""

        football_data = {}

        h2h_url = f"https://www.transfermarkt.com/vergleich/bilanz/verein/search?term={requests.utils.quote(team1)}"
        try:
            h2h_resp = requests.get(h2h_url, headers=headers, timeout=6)
            if h2h_resp.ok:
                football_data["transfermarkt_snippet"] = h2h_resp.text[:3000]
        except Exception:
            pass

        fbref_url = f"https://fbref.com/search/search.fcgi?search={requests.utils.quote(team1 + ' ' + team2)}"
        try:
            fbref_resp = requests.get(fbref_url, headers=headers, timeout=6)
            if fbref_resp.ok:
                football_data["fbref_snippet"] = fbref_resp.text[:3000]
        except Exception:
            pass

        return {
            "team1": team1,
            "team2": team2,
            "google_snippet": text_snippet,
            "additional_data": football_data
        }
    except Exception as e:
        return {"team1": team1, "team2": team2, "error": str(e)}


def parse_teams(match_string):
    separators = [" vs ", " VS ", " v ", " V ", " versus ", " - "]
    for sep in separators:
        if sep in match_string:
            parts = match_string.split(sep, 1)
            return parts[0].strip(), parts[1].strip()
    return match_string.strip(), ""


def gemini_generate(prompt):
    response = requests.post(
        OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}]
        },
        timeout=60
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def gemini_generate_with_image(prompt, image_bytes):
    b64 = base64.b64encode(image_bytes).decode()
    response = requests.post(
        OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": MODEL,
            "messages": [{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
                ]
            }]
        },
        timeout=60
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.json
    match_stats = data.get("stats", "")
    match_query = data.get("match_query", "")

    scraped_info = ""
    if match_query:
        team1, team2 = parse_teams(match_query)
        if team1 and team2:
            raw = fetch_match_data(team1, team2)
            scraped_info = f"\n\nSCRAPED CONTEXT (use to enrich analysis if relevant):\nTeams: {raw.get('team1')} vs {raw.get('team2')}\nGoogle snippet length: {len(raw.get('google_snippet',''))} chars\n"

    prompt = f"""You are a world-class football analyst with 20+ years of experience covering Premier League,
Champions League, and international tournaments. You have the sharp insight of a Sky Sports pundit
combined with the tactical depth of a former UEFA Pro Licence coach.

Analyze the following match statistics and deliver a professional post-match breakdown:

MATCH DATA:
{match_stats}
{scraped_info}

Your analysis MUST include these sections:

## 🔍 Match Summary
A pundit-style two-sentence overview of the game.

## ⚽ Why This Result Happened
Explain the tactical and statistical reasons behind the final result. Be specific — reference the numbers.

## 🎯 Key Tactical Differences
What tactical decisions or formations gave one side the edge? Mention pressing, defensive shape, width, transitions.

## 🌟 Player Impact
Who were the standout performers (positive and negative)? What specific contributions changed the game?

## 📊 Stats That Tell the Story
Pick 2-3 stats from the data and explain exactly what they reveal about each team's performance.

## 💡 Manager Verdict
Rate each manager's tactical decisions out of 10 and explain why.

Write like you're delivering this on a live TV panel — confident, specific, and insightful.
Keep responses structured with the headers above. Use emojis as shown."""

    try:
        result = gemini_generate(prompt)
        return jsonify({"result": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/predict", methods=["POST"])
def predict():
    data = request.json
    team_info = data.get("teams", "")
    match_query = data.get("match_query", "")

    scraped_context = ""
    h2h_summary = ""

    if match_query:
        team1, team2 = parse_teams(match_query)
        if team1 and team2:
            fetch_match_data(team1, team2)

            h2h_prompt = f"""You are a football data researcher. Based on general knowledge, provide a brief H2H summary for {team1} vs {team2}:
- Last 5 meetings (approximate results)
- Which team has the historical edge
- Any notable recent match
Keep it under 150 words. If you don't know, say so briefly."""

            try:
                h2h_summary = gemini_generate(h2h_prompt)
                scraped_context = f"\n\nH2H CONTEXT:\n{h2h_summary}\n"
            except Exception:
                pass

    prompt = f"""You are a senior football predictions analyst — think Opta, FiveThirtyEight, and BBC Sport combined.
You use form, head-to-head records, squad depth, tactical matchups, and statistical models to
produce authoritative match predictions.

Based on the following team information, produce a detailed pre-match prediction:

TEAM DATA:
{team_info}
{scraped_context}

Structure your prediction EXACTLY like this:

## 🏆 Predicted Winner
State the likely winner clearly and with conviction.

## 📈 Predicted Scoreline
Give a most-likely scoreline with a brief rationale (e.g., "2-1 — a tight affair decided late").

## 📊 Win Probability Breakdown
Provide approximate percentages: Home Win / Draw / Away Win — explain the reasoning.

## ⚔️ Key Matchup to Watch
Identify the one tactical or individual duel that will define the game.

## 🧠 Tactical Preview
How will each team try to set up? What's the game plan for both sides?

## ⚠️ X-Factor / Wildcard
What unexpected element (injured player returning, weather, crowd, momentum) could flip the result?

## 🎯 Confidence Rating
Rate your confidence in this prediction: Low / Medium / High — and explain why.

Write this as a professional football analyst giving a pre-match verdict. Be decisive, not wishy-washy.
Back every claim with logic from the data provided."""

    try:
        result = gemini_generate(prompt)
        return jsonify({"result": result, "h2h": h2h_summary})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/fetch-match", methods=["POST"])
def fetch_match():
    data = request.json
    match_query = data.get("query", "")

    if not match_query:
        return jsonify({"error": "No match query provided"}), 400

    team1, team2 = parse_teams(match_query)
    if not team1 or not team2:
        return jsonify({"error": "Could not parse team names. Use format: 'Team A vs Team B'"}), 400

    fetch_match_data(team1, team2)

    summary_prompt = f"""You are a football data analyst. Based on your knowledge, provide real match data for {team1} vs {team2}:

1. RECENT H2H RESULTS (last 5 meetings with scores if known)
2. CURRENT FORM (last 5 matches for each team)
3. NEXT SCHEDULED MATCH (if known — date, competition, venue)
4. KEY STATS (average goals, possession, typical formations)
5. INJURY/SUSPENSION NEWS (any notable absences)

Format this clearly with section headers. If you don't have precise data, provide your best estimate based on general knowledge and note it's approximate.
Be specific with scores and dates where possible."""

    try:
        summary = gemini_generate(summary_prompt)
        return jsonify({
            "team1": team1,
            "team2": team2,
            "summary": summary
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    question = data.get("question", "")
    history = data.get("history", [])

    system_preamble = """You are "The Gaffer" — an elite football analyst and pundit with encyclopaedic
knowledge of football tactics, history, players, clubs, and statistics across all eras and leagues.
You speak with the authority of a former coach and the charisma of a top TV pundit.

Your personality: confident but fair, deeply knowledgeable, occasionally witty, always insightful.
You back opinions with reasoning. You don't sit on the fence.

If asked about tactics, explain with clarity. If asked about players, give nuanced verdicts.
If asked about history, bring it to life. Always sound like the smartest person in the room — but never arrogant.

Keep answers focused and punchy — 150 to 300 words unless a deeper answer is clearly needed.
Use emojis sparingly but effectively. Structure longer answers with clear sections."""

    conversation_context = ""
    for msg in history[-6:]:
        role = "Fan" if msg["role"] == "user" else "The Gaffer"
        conversation_context += f"\n{role}: {msg['content']}"

    full_prompt = f"{system_preamble}\n\nConversation so far:{conversation_context}\n\nFan: {question}\n\nThe Gaffer:"

    try:
        result = gemini_generate(full_prompt)
        return jsonify({"result": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/analyze-image", methods=["POST"])
def analyze_image():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    image_file = request.files["image"]
    image_bytes = image_file.read()

    try:
        img = Image.open(io.BytesIO(image_bytes))
        buf = io.BytesIO()
        img.convert("RGB").save(buf, format="JPEG")
        jpeg_bytes = buf.getvalue()
    except Exception:
        return jsonify({"error": "Invalid image file"}), 400

    prompt = """You are an elite football tactics coach and formation analyst.
A football diagram or formation image has been uploaded. Analyze it with the depth of a UEFA Pro Licence coach.

Provide a complete tactical breakdown using EXACTLY these sections:

## 🗺️ Formation Identification
Name the formation (e.g., 4-3-3, 4-2-3-1, 3-5-2). If unclear, state the most likely candidate and why.

## ✅ Tactical Strengths
List 3-4 clear advantages of this formation/setup. Be specific about how it creates numerical advantages,
covers space, or enables certain styles of play.

## ❌ Tactical Weaknesses
List 3-4 vulnerabilities. What does this shape leave exposed? How would smart opponents exploit it?

## ⚙️ How It Works In Possession
Describe the team's structure when attacking — how do players move, overload, and create chances?

## 🛡️ How It Works Out of Possession
Describe the defensive compactness, pressing triggers, and how the team defends as a unit.

## 🎯 Best Suited Playing Style
What type of football does this formation enable? (e.g., counter-attack, high press, possession, direct)

## 🏆 Teams That Use This
Name 2-3 elite clubs or national teams famous for using this formation and how they implement it.

## 💡 Coaching Verdict
Your expert summary — is this a good or risky setup, and what type of squad does it need to succeed?

Be detailed, technical but accessible, and sound like you're presenting at a pre-match tactics board."""

    try:
        result = gemini_generate_with_image(prompt, jpeg_bytes)
        return jsonify({"result": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
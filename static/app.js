/* ═══════════════════════════════════════════
   AI Football Analyst — Frontend Logic
   ═══════════════════════════════════════════ */

// ── NAV ──────────────────────────────────────
document.querySelectorAll(".nav-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    const target = btn.dataset.section;
    document.querySelectorAll(".nav-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(target).classList.add("active");
  });
});

// ── LOADING ───────────────────────────────────
function showLoading(msg = "Analyzing...") {
  document.getElementById("loadingText").textContent = msg;
  document.getElementById("loadingOverlay").classList.remove("hidden");
}
function hideLoading() {
  document.getElementById("loadingOverlay").classList.add("hidden");
}

// ── MARKDOWN-LITE RENDERER ────────────────────
// Converts Gemini's markdown to styled HTML
function renderMarkdown(text) {
  return text
    .replace(/^## (.+)$/gm, '<h2>$1</h2>')
    .replace(/^### (.+)$/gm, '<h3>$1</h3>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/^- (.+)$/gm, '<li>$1</li>')
    .replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>')
    .replace(/^(?!<[hul])(.+)$/gm, '<p>$1</p>')
    .replace(/<p><\/p>/g, '');
}

function renderToBox(boxId, text) {
  const box = document.getElementById(boxId);
  box.innerHTML = `<div class="ai-output">${renderMarkdown(text)}</div>`;
  box.scrollTop = 0;
}

function showError(boxId, err) {
  document.getElementById(boxId).innerHTML =
    `<div class="ai-output"><p style="color:#ff6b35;">⚠️ Error: ${err}</p></div>`;
}

// ═══════════════════════════════════════════════
// 1. MATCH ANALYZER
// ═══════════════════════════════════════════════
async function analyzeMatch() {
  const stats = document.getElementById("analyzerInput").value.trim();
  if (!stats) { alert("Please enter some match statistics first."); return; }

  showLoading("Analyzing Match...");
  try {
    const res  = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ stats })
    });
    const data = await res.json();
    if (data.error) showError("analyzerOutput", data.error);
    else renderToBox("analyzerOutput", data.result);
  } catch (e) {
    showError("analyzerOutput", "Connection failed. Is the Flask server running?");
  } finally {
    hideLoading();
  }
}

function fillAnalyzerExample() {
  document.getElementById("analyzerInput").value =
`Manchester City vs Arsenal — Premier League, Matchday 32
Final Score: 2-1

Manchester City Stats:
- Possession: 58% | Passes: 601 (89% accuracy)
- Shots: 18 (7 on target) | xG: 2.3
- Corners: 9 | Fouls: 10 | PPDA: 8.2

Arsenal Stats:
- Possession: 42% | Passes: 389 (83% accuracy)
- Shots: 11 (4 on target) | xG: 1.1
- Corners: 3 | Fouls: 13 | PPDA: 12.7

Goals:
- 34' Erling Haaland (City) — header from De Bruyne cross
- 67' Kevin De Bruyne (City) — long-range strike
- 79' Bukayo Saka (Arsenal) — penalty

Discipline: Thomas Partey (Arsenal) — Yellow 55' | Rodri (City) — Yellow 71'
Man of the Match: Kevin De Bruyne — 2 key passes, 1 goal, 94% pass accuracy, 11 ball recoveries`;
}

function fillAnalyzerExample2() {
  document.getElementById("analyzerInput").value =
`Real Madrid vs Bayern Munich — Champions League Semi-Final, 2nd Leg
Final Score: 2-2 (Real Madrid advance 4-3 on aggregate)

Real Madrid:
- Possession: 44% | Passes: 398 (81% acc) | Shots: 14 (5 on target)
- xG: 1.8 | Press intensity (PPDA): 11.4 | Duels won: 48%

Bayern Munich:
- Possession: 56% | Passes: 512 (87% acc) | Shots: 19 (7 on target)
- xG: 2.6 | Press intensity (PPDA): 7.1 | Duels won: 52%

Goals:
- 22' Harry Kane (Bayern) — penalty
- 45' Vinicius Jr (Real Madrid) — counter-attack finish
- 61' Jamal Musiala (Bayern) — curling shot
- 88' Rodrygo (Real Madrid) — headed equalizer

Key Events: Toni Kroos subbed off 70' (injury). Courtois: 8 saves.`;
}

// ═══════════════════════════════════════════════
// 2. MATCH PREDICTOR
// ═══════════════════════════════════════════════
async function predictMatch() {
  const teams = document.getElementById("predictorInput").value.trim();
  if (!teams) { alert("Please enter team information first."); return; }

  showLoading("Generating Prediction...");
  try {
    const res  = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ teams })
    });
    const data = await res.json();
    if (data.error) showError("predictorOutput", data.error);
    else renderToBox("predictorOutput", data.result);
  } catch (e) {
    showError("predictorOutput", "Connection failed. Is the Flask server running?");
  } finally {
    hideLoading();
  }
}

function fillPredictorExample() {
  document.getElementById("predictorInput").value =
`UPCOMING MATCH: Manchester United vs Tottenham Hotspur
Venue: Old Trafford (home advantage for United)
Competition: Premier League

Manchester United:
- Form (last 5): L W D L W
- Goals scored: 7 | Goals conceded: 9
- Key players: Rashford (8 goals, patchy form), Bruno Fernandes (12 assists), Onana (GK)
- Injuries: Luke Shaw (long-term out), Lisandro Martinez (doubt)
- Home record this season: W5 D3 L4
- Avg xG per game: 1.4 | xGA: 1.7

Tottenham Hotspur:
- Form (last 5): W W W D W
- Goals scored: 13 | Goals conceded: 5
- Key players: Son Heung-min (15 goals), James Maddison (10 assists), Vicario (GK)
- Injuries: None significant
- Away record this season: W6 D2 L4
- Avg xG per game: 1.9 | xGA: 1.1
- Current league position: 4th`;
}

function fillPredictorExample2() {
  document.getElementById("predictorInput").value =
`UPCOMING MATCH: Liverpool vs Real Madrid — Champions League Final
Venue: Wembley Stadium, London (Neutral)

Liverpool:
- UCL Form: W W W W D (5 games)
- Goals: 16 scored | 5 conceded
- Key players: Mohamed Salah (8 UCL goals), Virgil van Dijk (captain), Alisson
- Manager: Arne Slot (attacking high-press system)
- Avg possession in UCL: 55% | High press success rate: 68%

Real Madrid:
- UCL Form: W W D W W (5 games)
- Goals: 14 scored | 7 conceded
- Key players: Vinicius Jr (7 UCL goals), Jude Bellingham (9 goals + 5 assists), Courtois
- Manager: Carlo Ancelotti (flexible low-block to counter system)
- UCL knockout stage record under Ancelotti: W8 D2 L1`;
}

// ═══════════════════════════════════════════════
// 3. FOOTBALL CHATBOT
// ═══════════════════════════════════════════════
let chatHistory = [];

function appendMessage(role, content) {
  const container = document.getElementById("chatMessages");
  const div = document.createElement("div");
  div.className = `chat-msg ${role === "user" ? "user-msg" : "bot-msg"}`;

  const avatar = role === "user" ? "🙋" : "⚽";
  const name   = role === "user" ? "You" : "The Gaffer";

  // Simple markdown for chat
  const formatted = content
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br>');

  div.innerHTML = `
    <div class="msg-avatar">${avatar}</div>
    <div class="msg-bubble"><strong>${name}</strong>${formatted}</div>
  `;
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
}

function showTyping() {
  const container = document.getElementById("chatMessages");
  const div = document.createElement("div");
  div.className = "chat-msg bot-msg typing-bubble";
  div.id = "typingIndicator";
  div.innerHTML = `
    <div class="msg-avatar">⚽</div>
    <div class="msg-bubble">
      <div class="typing-dots"><span></span><span></span><span></span></div>
    </div>
  `;
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
}

function removeTyping() {
  const t = document.getElementById("typingIndicator");
  if (t) t.remove();
}

async function sendChat() {
  const input = document.getElementById("chatInput");
  const question = input.value.trim();
  if (!question) return;

  input.value = "";
  appendMessage("user", question);
  chatHistory.push({ role: "user", content: question });
  showTyping();

  try {
    const res  = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, history: chatHistory })
    });
    const data = await res.json();
    removeTyping();

    const reply = data.result || data.error || "Something went wrong.";
    appendMessage("bot", reply);
    chatHistory.push({ role: "assistant", content: reply });
  } catch (e) {
    removeTyping();
    appendMessage("bot", "⚠️ Connection failed. Make sure the Flask server is running.");
  }
}

function askQuick(question) {
  document.getElementById("chatInput").value = question;
  sendChat();
}

// ═══════════════════════════════════════════════
// 4. IMAGE ANALYZER
// ═══════════════════════════════════════════════
function previewImage(event) {
  const file = event.target.files[0];
  if (!file) return;
  showImagePreview(file);
}

function showImagePreview(file) {
  const preview = document.getElementById("imagePreview");
  const inner   = document.getElementById("uploadInner");
  const btn     = document.getElementById("analyzeImageBtn");

  const reader = new FileReader();
  reader.onload = (e) => {
    preview.src = e.target.result;
    preview.classList.remove("hidden");
    inner.classList.add("hidden");
    btn.disabled = false;
  };
  reader.readAsDataURL(file);
}

function dragOver(event) {
  event.preventDefault();
  document.getElementById("uploadZone").classList.add("drag-over");
}

function dropImage(event) {
  event.preventDefault();
  document.getElementById("uploadZone").classList.remove("drag-over");
  const file = event.dataTransfer.files[0];
  if (file && file.type.startsWith("image/")) {
    document.getElementById("imageInput").files = event.dataTransfer.files;
    showImagePreview(file);
  }
}

async function analyzeImage() {
  const fileInput = document.getElementById("imageInput");
  if (!fileInput.files[0]) { alert("Please upload an image first."); return; }

  const formData = new FormData();
  formData.append("image", fileInput.files[0]);

  showLoading("Reading Formation...");
  try {
    const res  = await fetch("/analyze-image", {
      method: "POST",
      body: formData
    });
    const data = await res.json();
    if (data.error) showError("imageOutput", data.error);
    else renderToBox("imageOutput", data.result);
  } catch (e) {
    showError("imageOutput", "Connection failed. Is the Flask server running?");
  } finally {
    hideLoading();
  }
}

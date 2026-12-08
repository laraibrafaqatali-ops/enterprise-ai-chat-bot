const messagesEl = document.getElementById("messages");
const form = document.getElementById("form");
const input = document.getElementById("input");
const sendBtn = document.getElementById("send");

const GREETING = "Hello, I'm the Nimbus support assistant. How can I help you today?";
let history = []; // conversation memory, sent with every request

function escapeHtml(s) {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

// Minimal safe formatting: paragraphs, bullet lists, **bold**, `code`
function format(text) {
  const inline = (t) => escapeHtml(t)
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/`(.+?)`/g, "<code>$1</code>");
  const html = [];
  let list = [];
  const flush = () => { if (list.length) { html.push("<ul>" + list.join("") + "</ul>"); list = []; } };
  text.split("\n").forEach((line) => {
    const m = line.match(/^\s*[-*•]\s+(.*)/) || line.match(/^\s*\d+[.)]\s+(.*)/);
    if (m) { list.push("<li>" + inline(m[1]) + "</li>"); }
    else { flush(); if (line.trim()) html.push("<p>" + inline(line) + "</p>"); }
  });
  flush();
  return html.join("");
}

function addMessage(text, type) {
  const div = document.createElement("div");
  div.className = "msg " + type;
  if (type === "bot") div.innerHTML = format(text);
  else div.textContent = text;
  messagesEl.appendChild(div);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return div;
}

function showTyping() {
  const div = document.createElement("div");
  div.className = "msg bot";
  div.innerHTML = '<span class="typing"><span></span><span></span><span></span></span>';
  messagesEl.appendChild(div);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return div;
}

function save() {
  try { sessionStorage.setItem("nimbus-history", JSON.stringify(history)); } catch (e) {}
}

function startConversation(saved) {
  messagesEl.innerHTML = "";
  history = saved || [];
  addMessage(GREETING, "bot");
  history.forEach((m) => addMessage(m.content, m.role === "user" ? "user" : "bot"));
  save();
}

async function sendMessage(text) {
  text = text.trim();
  if (!text) { input.focus(); return; } // empty messages are ignored on the client too
  addMessage(text, "user");
  input.value = "";
  autoResize();
  sendBtn.disabled = true;
  const typing = showTyping();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, history }),
    });
    const data = await res.json().catch(() => ({}));
    typing.remove();
    if (!res.ok) {
      addMessage(data.error || "Something went wrong. Please try again.", "error");
    } else {
      history.push({ role: "user", content: text }, { role: "assistant", content: data.reply });
      history = history.slice(-20);
      save();
      addMessage(data.reply, "bot");
    }
  } catch (err) {
    typing.remove();
    addMessage("Cannot reach the server. Check your connection and try again.", "error");
  } finally {
    sendBtn.disabled = false;
    input.focus();
  }
}

function autoResize() {
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 140) + "px";
}

form.addEventListener("submit", (e) => { e.preventDefault(); sendMessage(input.value); });
input.addEventListener("input", autoResize);
input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); }
});
document.querySelectorAll(".topic").forEach((b) =>
  b.addEventListener("click", () => sendMessage(b.dataset.q)));
document.getElementById("newChat").addEventListener("click", () => startConversation([]));

let saved = [];
try { saved = JSON.parse(sessionStorage.getItem("nimbus-history") || "[]"); } catch (e) {}
startConversation(saved);

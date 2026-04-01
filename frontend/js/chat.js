// chat.js — Floating chatbot widget, included on every page

let chatHistory = [];
let chatOpen = false;

function toggleChat() {
  chatOpen = !chatOpen;
  const window_ = document.getElementById("chatbot-window");
  if (chatOpen) {
    window_.classList.add("open");
    document.getElementById("chat-input")?.focus();
  } else {
    window_.classList.remove("open");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const toggleBtn = document.getElementById("chat-toggle");
  if (toggleBtn) toggleBtn.addEventListener("click", toggleChat);
});

async function sendChat() {
  const input = document.getElementById("chat-input");
  const text = input?.value.trim();
  if (!text) return;

  input.value = "";
  appendChatMsg("user", text);
  chatHistory.push({ role: "user", content: text });

  // Loading indicator
  const loadingId = "msg-loading-" + Date.now();
  appendChatMsg("bot", "⋯", loadingId);

  try {
    const data = await sendChatMessage(chatHistory);
    const reply = data.response || "Sorry, I couldn't respond right now.";
    updateChatMsg(loadingId, reply);
    chatHistory.push({ role: "assistant", content: reply });

    // Keep history trimmed to last 10 exchanges
    if (chatHistory.length > 20) {
      chatHistory = chatHistory.slice(-20);
    }
  } catch(e) {
    updateChatMsg(loadingId, "Sorry, I'm having trouble connecting. Try again in a moment.");
  }
}

function appendChatMsg(role, content, id) {
  const messages = document.getElementById("chat-messages");
  if (!messages) return;
  const div = document.createElement("div");
  div.className = `chat-msg ${role}`;
  if (id) div.id = id;
  div.textContent = content;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
}

function updateChatMsg(id, content) {
  const el = document.getElementById(id);
  if (el) el.textContent = content;
}
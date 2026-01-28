/**
 * BeeBUZZ Frontend - Main JavaScript Module
 * 
 * Handles:
 * - Web Speech API integration (recognition + synthesis)
 * - Wake word detection
 * - UI updates and chat management
 * - Reminder scheduling
 * - Backend API communication
 */

/**
 * Append a message to the chat log.
 * 
 * @param {string} text - Message content
 * @param {string} sender - 'bot' or 'user'
 * @param {string} meta - Optional metadata (e.g., "Voice", "Mood: happy")
 */
function appendMessage(text, sender = "bot", meta = "") {
  const log = document.getElementById("chat-log");
  const wrapper = document.createElement("div");
  wrapper.className = `message ${sender}`;
  wrapper.textContent = text;

  const container = document.createElement("div");
  container.appendChild(wrapper);

  if (meta) {
    const metaEl = document.createElement("div");
    metaEl.className = "message-meta";
    metaEl.textContent = meta;
    container.appendChild(metaEl);
  }

  log.appendChild(container);
  log.scrollTop = log.scrollHeight;
}

/**
 * Update the assistant status indicator in the UI.
 * 
 * @param {string} status - One of: 'idle', 'listening', 'thinking', 'speaking'
 */
function setStatus(status) {
  const el = document.getElementById("status-indicator");
  el.className = "status-pill " + status;
  if (status === "idle") el.textContent = "Idle";
  if (status === "listening") el.textContent = "Listening...";
  if (status === "thinking") el.textContent = "Thinking...";
  if (status === "speaking") el.textContent = "Speaking...";
}

/**
 * Update the mood indicator in the UI.
 * 
 * @param {string} mood - One of: 'happy', 'neutral', 'sad', 'angry'
 */
function setMood(mood) {
  const el = document.getElementById("mood-indicator");
  el.className = "mood-pill " + mood;
  el.textContent = mood.charAt(0).toUpperCase() + mood.slice(1);
}

/**
 * Convert text to speech using Web Speech API (SpeechSynthesis).
 * 
 * @param {string} text - Text to speak
 * @param {Function} onend - Optional callback when speech ends
 */
function speak(text, onend) {
  if (!("speechSynthesis" in window)) {
    console.warn("SpeechSynthesis not supported in this browser.");
    onend && onend();
    return;
  }

  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = "en-IN"; // English India, sounds natural with Telugu mix
  utterance.rate = 1.0;
  utterance.pitch = 1.0;
  utterance.onend = () => {
    setStatus("idle");
    if (onend) onend();
  };
  setStatus("speaking");
  window.speechSynthesis.speak(utterance);
}

// Web Speech API for recognition (voice input)
const SpeechRecognition =
  window.SpeechRecognition || window.webkitSpeechRecognition;
let recognition = null;
let isListening = false;

if (SpeechRecognition) {
  recognition = new SpeechRecognition();
  recognition.lang = "en-IN"; // English + Indian accent (works with Telugu mix)
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;

  recognition.onstart = () => {
    isListening = true;
    setStatus("listening");
    document.getElementById("mic-btn").classList.add("listening");
  };

  recognition.onerror = (event) => {
    console.error("Recognition error:", event.error);
    isListening = false;
    setStatus("idle");
    document.getElementById("mic-btn").classList.remove("listening");
  };

  recognition.onend = () => {
    isListening = false;
    setStatus("idle");
    document.getElementById("mic-btn").classList.remove("listening");
  };

  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    const lower = transcript.toLowerCase();

    // Wake words are optional now: if present, strip them from the command
    let commandText = transcript;
    const wakePhrases = ["hey beebuzz", "hi beebuzz"];
    for (const phrase of wakePhrases) {
      const idx = lower.indexOf(phrase);
      if (idx !== -1) {
        const cutIndex = idx + phrase.length;
        commandText = transcript.slice(cutIndex).trim() || transcript;
        break;
      }
    }

    document.getElementById("text-input").value = commandText;
    handleUserText(commandText, true);
  };
} else {
  console.warn("Web Speech API not supported in this browser.");
}

// Reminder handling in frontend
const reminders = [];

function addReminder(reminder) {
  // reminder: { message, remind_at, minutes_from_now }
  reminders.push(reminder);

  const list = document.getElementById("reminder-list");

  const li = document.createElement("li");
  li.className = "reminder-item";

  const when = new Date(reminder.remind_at);
  const timeString = when.toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });

  li.innerHTML = `
    <div>
      ${reminder.message}
      <span class="badge">in ${reminder.minutes_from_now} min</span>
    </div>
    <time>At ${timeString}</time>
  `;

  list.appendChild(li);

  // Schedule notification in the browser (approx, using setTimeout)
  const delayMs = reminder.minutes_from_now * 60 * 1000;
  setTimeout(() => {
    const msg = `Reminder: ${reminder.message}`;
    appendMessage(msg, "bot", "Reminder");
    speak(msg);
    // Optional: show a browser notification if permitted
    if ("Notification" in window && Notification.permission === "granted") {
      new Notification("BeeBUZZ Reminder", { body: reminder.message });
    }
  }, delayMs);
}

async function handleUserText(text, fromVoice = false) {
  const trimmed = text.trim();
  if (!trimmed) return;

  // Show user message in chat
  appendMessage(trimmed, "user", fromVoice ? "Voice" : "Typed");
  document.getElementById("text-input").value = "";

  setStatus("thinking");

  try {
    const response = await fetch("http://127.0.0.1:5000/api/process", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: trimmed }),
    });

    if (!response.ok) {
      throw new Error("Server error: " + response.status);
    }

    const data = await response.json();
    const reply = data.reply || "Hmm, konchem ardam kaledu, mali cheppu ra.";
    const mood = data.mood || "neutral";
    const extra = data.extra || {};

    setMood(mood);
    appendMessage(reply, "bot", "Mood: " + mood);
    speak(reply);

    // Handle extra actions from backend
    if (extra.open_url) {
      // Open Google or any other URL in a new tab
      window.open(extra.open_url, "_blank");
    }

    if (extra.reminder) {
      addReminder(extra.reminder);
    }
  } catch (err) {
    console.error(err);
    setStatus("idle");
    appendMessage(
      "Oops, backend ki connect kaledu. Flask server run chesthunnava?",
      "bot"
    );
  }
}

// DOM event wiring
window.addEventListener("DOMContentLoaded", () => {
  const micBtn = document.getElementById("mic-btn");
  const sendBtn = document.getElementById("send-btn");
  const textInput = document.getElementById("text-input");

  // Ask for notification permission early for reminders
  if ("Notification" in window && Notification.permission === "default") {
    Notification.requestPermission().catch(() => {});
  }

  micBtn.addEventListener("click", () => {
    if (!recognition) {
      alert("Web Speech API not supported in this browser.");
      return;
    }
    if (isListening) {
      recognition.stop();
    } else {
      recognition.start();
    }
  });

  sendBtn.addEventListener("click", () => {
    handleUserText(textInput.value, false);
  });

  textInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      handleUserText(textInput.value, false);
    }
  });

  // Intro message
  appendMessage(
    "Hi ra! Nenu BeeBUZZ. Mic meeda click chesi Telugu + English lo matladu, lekapothe type chesi 'Send' nokku.",
    "bot"
  );
  speak(
    "Hi ra! Nenu Bee Buzz. Mic meeda click chesi Telugu plus English lo matladu, leka type chesi send nokku."
  );
});


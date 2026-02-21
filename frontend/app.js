/**
 * app.js — FutbolBot Frontend Ana Modülü
 * ═══════════════════════════════════════════
 *
 * Proje  : FutbolBot — Yapay Zeka Destekli Futbol Haberleri Asistanı
 * Dosya  : frontend/app.js
 * Amaç   : Tarayıcı tarafındaki tüm etkileşimi yönetir:
 *           - SSE (Server-Sent Events) ile streaming yanıt alma
 *           - Typewriter efekti ile mesaj görüntüleme
 *           - Konuşma geçmişi yönetimi
 *           - Saiğlık kontrolü (Ollama bağlantı durumu)
 *           - Basit Markdown → HTML dönüşümü
 *           - Mesaj balonu oluşturma ve animasyonlar
 * Yazar  : FutbolBot Geliştirici
 * Tarih  : 2026-02
 *
 * Veri Akışı:
 *   [Kullanıcı Mesaj] → POST /api/chat → SSE Stream → [Typewriter Görüntüleme]
 */

// ─── DOM Elemanları ───
const chatContainer = document.getElementById("chat-container");
const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const statusDot = document.getElementById("status-dot");
const statusText = document.getElementById("status-text");

// ─── Konuşma Geçmişi ───
let conversationHistory = [];
let isStreaming = false;

// ─── Başlangıç ───
document.addEventListener("DOMContentLoaded", () => {
    checkHealth();
    setupTextarea();
    setInterval(checkHealth, 30000); // 30 saniyede bir kontrol
});

// ─── Sağlık Kontrolü ───
async function checkHealth() {
    try {
        const resp = await fetch("/api/health");
        const data = await resp.json();
        if (data.ollama === "connected") {
            statusDot.className = "w-2.5 h-2.5 rounded-full bg-green-500";
            statusText.textContent = "Bağlı";
        } else {
            statusDot.className = "w-2.5 h-2.5 rounded-full bg-red-500";
            statusText.textContent = "Ollama bağlı değil";
        }
    } catch {
        statusDot.className = "w-2.5 h-2.5 rounded-full bg-red-500";
        statusText.textContent = "Sunucu kapalı";
    }
}

// ─── Textarea Ayarları ───
function setupTextarea() {
    userInput.addEventListener("input", () => {
        userInput.style.height = "auto";
        userInput.style.height = Math.min(userInput.scrollHeight, 128) + "px";
        sendBtn.disabled = !userInput.value.trim() || isStreaming;
    });

    userInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            if (userInput.value.trim() && !isStreaming) {
                chatForm.dispatchEvent(new Event("submit"));
            }
        }
    });
}

// ─── Form Gönderimi ───
chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const message = userInput.value.trim();
    if (!message || isStreaming) return;

    userInput.value = "";
    userInput.style.height = "auto";
    sendBtn.disabled = true;

    sendMessage(message);
});

// ─── Hızlı Mesaj Gönder ───
function sendQuickMessage(text) {
    if (isStreaming) return;
    sendMessage(text.trim());
}

// ─── Mesaj Gönder & Streaming Al ───
async function sendMessage(message) {
    isStreaming = true;
    sendBtn.disabled = true;

    // Kullanıcı mesajını göster
    appendMessage("user", message);
    conversationHistory.push({ role: "user", content: message });

    // Bot mesaj balonunu oluştur (boş — typewriter dolduracak)
    const botBubble = appendMessage("bot", "", true);
    const contentEl = botBubble.querySelector(".message-content");
    contentEl.classList.add("cursor-blink");

    // Typing indicator
    showTypingIndicator(contentEl);

    let fullResponse = "";

    try {
        const resp = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                message: message,
                history: conversationHistory.slice(-10),
            }),
        });

        if (!resp.ok) throw new Error("Sunucu hatası");

        const reader = resp.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        // İlk chunk geldiğinde typing indicator'ı kaldır
        let firstChunk = true;

        while (true) {
            const { value, done } = await reader.read();
            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split("\n");
            buffer = lines.pop(); // Son eksik satırı sakla

            for (const line of lines) {
                if (!line.startsWith("data: ")) continue;
                const payload = line.slice(6).trim();

                if (payload === "[DONE]") continue;

                try {
                    const parsed = JSON.parse(payload);
                    if (parsed.error) {
                        fullResponse += `\n⚠️ Hata: ${parsed.error}`;
                        contentEl.innerHTML = formatMarkdown(fullResponse);
                        continue;
                    }
                    if (parsed.content) {
                        if (firstChunk) {
                            removeTypingIndicator(contentEl);
                            firstChunk = false;
                        }
                        fullResponse += parsed.content;
                        contentEl.innerHTML = formatMarkdown(fullResponse);
                        scrollToBottom();
                    }
                } catch {
                    // JSON parse hatası — atla
                }
            }
        }
    } catch (err) {
        removeTypingIndicator(contentEl);
        fullResponse = "⚠️ Bağlantı hatası. Lütfen Ollama servisinin çalıştığından emin olun.";
        contentEl.innerHTML = formatMarkdown(fullResponse);
    }

    contentEl.classList.remove("cursor-blink");
    conversationHistory.push({ role: "assistant", content: fullResponse });

    isStreaming = false;
    sendBtn.disabled = !userInput.value.trim();
    scrollToBottom();
}

// ─── Mesaj Balonu Oluştur ───
function appendMessage(role, content, isEmpty = false) {
    const wrapper = document.createElement("div");
    wrapper.className = `flex items-start gap-3 max-w-3xl mx-auto msg-enter ${role === "user" ? "flex-row-reverse" : ""}`;

    const avatar = document.createElement("div");
    if (role === "bot") {
        avatar.className = "w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center text-sm shrink-0 mt-1 shadow-md shadow-primary-600/20";
        avatar.textContent = "⚽";
    } else {
        avatar.className = "w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center text-sm shrink-0 mt-1 shadow-md shadow-blue-600/20";
        avatar.innerHTML = `<svg class="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clip-rule="evenodd"/></svg>`;
    }

    const bubble = document.createElement("div");
    if (role === "bot") {
        bubble.className = "bg-dark-700 rounded-2xl rounded-tl-sm px-4 py-3 max-w-[85%] shadow-md";
    } else {
        bubble.className = "bg-primary-600/20 border border-primary-500/20 rounded-2xl rounded-tr-sm px-4 py-3 max-w-[85%] shadow-md";
    }

    const contentDiv = document.createElement("div");
    contentDiv.className = "message-content text-sm leading-relaxed text-gray-200";
    if (!isEmpty) {
        contentDiv.innerHTML = formatMarkdown(content);
    }

    bubble.appendChild(contentDiv);
    wrapper.appendChild(avatar);
    wrapper.appendChild(bubble);
    chatContainer.appendChild(wrapper);
    scrollToBottom();

    return wrapper;
}

// ─── Typing Indicator ───
function showTypingIndicator(container) {
    const indicator = document.createElement("div");
    indicator.className = "typing-indicator";
    indicator.id = "typing-ind";
    indicator.innerHTML = "<span></span><span></span><span></span>";
    container.appendChild(indicator);
    scrollToBottom();
}

function removeTypingIndicator(container) {
    const ind = container.querySelector("#typing-ind");
    if (ind) ind.remove();
}

// ─── Markdown → HTML (basit) ───
function formatMarkdown(text) {
    if (!text) return "";

    let html = text
        // Code blocks
        .replace(/```(\w*)\n([\s\S]*?)```/g, '<pre class="bg-dark-900 rounded-lg p-3 my-2 overflow-x-auto text-xs"><code>$2</code></pre>')
        // Inline code
        .replace(/`([^`]+)`/g, '<code class="bg-dark-900 px-1.5 py-0.5 rounded text-xs text-primary-300">$1</code>')
        // Bold
        .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
        // Italic
        .replace(/\*(.+?)\*/g, "<em>$1</em>")
        // Links
        .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>')
        // Headers
        .replace(/^### (.+)$/gm, '<h3 class="text-base font-semibold text-primary-300 mt-3 mb-1">$1</h3>')
        .replace(/^## (.+)$/gm, '<h2 class="text-lg font-semibold text-primary-300 mt-3 mb-1">$1</h2>')
        // Unordered lists
        .replace(/^[-•] (.+)$/gm, '<li>$1</li>')
        // Numbered lists
        .replace(/^\d+\. (.+)$/gm, '<li>$1</li>')
        // Line breaks
        .replace(/\n\n/g, "</p><p>")
        .replace(/\n/g, "<br />");

    // Wrap consecutive <li> in <ul>
    html = html.replace(/(<li>.*?<\/li>(?:<br \/>)?)+/gs, (match) => {
        const cleaned = match.replace(/<br \/>/g, "");
        return `<ul class="list-disc pl-5 my-1">${cleaned}</ul>`;
    });

    return `<p>${html}</p>`.replace(/<p><\/p>/g, "");
}

// ─── Scroll ───
function scrollToBottom() {
    requestAnimationFrame(() => {
        chatContainer.scrollTop = chatContainer.scrollHeight;
    });
}

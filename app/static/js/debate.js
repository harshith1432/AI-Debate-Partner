/**
 * debate.js — Debate Arena Logic
 * Manages: chat flow, AI responses, scoring, fallacy display,
 *           improvement modal, summary modal, voice integration
 */
(function() {
    'use strict';

    // ── State ──
    let debate = null;
    let aiOpening = '';
    let token = localStorage.getItem('debate_token');
    let timerSec = 0;
    let timerInterval = null;
    let isSending = false;
    let autoVoice = false;  // TTS auto-play toggle
    let debateEnded = false;

    const chatWindow = document.getElementById('chatWindow');
    const userInput  = document.getElementById('userInput');
    const sendBtn    = document.getElementById('sendBtn');
    const sendText   = document.getElementById('sendText');
    const sendSpinner= document.getElementById('sendSpinner');
    const voiceBtn   = document.getElementById('voiceBtn');

    // ── Init ──
    function init() {
        // Load debate from localStorage
        const stored = localStorage.getItem('current_debate');
        if (!stored) { window.location.href = '/debate/topics'; return; }
        debate = JSON.parse(stored);
        aiOpening = localStorage.getItem('ai_opening') || '';

        // Populate sidebar
        document.getElementById('topicTitle').textContent = debate.topic;
        document.getElementById('topicCategory').textContent = debate.category || 'Debate';
        document.getElementById('diffBadge').textContent = debate.difficulty;
        document.getElementById('stanceBadge').textContent = 'You: ' + debate.user_stance;

        // Show AI opening message
        chatWindow.innerHTML = '';
        if (aiOpening) {
            appendMessage('ai', aiOpening);
            // Speak opening
            setTimeout(() => { if (window.VoiceModule) window.VoiceModule.speak(aiOpening); }, 300);
        }

        // Start timer
        startTimer();

        // Voice button
        if (voiceBtn) {
            voiceBtn.addEventListener('click', toggleVoice);
        }
    }

    // ── Timer ──
    function startTimer() {
        timerInterval = setInterval(() => {
            timerSec++;
            const m = String(Math.floor(timerSec / 60)).padStart(2, '0');
            const s = String(timerSec % 60).padStart(2, '0');
            const el = document.getElementById('timer');
            if (el) el.textContent = `${m}:${s}`;
        }, 1000);
    }

    // ── Voice Toggle ──
    function toggleVoice() {
        if (!window.VoiceModule) return;
        if (window.VoiceModule.isListening()) {
            const transcript = window.VoiceModule.stopListening();
            if (transcript && userInput) {
                userInput.value = transcript;
                // Auto-send after voice capture
                setTimeout(sendMessage, 300);
            }
        } else {
            window.VoiceModule.startListening({
                voiceBtn: voiceBtn,
                inputEl: userInput,
                statusEl: document.getElementById('voiceStatus'),
            });
        }
    }

    // ── Append Message Bubble ──
    function appendMessage(sender, content) {
        // Remove start placeholder
        const startMsg = document.getElementById('chatStartMsg');
        if (startMsg) startMsg.remove();

        const row = document.createElement('div');
        row.className = `msg-row ${sender === 'user' ? 'user-row' : 'ai-row'}`;

        const now = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        const avatarLabel = sender === 'user' ? (getUser()?.name?.[0]?.toUpperCase() || 'Y') : '🤖';
        const avatarClass = sender === 'user' ? 'user-av' : 'ai-av';

        row.innerHTML = `
            <div class="msg-av ${avatarClass}">${avatarLabel}</div>
            <div class="msg-content">
                <div class="msg-bbl">${escapeHtml(content)}</div>
                <div class="msg-time">${now}</div>
            </div>`;
        chatWindow.appendChild(row);
        scrollChat();
        return row;
    }

    // ── Typing Indicator ──
    function showTyping() {
        const row = document.createElement('div');
        row.className = 'msg-row ai-row';
        row.id = 'typingRow';
        row.innerHTML = `
            <div class="msg-av ai-av">🤖</div>
            <div class="msg-content">
                <div class="typing-indicator">
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                </div>
            </div>`;
        chatWindow.appendChild(row);
        scrollChat();
    }

    function hideTyping() {
        const row = document.getElementById('typingRow');
        if (row) row.remove();
    }

    function scrollChat() {
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }

    // ── Update Score Panel ──
    function updateScores(score) {
        const panel = document.getElementById('scoreBars');
        if (!panel) return;

        const bars = [
            { label: 'Clarity', value: score.clarity, color: '#6c63ff' },
            { label: 'Logic', value: score.logic, color: '#06b6d4' },
            { label: 'Evidence', value: score.evidence, color: '#10b981' },
            { label: 'Confidence', value: score.confidence, color: '#f59e0b' },
        ];

        panel.innerHTML = bars.map(b => `
            <div class="score-bar-wrap">
                <div class="sbar-label"><span>${b.label}</span><span>${b.value}/10</span></div>
                <div class="sbar-track"><div class="sbar-fill" style="width:${b.value * 10}%;background:${b.color}"></div></div>
            </div>`).join('');

        // Ring display
        const ring = document.getElementById('totalScoreDisplay');
        const circle = document.getElementById('scoreCircle');
        const ringText = document.getElementById('ringText');
        if (ring && circle && ringText) {
            ring.style.display = 'flex';
            const pct = (score.total / 100);
            const circumference = 263.9;
            circle.style.strokeDashoffset = circumference - (circumference * pct);
            ringText.textContent = score.total;
        }
    }

    // ── Show Fallacy Alert ──
    function showFallacies(fallacies) {
        const alert = document.getElementById('fallacyAlert');
        const list = document.getElementById('fallacyList');
        if (!alert || !list || !fallacies.length) return;
        list.innerHTML = fallacies.map(f =>
            `<div class="fallacy-item"><strong>${f.name}:</strong> ${f.explanation}</div>`
        ).join('');
        alert.classList.remove('hidden');
    }

    // ── Show Improvement Modal ──
    function showImprovement(data) {
        document.getElementById('rewrittenBox').textContent = data.rewritten || '';
        const tipsList = document.getElementById('tipsList');
        tipsList.innerHTML = (data.tips || []).map(t => `<li>${t}</li>`).join('');
        openModal('improveModal');
    }

    // ── Main: Send Message ──
    window.sendMessage = async function() {
        if (isSending || debateEnded) return;
        const text = userInput.value.trim();
        if (!text) return;
        if (!token) { window.location.href = '/login'; return; }

        isSending = true;
        userInput.value = '';
        sendBtn.disabled = true;
        sendText.textContent = 'Sending...';
        sendSpinner.classList.remove('hidden');

        // Stop any TTS
        if (window.VoiceModule) window.VoiceModule.cancelSpeech();

        // Append user message
        appendMessage('user', text);
        showTyping();

        try {
            const res = await fetch('/api/debate/message', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
                body: JSON.stringify({ debate_id: debate.id, message: text })
            });
            const data = await res.json();
            hideTyping();

            if (res.ok) {
                // AI response
                appendMessage('ai', data.ai_response);
                // Speak AI response
                if (window.VoiceModule) window.VoiceModule.speak(data.ai_response);
                // Update scores
                if (data.score) updateScores(data.score);
                // Fallacies
                if (data.fallacies?.length) showFallacies(data.fallacies);
                // Show improvement after a short delay
                if (data.improvement) {
                    setTimeout(() => showImprovement(data.improvement), 1200);
                }
                // Update streak display
                if (data.streak?.current_streak > 0) {
                    const sw = document.getElementById('streakBadge');
                    const sn = document.getElementById('streakNum');
                    if (sw) sw.style.display = 'block';
                    if (sn) sn.textContent = data.streak.current_streak;
                }
            } else {
                appendMessage('ai', '⚠️ ' + (data.error || 'Failed to get AI response. Please try again.'));
            }
        } catch (e) {
            hideTyping();
            appendMessage('ai', '⚠️ Network error. Please check your connection.');
        } finally {
            isSending = false;
            sendBtn.disabled = false;
            sendText.textContent = 'Send';
            sendSpinner.classList.add('hidden');
            userInput.focus();
        }
    };

    // ── End Debate ──
    window.endDebate = async function() {
        if (debateEnded) return;
        if (!confirm('Are you sure you want to end this debate?')) return;
        if (window.VoiceModule) window.VoiceModule.cancelSpeech();
        clearInterval(timerInterval);

        const btn = document.getElementById('endBtn');
        btn.textContent = 'Generating Summary...';
        btn.disabled = true;
        debateEnded = true;

        try {
            const res = await fetch('/api/debate/end', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
                body: JSON.stringify({ debate_id: debate.id })
            });
            const data = await res.json();
            if (res.ok) {
                showSummary(data.summary, data.debate);
                // Update current debate in localStorage
                if (data.debate) localStorage.setItem('last_debate', JSON.stringify(data.debate));
            } else {
                alert(data.error || 'Failed to end debate');
                btn.disabled = false;
                btn.textContent = '🏁 End Debate';
                debateEnded = false;
            }
        } catch(e) {
            alert('Network error');
            btn.disabled = false;
        }
    };

    // ── Show Summary ──
    function showSummary(summary, debate) {
        const winner = summary.winner;
        const icons = { user: '🏆', ai: '🤖', draw: '🤝' };
        const texts = { user: 'You Won! 🎉', ai: 'AI Wins', draw: "It's a Draw!" };
        const colors = { user: 'rgba(16,185,129,0.15)', ai: 'rgba(239,68,68,0.15)', draw: 'rgba(168,85,247,0.15)' };

        document.getElementById('winnerIcon').textContent = icons[winner] || '🤝';
        document.getElementById('winnerText').textContent = texts[winner] || "It's a Draw!";
        document.getElementById('winnerScore').textContent = `Average Score: ${summary.avg_score || 0}/100`;
        document.getElementById('winnerBanner').style.background = `linear-gradient(135deg, ${colors[winner]}, transparent)`;

        document.getElementById('userSummary').textContent = summary.user_summary || '';
        document.getElementById('aiSummary').textContent = summary.ai_summary || '';
        document.getElementById('overallFeedback').textContent = summary.overall_feedback || '';

        const strengthsList = document.getElementById('strengthsList');
        const weaknessesList = document.getElementById('weaknessesList');
        strengthsList.innerHTML = (summary.user_strengths || []).map(s => `<li>${s}</li>`).join('');
        weaknessesList.innerHTML = (summary.user_weaknesses || []).map(w => `<li>${w}</li>`).join('');

        const planList = document.getElementById('planList');
        planList.innerHTML = (summary.improvement_plan || []).map((step, i) => `
            <div class="plan-step">
                <div class="plan-step-num">${i + 1}</div>
                <p>${step}</p>
            </div>`).join('');

        openModal('summaryModal');
    }
    // ── Copy Summary ──
    window.copySummaryText = function() {
        const winner = document.getElementById('winnerText').textContent;
        const score = document.getElementById('winnerScore').textContent;
        const feedback = document.getElementById('overallFeedback').textContent;
        const text = `AI Debate Result:\n\n${winner}\n${score}\n\nFeedback: ${feedback}\n\nDebated at AI Debate Partner`;
        
        navigator.clipboard.writeText(text).then(() => {
            const btn = document.querySelector('[onclick="copySummaryText()"]');
            const original = btn.innerHTML;
            btn.innerHTML = '<i class="fas fa-check"></i> Copied!';
            setTimeout(() => btn.innerHTML = original, 2000);
        });
    };

    // ── Show Summary ──

    // ── Tab Switching ──
    window.showTab = function(tabId, btn) {
        document.querySelectorAll('.summary-content').forEach(t => t.classList.add('hidden'));
        document.querySelectorAll('.summary-tab').forEach(b => b.classList.remove('active'));
        document.getElementById(tabId)?.classList.remove('hidden');
        btn.classList.add('active');
    };

    // ── Modal Helpers ──
    window.openModal = function(id) {
        document.getElementById(id)?.classList.add('active');
    };
    window.closeModal = function(id) {
        document.getElementById(id)?.classList.remove('active');
    };

    // Close modals on overlay click
    document.querySelectorAll('.modal-overlay').forEach(overlay => {
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) overlay.classList.remove('active');
        });
    });

    // ── Navigation ──
    window.goToDashboard = function() { window.location.href = '/dashboard'; };
    window.shareResult = function() {
        const last = localStorage.getItem('last_debate');
        if (last) {
            const d = JSON.parse(last);
            window.location.href = `/share/${d.id}`;
        }
    };

    // ── Key handler ──
    window.handleKey = function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            window.sendMessage();
        }
    };

    // ── Helpers ──
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.appendChild(document.createTextNode(text));
        return div.innerHTML;
    }
    function getUser() {
        try { return JSON.parse(localStorage.getItem('debate_user')); } catch(e) { return null; }
    }

    // ── Boot ──
    document.addEventListener('DOMContentLoaded', init);
})();

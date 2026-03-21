/**
 * voice.js — Web Speech API Module for DebateAI
 * Handles: SpeechRecognition (STT) + SpeechSynthesis (TTS)
 * Designed for smooth, low-latency voice capture
 */

(function(window) {
    'use strict';

    // ── Browser Compatibility ──
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const SpeechGrammarList = window.SpeechGrammarList || window.webkitSpeechGrammarList;
    const synth = window.speechSynthesis;

    let recognition = null;
    let isListening = false;
    let finalTranscript = '';
    let interimTranscript = '';
    let silenceTimer = null;
    let voiceBtn = null;
    let inputEl = null;
    let statusEl = null;
    let preferredVoice = null;

    // ── STT Setup ──
    function setupRecognition() {
        if (!SpeechRecognition) {
            console.warn('Web Speech API not supported in this browser.');
            return null;
        }
        const rec = new SpeechRecognition();
        rec.continuous = true;           // Keep listening until we stop
        rec.interimResults = true;       // Get real-time partial results
        rec.maxAlternatives = 1;
        rec.lang = 'en-US';

        rec.onstart = () => {
            isListening = true;
            finalTranscript = '';
            interimTranscript = '';
            if (voiceBtn) voiceBtn.classList.add('listening');
            if (statusEl) statusEl.classList.remove('hidden');
        };

        rec.onresult = (event) => {
            clearTimeout(silenceTimer);
            interimTranscript = '';
            for (let i = event.resultIndex; i < event.results.length; i++) {
                const transcript = event.results[i][0].transcript;
                if (event.results[i].isFinal) {
                    finalTranscript += transcript + ' ';
                } else {
                    interimTranscript += transcript;
                }
            }
            // Show live partial results in input
            if (inputEl) {
                inputEl.value = finalTranscript + interimTranscript;
                inputEl.scrollTop = inputEl.scrollHeight;
            }
            // Auto-stop after 2.0s of silence (smooth capture without delay)
            silenceTimer = setTimeout(() => {
                if (finalTranscript.trim()) {
                    stopListening();
                }
            }, 2000);
        };

        rec.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
            stopListening();
            if (event.error === 'not-allowed') {
                alert('Microphone access denied. Please allow microphone in browser settings.');
            } else if (event.error !== 'aborted') {
                // Restart on transient errors
                setTimeout(() => { if (isListening) startListening(); }, 500);
            }
        };

        rec.onend = () => {
            if (isListening) {
                // Auto-restart to keep listening (continuous capture)
                try { rec.start(); } catch(e) {}
            } else {
                cleanup();
            }
        };

        return rec;
    }

    function cleanup() {
        isListening = false;
        if (voiceBtn) voiceBtn.classList.remove('listening');
        if (statusEl) statusEl.classList.add('hidden');
        clearTimeout(silenceTimer);
    }

    // ── Public: Start Listening ──
    function startListening(options = {}) {
        if (!SpeechRecognition) {
            alert('Your browser does not support voice input. Please use Chrome or Edge.');
            return;
        }
        if (isListening) { stopListening(); return; }

        voiceBtn = options.voiceBtn || document.getElementById('voiceBtn');
        inputEl = options.inputEl || document.getElementById('userInput');
        statusEl = options.statusEl || document.getElementById('voiceStatus');

        // Cancel any ongoing TTS before listening
        if (synth && synth.speaking) synth.cancel();

        recognition = setupRecognition();
        if (!recognition) return;

        try {
            recognition.start();
        } catch(e) {
            console.error('Recognition start error:', e);
        }
    }

    // ── Public: Stop Listening ──
    function stopListening() {
        isListening = false;
        clearTimeout(silenceTimer);
        if (recognition) {
            try { recognition.stop(); } catch(e) {}
        }
        cleanup();
        return finalTranscript.trim();
    }

    // ── TTS Voice Preloading ──
    function loadVoices() {
        if (!synth) return;
        const voices = synth.getVoices();
        // Prefer high-quality English voices
        const preferred = [
            'Google UK English Male', 'Google US English', 'Microsoft Mark',
            'Microsoft David', 'Alex', 'Daniel', 'en-US', 'en-GB'
        ];
        for (const name of preferred) {
            const v = voices.find(v => v.name.includes(name) || v.lang.includes(name));
            if (v) { preferredVoice = v; break; }
        }
        if (!preferredVoice && voices.length > 0) {
            // Pick any English voice
            preferredVoice = voices.find(v => v.lang.startsWith('en')) || voices[0];
        }
    }

    if (synth) {
        loadVoices();
        synth.onvoiceschanged = loadVoices;
    }

    // ── Public: Speak Text ──
    function speak(text, options = {}) {
        if (!synth) return;
        // Cancel any current speech immediately
        synth.cancel();

        // Clean text: remove markdown-like formatting
        const clean = text
            .replace(/\*\*/g, '')
            .replace(/\*/g, '')
            .replace(/_{1,2}/g, '')
            .replace(/#+ /g, '')
            .replace(/\n+/g, ' ')
            .trim();

        if (!clean) return;

        // Split into sentences for faster TTS start
        const sentences = clean.match(/[^.!?]+[.!?]*/g) || [clean];
        let index = 0;

        function speakNext() {
            if (index >= sentences.length) {
                if (options.onEnd) options.onEnd();
                return;
            }
            const chunk = sentences[index++].trim();
            if (!chunk) { speakNext(); return; }

            const utter = new SpeechSynthesisUtterance(chunk);
            utter.voice = preferredVoice;
            utter.rate = options.rate || 0.95;   // Slightly slower for clarity
            utter.pitch = options.pitch || 0.95;
            utter.volume = options.volume || 1.0;
            utter.lang = 'en-US';
            utter.onend = speakNext;
            utter.onerror = (e) => {
                console.error('TTS error:', e);
                speakNext();
            };
            synth.speak(utter);
        }

        speakNext();
    }

    // ── Public: Cancel TTS ──
    function cancelSpeech() {
        if (synth) synth.cancel();
    }

    // ── Public: Check if supported ──
    function isSTTSupported() { return !!SpeechRecognition; }
    function isTTSSupported() { return !!synth; }

    // ── Expose API ──
    window.VoiceModule = {
        startListening,
        stopListening,
        speak,
        cancelSpeech,
        isSTTSupported,
        isTTSSupported,
        isListening: () => isListening,
    };

})(window);

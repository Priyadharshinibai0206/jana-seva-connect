const LANGUAGE_CODES = {
  ta: "ta-IN",
  en: "en-IN",
  hi: "hi-IN"
};

export function createVoiceInput({ onText, onState, onError }) {
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Recognition) {
    return {
      supported: false,
      listening: false,
      start() {
        onError("Speech recognition is not supported in this browser. Please use Chrome or type your complaint.");
      },
      stop() {}
    };
  }

  const recognition = new Recognition();
  recognition.continuous = true;
  recognition.interimResults = true;

  const voice = {
    supported: true,
    listening: false,
    baseText: ""
  };

  recognition.onstart = () => {
    voice.listening = true;
    onState("listening");
  };

  recognition.onend = () => {
    voice.listening = false;
    onState("idle");
  };

  recognition.onerror = (event) => {
    voice.listening = false;
    onState("idle");
    const messages = {
      "not-allowed": "Microphone permission was blocked. Allow microphone access or type your complaint.",
      "no-speech": "No speech was heard. Try again or type your complaint.",
      "audio-capture": "No microphone was found. Connect a microphone or type your complaint.",
      "network": "Speech recognition needs an internet connection. Try again or type your complaint."
    };
    if (event.error !== "aborted") onError(messages[event.error] || "Speech recognition failed. Please type your complaint.");
  };

  recognition.onresult = (event) => {
    let finalText = "";
    let interimText = "";
    for (let i = 0; i < event.results.length; i += 1) {
      const spoken = event.results[i][0].transcript;
      if (event.results[i].isFinal) finalText += spoken + " ";
      else interimText += spoken;
    }
    onText(`${voice.baseText ? `${voice.baseText} ` : ""}${finalText}${interimText}`.trim());
  };

  voice.start = (language, existingText = "") => {
    voice.baseText = existingText.trim();
    recognition.lang = LANGUAGE_CODES[language] || "ta-IN";
    try {
      recognition.start();
    } catch {
    }
  };

  voice.stop = () => {
    if (voice.listening) recognition.stop();
  };

  return voice;
}

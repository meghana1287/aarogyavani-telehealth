import re

with open(r'c:\Users\jagad\OneDrive\Desktop\project\frontend\src\pages\SymptomAnalysis.jsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Define the replacement block
new_voice_logic = """
  // SpeechRecognition refs
  const recognitionRef = useRef(null);
  const sessionTranscriptRef = useRef('');

  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      const recognition = new SpeechRecognition();
      recognition.continuous = true;
      recognition.interimResults = true;
      recognitionRef.current = recognition;
    }
  }, []);

  const toggleListening = async () => {
    if (isListening) {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      setIsListening(false);
      return;
    }

    if (!recognitionRef.current) {
      alert("Speech recognition is not supported in this browser. Please use Chrome, Edge, or Safari.");
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      stream.getTracks().forEach(track => track.stop());
    } catch (err) {
      console.error('Error accessing microphone:', err);
      alert('Microphone access denied. Please allow microphone permissions in your browser.');
      setIsListening(false);
      return;
    }

    try {
      const recognition = recognitionRef.current;
      recognition.lang = currentLang.bcp47;
      
      // Start with whatever is already in the text box
      sessionTranscriptRef.current = transcript ? transcript + " " : "";

      recognition.onstart = () => {
        setIsListening(true);
        setIsEditing(true);
      };

      recognition.onresult = (event) => {
        let currentInterim = '';
        let currentFinal = '';

        for (let i = event.resultIndex; i < event.results.length; i++) {
          const result = event.results[i];
          if (result.isFinal) {
            currentFinal += result[0].transcript + ' ';
          } else {
            currentInterim += result[0].transcript;
          }
        }

        if (currentFinal) {
          sessionTranscriptRef.current += currentFinal;
        }
        
        setTranscript(sessionTranscriptRef.current + currentInterim);
      };

      recognition.onerror = (event) => {
        console.error("Speech recognition error", event.error);
        if (event.error === 'not-allowed') {
          alert('Microphone access denied. Please check your browser permissions.');
        } else if (event.error === 'no-speech') {
          // ignore this one
        } else if (event.error === 'network') {
          alert('Network failure occurred during speech recognition. Please check your connection.');
        } else {
          alert(`Speech recognition error: ${event.error}`);
        }
        setIsListening(false);
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognition.start();
    } catch (err) {
      console.error('Error starting recognition:', err);
      alert('Failed to start speech recognition. Please try again.');
      setIsListening(false);
    }
  };
"""

# Replace the MediaRecorder refs and toggleListening
old_logic_pattern = re.compile(
    r"  // MediaRecorder refs.*?const toggleListening = async \(\) => \{.*?\n  \};\n",
    re.DOTALL
)

new_content = old_logic_pattern.sub(new_voice_logic, content)

with open(r'c:\Users\jagad\OneDrive\Desktop\project\frontend\src\pages\SymptomAnalysis.jsx', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Updated voice logic successfully!")

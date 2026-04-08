document.addEventListener('DOMContentLoaded', () => {
    const resultId = document.getElementById('result-id').value;
    const micBtn = document.getElementById('mic-btn');
    const chatHistory = document.getElementById('chat-history');
    const statusText = document.getElementById('interviewer-status');
    const instructionText = document.getElementById('instruction-text');
    const faceEl = document.getElementById('interviewer-face');
    const codeEditorContainer = document.getElementById('code-editor-container');
    const codeInput = document.getElementById('code-input');
    const closeEditorBtn = document.getElementById('close-editor-btn');
    const mcqContainer = document.getElementById('mcq-container');
    const mcqOptions = document.getElementById('mcq-options');
    const submitMcqBtn = document.getElementById('submit-mcq-btn');
    const timerContainer = document.getElementById('timer-container');
    const timeLeftSpan = document.getElementById('time-left');
    const submitCodeBtn = document.getElementById('submit-code-btn');
    
    let timerInterval = null;
    if (closeEditorBtn) {
        closeEditorBtn.addEventListener('click', () => {
            codeEditorContainer.style.display = 'none';
            chatHistory.style.display = 'flex';
        });
    }

    if (submitCodeBtn) {
        submitCodeBtn.addEventListener('click', () => {
            submitAnswer("I have submitted my code.");
        });
    }

    if (submitMcqBtn) {
    submitMcqBtn.addEventListener('click', () => {

        console.log("Submit clicked");

        const selected = document.querySelector('input[name="mcq_answer"]:checked');
        const fallbackInput = document.getElementById('fallback-aptitude-input');

        if (!selected && (!fallbackInput || fallbackInput.value.trim() === '')) {
            alert("Please select or type an answer before submitting.");
            return;
        }

        if (timerInterval) {
            clearInterval(timerInterval);
            timerInterval = null;
        }

        const answer = selected ? selected.value : fallbackInput.value.trim();
        console.log("Answer:", answer);

        submitAnswer(answer);
    });
}
    
    let isRecording = false;
    let currentQuestionId = null;
    let recognition = null;
    let synth = window.speechSynthesis;
    let voices = [];
    
    // Setup Web Speech API for recognition
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        recognition = new SpeechRecognition();
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = 'en-US';
        
        recognition.onstart = () => {
            isRecording = true;
            micBtn.classList.add('recording');
            micBtn.innerHTML = '<i class="fa-solid fa-stop"></i>';
            statusText.innerText = "Listening...";
            statusText.style.color = "var(--success)";
            instructionText.innerText = "Click the stop button when you are done answering.";
            
            // Add user message placeholder
            addUserMessagePlaceholder();
        };
        
        let finalTranscript = '';
        recognition.onresult = (event) => {
            let interimTranscript = '';
            for (let i = event.resultIndex; i < event.results.length; ++i) {
                if (event.results[i].isFinal) {
                    finalTranscript += event.results[i][0].transcript;
                } else {
                    interimTranscript += event.results[i][0].transcript;
                }
            }
            updateUserMessage(finalTranscript + ' <span style="opacity:0.5">' + interimTranscript + '</span>');
        };
        
        recognition.onerror = (event) => {
            console.error('Speech recognition error', event.error);
            stopRecording();
            statusText.innerText = "Error listening. Try again.";
        };
        
        recognition.onend = () => {
            if (isRecording) {
                // Was stopped manually or timed out
                submitAnswer(finalTranscript);
                stopUIForRecording();
                finalTranscript = '';
            }
        };
    } else {
        alert("Your browser does not support Speech Recognition. Please use Chrome or Edge.");
        micBtn.style.display = 'none';
    }

    // Toggle Mic
    micBtn.addEventListener('click', () => {
        if (!isRecording) {
            recognition.start();
        } else {
            recognition.stop();
        }
    });
    
    function stopRecording() {
        if (isRecording) {
            recognition.stop();
        }
    }
    
    function stopUIForRecording() {
        isRecording = false;
        micBtn.classList.remove('recording');
        micBtn.innerHTML = '<i class="fa-solid fa-microphone"></i>';
        micBtn.disabled = true;
        statusText.innerText = "Analyzing...";
        statusText.style.color = "var(--text-muted)";
        instructionText.innerText = "Please wait...";
    }

    // Load voices
    function loadVoices() {
        voices = synth.getVoices();
    }
    loadVoices();
    if (speechSynthesis.onvoiceschanged !== undefined) {
        speechSynthesis.onvoiceschanged = loadVoices;
    }

    function speakText(text, callback) {
        const pageTypeEl = document.getElementById('page-type');
        const pageType = pageTypeEl ? pageTypeEl.value : 'General';
        
        if (pageType === 'Aptitude' || pageType === 'Technical') {
            if (callback) callback();
            return;
        }

        if (synth.speaking) {
            synth.cancel();
        }
        
        const utterThis = new SpeechSynthesisUtterance(text);
        
        // Find a decent voice (preferred Google US English or en-US)
        let selectedVoice = voices.find(v => v.name.includes('Google UK English Male') || v.name.includes('Google US English') || (v.lang === 'en-US' && v.name.includes('Male')));
        if (selectedVoice) {
            utterThis.voice = selectedVoice;
        }
        
        utterThis.rate = 1.0;
        utterThis.pitch = 1.0;
        
        utterThis.onstart = () => {
            faceEl.classList.add('speaking-anim');
            statusText.innerText = "Speaking...";
            statusText.style.color = "var(--accent)";
            micBtn.disabled = true;
            instructionText.innerText = "Wait for the interviewer to finish.";
        };
        
        utterThis.onend = () => {
            faceEl.classList.remove('speaking-anim');
            statusText.innerText = "Waiting for your answer";
            statusText.style.color = "var(--text-muted)";
            micBtn.disabled = false;
            instructionText.innerText = "Click the mic button to start your answer.";
            if (callback) callback();
        };
        
        utterThis.onerror = (event) => {
            console.error('SpeechSynthesisUtterance.onerror', event);
            faceEl.classList.remove('speaking-anim');
            micBtn.disabled = false;
        };
        
        addAIMessage(text);
        synth.speak(utterThis);
    }
    
    // UI Updates
    function addAIMessage(text) {
        // Clear placeholder if it's the first message
        if(chatHistory.innerHTML.includes('Conversation will appear here...')) {
            chatHistory.innerHTML = '';
        }
        
        const div = document.createElement('div');
        div.className = 'msg msg-ai';
        div.innerHTML = `<strong>Interviewer:</strong><br>${text}`;
        chatHistory.appendChild(div);
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }
    
    let currentUserMsgEl = null;
    function addUserMessagePlaceholder() {
        currentUserMsgEl = document.createElement('div');
        currentUserMsgEl.className = 'msg msg-user';
        currentUserMsgEl.innerHTML = `<strong>You:</strong><br><em>Listening...</em>`;
        chatHistory.appendChild(currentUserMsgEl);
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }
    
    function updateUserMessage(htmlText) {
        if (currentUserMsgEl) {
            currentUserMsgEl.innerHTML = `<strong>You:</strong><br>${htmlText}`;
            chatHistory.scrollTop = chatHistory.scrollHeight;
        }
    }

    // API Interactions
    function fetchNextQuestion() {
        statusText.innerText = "Thinking...";
        fetch(`/api/question/${resultId}`)
            .then(res => res.json())
            .then(data => {
                if (data.status === 'completed') {
                    speakText("Thank you. We have completed the interview. You will now be redirected to your feedback.", () => {
                        setTimeout(() => {
                            window.location.href = `/feedback/${resultId}`;
                        }, 2000);
                    });
                } else if (data.status === 'success') {
                    currentQuestionId = data.question.id;
                    const qText = data.question.text;
                    const qRound = data.question.round;
                    
                    // Page Routing Logic
                    const pageTypeEl = document.getElementById('page-type');
                    const pageType = pageTypeEl ? pageTypeEl.value : 'General';
                    
                    let targetPageType = 'General';
                    if (qRound === 'Coding' || qRound === 'Technical' || qRound === 'Tech') targetPageType = 'Technical';
                    else if (qRound === 'Aptitude') targetPageType = 'Aptitude';
                    else targetPageType = 'HR';
                    
                    if (pageType !== 'General' && pageType !== targetPageType) {
                        statusText.innerText = `Loading ${qRound} round...`;
                        window.location.reload();
                        return;
                    }

                    if (timerInterval) clearInterval(timerInterval);
                    if (timerContainer) timerContainer.style.display = 'none';
                    if (mcqContainer) mcqContainer.style.display = 'none';
                    
                    if (targetPageType === 'Technical' && codeEditorContainer) {
                        if (chatHistory) chatHistory.style.display = 'none';
                        const techQText = document.getElementById('technical-question-text');
                        if (techQText) techQText.innerText = qText;
                        codeEditorContainer.style.display = 'flex';
                        codeInput.value = ''; // clear previous
                    } else if (targetPageType === 'Aptitude') {
                        if (chatHistory) chatHistory.style.display = 'flex';
                        if (codeEditorContainer) codeEditorContainer.style.display = 'none';
                        
                        // Setup Timer
                        if (timerContainer) {
                            timerContainer.style.display = 'block';
                            let timeLeft = 60;
                            timeLeftSpan.innerText = timeLeft;
                            timerInterval = setInterval(() => {
                                timeLeft--;
                                timeLeftSpan.innerText = timeLeft;
                                if (timeLeft <= 0) {
    clearInterval(timerInterval);
    timerInterval = null;
    submitAnswer("Time expired.");
}
                            }, 1000);
                        }
                        
                        // Setup MCQ options
                        if (mcqContainer) mcqContainer.style.display = 'flex'; // ALWAYS show container so Submit is accessible!
                        
                        if (data.question.options) {
                            const mcqOptions = document.getElementById('mcq-options');
                            if (mcqOptions) {
                                mcqOptions.innerHTML = '';
                                try {
                                    let opts = data.question.options;
                                    let loopGuard = 0;
                                    while (typeof opts === 'string' && loopGuard < 3) {
                                        opts = JSON.parse(opts);
                                        loopGuard++;
                                    }
                                    
                                    if (typeof opts === 'object' && !Array.isArray(opts)) {
                                        opts = Object.values(opts);
                                    }
                                    if (!Array.isArray(opts)) {
                                        opts = [data.question.options]; // Last resort fail-safe fallback securely
                                    }
                                        
                                    opts.forEach((opt, idx) => {
                                        mcqOptions.innerHTML += `
                                        <label style="color: var(--text-main); cursor: pointer; display: flex; align-items: center; gap: 0.5rem; padding: 0.5rem; background: rgba(255,255,255,0.05); border-radius: 4px;">
                                            <input type="radio" name="mcq_answer" value="${opt}" id="mcq_opt_${idx}">
                                            <span>${opt}</span>
                                        </label>`;
                                    });
                                } catch(e) {
                                    console.error("Could not parse options", e);
                                    mcqOptions.innerHTML += `<p style="color:red;">Error loading options dynamically</p>`;
                                }
                            }
                        } else {
                            // Fallback if options are totally missing from database schema to avoid locking the user out.
                            const mcqOptions = document.getElementById('mcq-options');
                            if (mcqOptions) {
                                mcqOptions.innerHTML = `
                                <textarea id="fallback-aptitude-input" class="form-control" style="background: rgba(255,255,255,0.05); color: var(--text-main); border: 1px solid rgba(255,255,255,0.2); width: 100%; min-height: 80px;" placeholder="Type your answer here because options were not provided..."></textarea>
                                `;
                            }
                        }
                    } else {
                        if (chatHistory) chatHistory.style.display = 'flex';
                        if (codeEditorContainer) codeEditorContainer.style.display = 'none';
                    }
                    
                    if (targetPageType === 'Aptitude') {
                        const aptQText = document.getElementById('aptitude-question-text');
                        if (aptQText) aptQText.innerText = qText;
                    } else if (targetPageType !== 'Technical') {
                        setTimeout(() => {
                            speakText(`This is a ${qRound} question. ` + qText);
                        }, 1000);
                    }
                } else {
                    statusText.innerText = "Error: " + data.error;
                }
            })
            .catch(err => {
                console.error("Error fetching question", err);
                statusText.innerText = "Network Error";
            });
    }

    function submitAnswer(text) {
        if (!text || text.trim() === '') {
            text = "(No audible response)";
        }
        updateUserMessage(text); // finalize UI
const codeVal = codeEditorContainer && codeEditorContainer.style.display !== 'none'
    ? codeInput.value
    : '';        
        
        fetch(`/api/answer/${resultId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                question_id: currentQuestionId,
                answer: text,
                code_answer: codeVal
            })
        })
        .then(res => res.json())
        .then(data => {
            if (data.status === 'success') {
                if (data.feedback && data.feedback !== '') {
                    const pageTypeEl = document.getElementById('page-type');
                    const pageType = pageTypeEl ? pageTypeEl.value : 'General';
                    
                    if (pageType === 'Aptitude' || pageType === 'Technical') {
                        setTimeout(fetchNextQuestion, 500);
                    } else {
                        addAIMessage(data.feedback);
                        speakText(data.feedback, () => {
                            setTimeout(fetchNextQuestion, 500);
                        });
                    }
                } else {
                    setTimeout(fetchNextQuestion, 1000);
                }
            } else {
                console.error("Backend error recorded, advancing anyway:", data.error);
                setTimeout(fetchNextQuestion, 1000);
            }
        })
        .catch(err => {
            console.error("Network/Fetch error recorded, advancing anyway:", err);
            setTimeout(fetchNextQuestion, 1000);
        });
    }

    // Start flow
    setTimeout(() => {
        const pageTypeEl = document.getElementById('page-type');
        const pageType = pageTypeEl ? pageTypeEl.value : 'General';
        if (pageType === 'Aptitude' || pageType === 'Technical') {
            fetchNextQuestion();
        } else {
            speakText("Hello, welcome to the interview workspace. Let's begin.", fetchNextQuestion);
        }
    }, 1000);

});

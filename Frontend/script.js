document.addEventListener("DOMContentLoaded", function () {
    const chatBox = document.getElementById("chatbox");
    const userInput = document.getElementById("userInput");
    const sendBtn = document.getElementById("sendBtn");
    let chatHistory = [];
    
    // Verify elements are found
    console.log("🔍 Element check:");
    console.log("📦 chatBox:", chatBox);
    console.log("📝 userInput:", userInput);
    console.log("🔘 sendBtn:", sendBtn);
    
    if (!sendBtn) {
        console.error("❌ CRITICAL: Send button not found!");
        return;
    }
    
    // Streaming control variables
    let isStreaming = false;
    let currentAbortController = null;
    let currentReader = null;
    
    // 🧪 TEST: Comprehensive testing functions (remove after debugging)
    window.testButtonTransform = function() {
        console.log("🧪 Testing button transformation...");
        console.log("Before - Text:", sendBtn.innerHTML, "Classes:", sendBtn.className);
        updateSendButton(true);
        console.log("After Stop - Text:", sendBtn.innerHTML, "Classes:", sendBtn.className);
        setTimeout(() => {
            updateSendButton(false);
            console.log("After Send - Text:", sendBtn.innerHTML, "Classes:", sendBtn.className);
        }, 2000);
    };
    
    window.testFullFlow = function() {
        console.log("🧪 Testing full send flow...");
        userInput.value = "Test message";
        console.log("Input set to:", userInput.value);
        sendMessage();
    };
    
    window.testBackendConnection = async function() {
        console.log("🧪 Testing backend connection...");
        try {
            const response = await fetch("/api/test", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({test: "frontend connection"})
            });
            const data = await response.json();
            console.log("✅ Backend connection successful:", data);
        } catch (error) {
            console.error("❌ Backend connection failed:", error);
        }
    };

    // Add event listener to send button
    sendBtn.addEventListener("click", function() {
        console.log("🖱️ BUTTON CLICKED!");
        console.log("📊 Current state - isStreaming:", isStreaming);
        console.log("📊 Button before click - Text:", sendBtn.innerHTML, "Classes:", sendBtn.className);
        
        if (isStreaming) {
            console.log("🛑 Stopping streaming...");
            stopStreaming();
        } else {
            console.log("📤 Sending message...");
            sendMessage();
        }
        
        console.log("📊 Button after action - Text:", sendBtn.innerHTML, "Classes:", sendBtn.className);
    });

    // Add event listener for Enter key
    userInput.addEventListener("keypress", function(event) {
        if (event.key === "Enter") {
            event.preventDefault();
            if (!isStreaming) {
                sendMessage();
            }
        }
    });

    // Add keyboard shortcut to stop generation (Escape key)
    document.addEventListener("keydown", function(event) {
        if (event.key === "Escape" && isStreaming) {
            event.preventDefault();
            stopStreaming();
        }
    });

    // Function to update button state
    function updateSendButton(streaming) {
        console.log("🔄 updateSendButton called with:", streaming);
        
        if (!sendBtn) {
            console.error("CRITICAL: sendBtn element not found!");
            return;
        }
        
        console.log("📊 Before update - Text:", sendBtn.innerHTML, "Classes:", sendBtn.className);
        
        if (streaming) {
            console.log("🔴 Setting STOP mode...");
            sendBtn.innerHTML = "⏹️ Stop";
            sendBtn.classList.add("stop-btn");
            sendBtn.setAttribute("aria-label", "Stop generation");
            sendBtn.title = "Click to stop response generation";
            sendBtn.disabled = false;
            
            // Force style application
            sendBtn.style.backgroundColor = "#dc3545";
            sendBtn.style.borderColor = "#dc3545";
            
            if (userInput) {
                userInput.disabled = true;
                userInput.placeholder = "Generation in progress...";
            }
        } else {
            console.log("🟢 Setting SEND mode...");
            sendBtn.innerHTML = "📤 Send";
            sendBtn.classList.remove("stop-btn");
            sendBtn.setAttribute("aria-label", "Send message");
            sendBtn.title = "Send your message";
            sendBtn.disabled = false;
            
            // Reset to original styles
            sendBtn.style.backgroundColor = "";
            sendBtn.style.borderColor = "";
            
            if (userInput) {
                userInput.disabled = false;
                userInput.placeholder = "Ask us anything...";
            }
        }
        
        console.log("📊 After update - Text:", sendBtn.innerHTML, "Classes:", sendBtn.className);
        
        // Force DOM repaint to ensure visual update
        sendBtn.offsetHeight;
    }

    // Function to stop streaming
    function stopStreaming() {
        console.log("🛑 Stopping stream generation...");
        
        // Clean up abort controller
        if (currentAbortController) {
            currentAbortController.abort();
            currentAbortController = null;
        }
        
        // Clean up reader
        if (currentReader) {
            try {
                currentReader.cancel();
            } catch (error) {
                console.log("Reader already cancelled:", error);
            }
            currentReader = null;
        }
        
        // Reset streaming state
        isStreaming = false;
        updateSendButton(false);
        
        // Add a cancelled message with timestamp
        const timestamp = new Date().toLocaleTimeString();
        appendMessage("AI", `🚫 Response generation stopped by user at ${timestamp}`);
        
        // Scroll to show the cancellation message
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    function sendMessage() {
        console.log("🚀 sendMessage function called!");
        let message = userInput.value.trim();
        console.log("💬 Message content:", message);
        
        // Prevent multiple concurrent messages
        if (!message) {
            console.log("❌ No message - exiting");
            return;
        }
        
        if (isStreaming) {
            console.log("❌ Already streaming - showing alert");
            alert("Please wait for the current response to complete before sending another message.");
            return;
        }

        console.log("✅ Setting streaming state and updating button...");
        // IMMEDIATELY update UI state to prevent race conditions
        isStreaming = true;
        updateSendButton(true);
        
        console.log("📊 After updateSendButton - isStreaming:", isStreaming, "Button text:", sendBtn.innerHTML);

        // Create abort controller for this request
        currentAbortController = new AbortController();
        
        // Add fail-safe timeout to prevent stuck streaming state (30 seconds max)
        const streamingTimeout = setTimeout(() => {
            if (isStreaming) {
                console.warn("⚠️ Streaming timeout reached - force stopping");
                stopStreaming();
                appendMessage("AI", "⏱️ Response generation timed out. Please try again.");
            }
        }, 30000);

        // Append user message
        appendMessage("User", message);
        userInput.value = ""; // Clear input field

        // Save message in chat history
        chatHistory.push({ sender: "User", message });



        // Test the button transformation immediately (before network request)
        console.log("🧪 Button should now be in STOP mode. Current state:");
        console.log("📊 Text:", sendBtn.innerHTML);
        console.log("📊 Classes:", sendBtn.className);
        console.log("📊 Style backgroundColor:", sendBtn.style.backgroundColor);
        
        // ✅ Send request to FastAPI backend with thinking option
        console.log("📡 Starting fetch request...");
        fetch("/query_deepseek_r1/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ 
                query: message,
                show_thinking: true  // Set to true to enable thinking content for testing
            }),
            signal: currentAbortController.signal  // Add abort signal
        })
        .then(response => {
            if (!response.ok) {
                throw new Error("⚠️ Error fetching response");
            }
            currentReader = response.body.getReader(); // Store reader reference
            return currentReader; // ✅ Read response as stream
        })
        .then(async reader => {
            // Create bot message container with thinking and answer sections
            let messageElement = document.createElement("div");
            messageElement.classList.add("message", "bot-message");
            
            let messageContent = document.createElement("div");
            messageContent.classList.add("message-content");
            
            let iconElement = document.createElement("img");
            iconElement.src = "/static/img/bot.png";
            iconElement.classList.add("logo");
            
            // Create thinking section (collapsible)
            let thinkingContainer = document.createElement("div");
            thinkingContainer.classList.add("thinking-container");
            thinkingContainer.style.display = "none"; // Hidden by default (JS-controlled)
            
            let thinkingToggle = document.createElement("button");
            thinkingToggle.textContent = "💭 Show Thinking";
            thinkingToggle.classList.add("thinking-toggle");
            // Inline style defaults; will be changed to 'block' when thinking text arrives
            thinkingToggle.style.display = 'none';
            thinkingToggle.style.cssText = `
                background: #f0f0f0;
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 12px;
                cursor: pointer;
                margin-bottom: 8px;
            `;
            
            let thinkingContent = document.createElement("div");
            thinkingContent.classList.add("thinking-content");
            thinkingContent.style.cssText = `
                background: #f9f9f9;
                border-left: 3px solid #007bff;
                padding: 8px;
                margin: 8px 0;
                font-style: italic;
                color: #666;
                border-radius: 4px;
            `;
            
            // Create answer section
            let answerElement = document.createElement("div");
            answerElement.classList.add("answer-content");
            
            // Assemble the message structure
            messageContent.appendChild(iconElement);
            
            let contentWrapper = document.createElement("div");
            contentWrapper.appendChild(thinkingToggle);
            contentWrapper.appendChild(thinkingContainer);
            thinkingContainer.appendChild(thinkingContent);
            contentWrapper.appendChild(answerElement);
            
            messageContent.appendChild(contentWrapper);
            messageElement.appendChild(messageContent);
            chatBox.appendChild(messageElement);
            

            
            // Toggle thinking visibility
            thinkingToggle.addEventListener("click", function() {
                const isHidden = thinkingContainer.style.display === "none" || 
                               window.getComputedStyle(thinkingContainer).display === "none";
                
                if (isHidden) {
                    thinkingContainer.style.display = "block";
                    thinkingToggle.innerHTML = "💭 Hide Thinking";
                } else {
                    thinkingContainer.style.display = "none";
                    thinkingToggle.innerHTML = "💭 Show Thinking";
                    // Reset auto-shown flag when manually hidden
                    thinkingContainer.dataset.autoShown = "false";
                }
            });
            
            // Start reading the stream with OpenWebUI-style thinking/answer separation
            let decoder = new TextDecoder();
            let streamState = {
                thinking: { text: "", hasContent: false },
                answer: { text: "" },
                isInThinking: false
            };

            // Simple marker patterns (matching OpenWebUI)
            const patterns = {
                thinkingStart: [
                    { regex: /<think>/gi, type: "tag" },
                    { regex: /<thinking>/gi, type: "tag" }
                ],
                thinkingEnd: [
                    { regex: /<\/think>/gi, type: "tag" },
                    { regex: /<\/thinking>/gi, type: "tag" }
                ]
            };

            // Optimized content processing to reduce flickering
            let updateQueue = { thinking: false, answer: false };
            
            function processStreamContent(chunk) {
                let text = chunk;
                
                // Handle backend "THINKING:" prefix chunks
                if (text.startsWith("THINKING:")) {
                    let thinkingText = text.substring(9);
                    streamState.thinking.text += thinkingText;
                    streamState.thinking.hasContent = true;
                    updateQueue.thinking = true;
                    return;
                }
                
                // Handle <think> tags (like OpenWebUI)
                if (text.includes("<think>")) {
                    let parts = text.split("<think>");
                    
                    // Add content before <think> to answer (if any)
                    if (parts[0]) {
                        streamState.answer.text += parts[0];
                        updateQueue.answer = true;
                    }
                    
                    // Process thinking content
                    if (parts[1]) {
                        streamState.isInThinking = true;
                        let thinkingContent = parts[1];
                        
                        // Check if thinking ends in same chunk
                        if (thinkingContent.includes("</think>")) {
                            let thinkParts = thinkingContent.split("</think>");
                            if (thinkParts[0]) {
                                streamState.thinking.text += thinkParts[0];
                                streamState.thinking.hasContent = true;
                                updateQueue.thinking = true;
                            }
                            
                            // Add answer content after </think>
                            if (thinkParts[1]) {
                                streamState.answer.text += thinkParts[1];
                                updateQueue.answer = true;
                            }
                            streamState.isInThinking = false;
                        } else {
                            // Thinking continues
                            streamState.thinking.text += thinkingContent;
                            streamState.thinking.hasContent = true;
                            updateQueue.thinking = true;
                        }
                    }
                } else if (text.includes("</think>") && streamState.isInThinking) {
                    let parts = text.split("</think>");
                    
                    // Add content before </think> to thinking
                    if (parts[0]) {
                        streamState.thinking.text += parts[0];
                        streamState.thinking.hasContent = true;
                        updateQueue.thinking = true;
                    }
                    
                    // Add content after </think> to answer
                    if (parts[1]) {
                        streamState.answer.text += parts[1];
                        updateQueue.answer = true;
                    }
                    
                    streamState.isInThinking = false;
                } else {
                    // Regular content - add to appropriate section
                    if (streamState.isInThinking) {
                        streamState.thinking.text += text;
                        streamState.thinking.hasContent = true;
                        updateQueue.thinking = true;
                    } else {
                        streamState.answer.text += text;
                        updateQueue.answer = true;
                    }
                }
            }
            
            // Batched update function to reduce DOM manipulation
            function flushUpdates() {
                if (updateQueue.thinking) {
                    updateThinkingDisplay();
                    updateQueue.thinking = false;
                }
                if (updateQueue.answer) {
                    updateAnswerDisplay();
                    updateQueue.answer = false;
                }
            }

            // UI update functions
            function updateThinkingDisplay() {
                // Prevent unnecessary DOM updates that cause flickering
                if (thinkingContent.textContent !== streamState.thinking.text) {
                    thinkingContent.textContent = streamState.thinking.text;
                }
                
                if (streamState.thinking.hasContent && streamState.thinking.text.trim()) {
                    // Show the thinking toggle button when thinking content exists
                    if (thinkingToggle.style.display !== "block") {
                        thinkingToggle.style.display = "block";
                    }
                    
                    // Check if container is hidden using computed style or direct check
                    const containerDisplayStyle = window.getComputedStyle(thinkingContainer).display;
                    const isContainerHidden = containerDisplayStyle === "none";
                    
                    // Auto-show thinking container when content arrives (only once)
                    if (isContainerHidden && !thinkingContainer.dataset.autoShown) {
                        thinkingContainer.style.display = "block";
                        thinkingContainer.dataset.autoShown = "true";
                        thinkingToggle.innerHTML = "💭 Hide Thinking";
                    }
                    
                    // Update toggle text only when container is hidden and not during auto-show
                    if (isContainerHidden && !thinkingContainer.dataset.autoShown) {
                        let expectedText = streamState.isInThinking ? 
                            "💭 Show Thinking <span style='color: #007bff; animation: pulse 1.5s infinite;'>●</span>" : 
                            "💭 Show Thinking";
                        
                        if (thinkingToggle.innerHTML !== expectedText) {
                            thinkingToggle.innerHTML = expectedText;
                        }
                    }

                }
            }

            function updateAnswerDisplay() {
                // Use a more efficient update method to prevent flickering
                if (answerElement.textContent !== streamState.answer.text) {
                    answerElement.textContent = streamState.answer.text;
                }
                
                // Only set typing indicator once, not on every update
                if (!streamState.isInThinking && streamState.answer.text.length > 0 && !answerElement.classList.contains('typing')) {
                    answerElement.style.borderRight = "2px solid #007bff";
                    answerElement.style.animation = "blink 1s infinite";
                    answerElement.classList.add('typing');
                }
            }

            function finializeDisplay() {
                // Remove typing indicators cleanly
                if (answerElement) {
                    answerElement.style.borderRight = "none";
                    answerElement.style.animation = "none";
                    answerElement.classList.remove('typing');
                    answerElement.style.whiteSpace = "pre-wrap";
                    answerElement.style.lineHeight = "1.6";
                }
                
                // Update thinking toggle to final state
                if (thinkingToggle) {
                    if (streamState.thinking.hasContent) {
                        thinkingToggle.innerHTML = "💭 Show Thinking";
                        thinkingToggle.style.display = "block";
                    } else {
                        thinkingToggle.style.display = "none";
                    }
                }

                // CRITICAL: Reset streaming state and UI
                isStreaming = false;
                updateSendButton(false);
                currentReader = null;
                currentAbortController = null;
            }

            // Main streaming loop
            try {
                let chunkCount = 0;
                
                while (true) {
                    // Check if streaming was aborted
                    if (currentAbortController && currentAbortController.signal.aborted) {
                        break;
                    }
                    
                    // Ensure stop button is visible during streaming
                    if (chunkCount === 0) {
                        updateSendButton(true);
                    }

                    const { value, done } = await reader.read();
                    if (done) {
                        clearTimeout(streamingTimeout);
                        finializeDisplay();
                        break;
                    }

                    chunkCount++;
                    let chunk = decoder.decode(value, { stream: true });
                    processStreamContent(chunk);
                    
                    // Batch DOM updates to prevent flickering
                    flushUpdates();

                    // Auto-scroll as content grows (throttled to prevent excessive scrolling)
                    chatBox.scrollTop = chatBox.scrollHeight;

                    // Enhanced debugging (reduced frequency)
                    if (Math.random() < 0.1) { // Only log 10% of chunks to reduce console spam
                        console.log("Chunk:", chunk);
                        console.log("State:", {
                            isInThinking: streamState.isInThinking,
                            thinkingLength: streamState.thinking.text.length,
                            answerLength: streamState.answer.text.length
                        });
                    }
                }
            } catch (error) {
                clearTimeout(streamingTimeout);
                if (error.name === 'AbortError') {
                    console.log('Streaming aborted by user');
                } else {
                    console.error('Streaming error:', error);
                }
                finializeDisplay();
            }

            // Save completed response in chat history (answer only)
            chatHistory.push({ sender: "AI", message: streamState.answer.text });
        })
        .catch(error => {
            console.error("🚨 Fetch error:", error);
            clearTimeout(streamingTimeout);
            
            if (error.name === 'AbortError') {
                console.log("🚫 Request was aborted by user");
                // State already reset by stopStreaming() - don't show error message
            } else {
                // ALWAYS reset UI state on any error to prevent stuck state
                console.log("🚨 Network/Server error - force resetting UI state");
                isStreaming = false;
                updateSendButton(false);
                currentReader = null;
                currentAbortController = null;
                
                // Show user-friendly error message
                const errorMsg = error.message.includes('Failed to fetch') 
                    ? "⚠️ Cannot connect to server. Please check if the server is running and try again."
                    : "⚠️ Network error occurred. Please try again.";
                    
                appendMessage("AI", errorMsg);
                console.log("Error details:", error.message);
            }
        });
    }

    function appendMessage(sender, text) {
        const messageElement = document.createElement("div");
        messageElement.classList.add("message", sender === "AI" ? "bot-message" : "user-message");

        if (sender === "User") {
            // For user messages, just add the text directly
            messageElement.textContent = text;
        } else {
            // For AI messages, create with image and content
            const messageContent = document.createElement("div");
            messageContent.classList.add("message-content");

            const iconElement = document.createElement("img");
            iconElement.src = "/static/img/bot.png";
            iconElement.classList.add("logo");

            const textElement = document.createElement("span");
            textElement.textContent = text;

            messageContent.appendChild(iconElement);
            messageContent.appendChild(textElement);
            messageElement.appendChild(messageContent);
        }

        chatBox.appendChild(messageElement);
        chatBox.scrollTop = chatBox.scrollHeight;
        return messageElement.querySelector("span"); // Return text element for updates
    }
});

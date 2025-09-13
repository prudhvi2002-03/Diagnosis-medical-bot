document.getElementById('chat-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    const userInput = document.getElementById('user-input');
    const messageText = userInput.value.trim();

    if (messageText === '') return;

    // Display user's message
    displayMessage(messageText, 'user-message');
    userInput.value = '';

    // Show a loading message
    const loadingMessage = displayMessage('...', 'bot-message');

    try {
        const response = await fetch('http://127.0.0.1:8000/chat/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message: messageText })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        
        // Remove the loading message and display the bot's response
        loadingMessage.remove();
        displayMessage(data.response, 'bot-message');

    } catch (error) {
        console.error('Error fetching from API:', error);
        loadingMessage.remove();
        displayMessage('Sorry, something went wrong. Please try again.', 'bot-message');
    }
});

function displayMessage(text, className) {
    const messagesDiv = document.getElementById('messages');
    const messageElement = document.createElement('div');
    messageElement.textContent = text;
    messageElement.className = className;
    messagesDiv.appendChild(messageElement);
    messagesDiv.scrollTop = messagesDiv.scrollHeight; // Auto-scroll to the latest message
    return messageElement;
}
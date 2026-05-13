console.log("S R Classes Website Loaded");

/* Animated Counter */

const counters = document.querySelectorAll('.counter');

counters.forEach(counter => {

    counter.innerText = '0';

    const updateCounter = () => {

        const target = +counter.getAttribute('data-target');

        const current = +counter.innerText;

        const increment = target / 100;

        if(current < target){

            counter.innerText = `${Math.ceil(current + increment)}`;

            setTimeout(updateCounter, 30);

        } else {

            counter.innerText = target;

        }

    };

    updateCounter();

});

/* AI CHATBOT */

/* Toggle Chatbot */

function toggleChatbot(){

    const chatbot = document.getElementById('chatbot');

    if(chatbot.style.display === 'flex'){

        chatbot.style.display = 'none';

    } else {

        chatbot.style.display = 'flex';
    }
}

async function sendMessage(){

    const input = document.getElementById('user-input');

    const message = input.value;

    if(message.trim() === ''){
        return;
    }

    const chatBox = document.getElementById('chat-box');

    // USER MESSAGE

    const userDiv = document.createElement('div');

    userDiv.classList.add('user-message');

    userDiv.innerText = message;

    chatBox.appendChild(userDiv);

    // CLEAR INPUT

    input.value = '';

    // SEND TO FLASK

    const response = await fetch('/chatbot', {

        method: 'POST',

        headers: {
            'Content-Type': 'application/json'
        },

        body: JSON.stringify({
            message: message
        })

    });

    const data = await response.json();

    // BOT MESSAGE

    const botDiv = document.createElement('div');

    botDiv.classList.add('bot-message');

    botDiv.innerText = data.reply;

    chatBox.appendChild(botDiv);

    // AUTO SCROLL

    chatBox.scrollTop = chatBox.scrollHeight;
}


// =========================
// MOBILE NAVBAR
// =========================

const menuToggle =
    document.querySelector(".menu-toggle");

const navLinks =
    document.querySelector(".nav-links");

menuToggle.addEventListener("click", () => {

    navLinks.classList.toggle("active");

});
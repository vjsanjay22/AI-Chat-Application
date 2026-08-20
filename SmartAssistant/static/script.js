/* ---------------- SIGNUP VALIDATION ---------------- */
const signupForm = document.querySelector("#signupForm");
if (signupForm) {
    signupForm.addEventListener("submit", function (e) {
        let email = document.querySelector('input[name="email"]').value.trim().toLowerCase();
        let password = document.querySelector("#password").value;
        let confirm = document.querySelector("#confirm").value;

        // Gmail validation
        let emailParts = email.split('@');
        if (emailParts.length !== 2 || emailParts[0] === "" || emailParts[1] !== "gmail.com") {
            alert("Enter valid email ID");
            e.preventDefault();
            return;
        }

        // Password strength validation
        if (password.length < 8) {
            alert("Minimum 8 characters required");
            e.preventDefault();
            return;
        }

        if (password !== confirm) {
            alert("Passwords do not match");
            e.preventDefault();
            return;
        }
    });
}

/* ---------------- AJAX CHAT LOGIC ---------------- */
const chatForm = document.getElementById("chatForm");
const chatArea = document.getElementById("chatArea");
const questionInput = document.getElementById("questionInput");
const loadingIndicator = document.getElementById("loadingIndicator");
const fileInput = document.getElementById("fileInput");
const filePreview = document.getElementById("filePreview");
const fileNameDisplay = document.getElementById("fileNameDisplay");
const removeFile = document.getElementById("removeFile");

if (fileInput) {
    fileInput.addEventListener("change", function () {
        if (this.files && this.files[0]) {
            fileNameDisplay.textContent = this.files[0].name;
            filePreview.style.display = "block";
        }
    });

    removeFile.addEventListener("click", function () {
        fileInput.value = "";
        filePreview.style.display = "none";
    });
}

if (chatForm) {
    chatForm.addEventListener("submit", async function (e) {
        e.preventDefault();

        const question = questionInput.value.trim();
        const file = fileInput.files[0];
        if (!question && !file) return;

        // Clear input and show loading
        questionInput.value = "";
        fileInput.value = "";
        filePreview.style.display = "none";
        loadingIndicator.style.display = "block";

        // Append user message immediately
        appendMessage(question, 'user-message', file);
        scrollToBottom();

        const formData = new FormData(chatForm);
        if (question) formData.set("question", question);
        if (file) formData.set("file", file);

        try {
            const response = await fetch(chatForm.action, {
                method: "POST",
                body: formData,
                headers: {
                    "X-Requested-With": "XMLHttpRequest",
                }
            });

            const data = await response.json();

            if (data.status === "success") {
                appendMessage(data.answer, 'ai-message');
            } else {
                appendMessage("Sorry, something went wrong.", 'ai-message');
            }
        } catch (error) {
            console.error("Error:", error);
            appendMessage("Connection error. Please try again.", 'ai-message');
        } finally {
            loadingIndicator.style.display = "none";
            scrollToBottom();
        }
    });
}

function appendMessage(content, className, file = null) {
    const msgDiv = document.createElement("div");
    msgDiv.className = className;
    
    let html = `<div>${content}</div>`;
    
    if (file && className === 'user-message') {
        const isImage = file.type.startsWith('image/');
        if (isImage) {
            const url = URL.createObjectURL(file);
            html += `<div class="file-attachment"><img src="${url}" class="chat-image"></div>`;
        } else {
            html += `<div class="file-attachment"><span class="file-link">📄 ${file.name}</span></div>`;
        }
    }
    
    msgDiv.innerHTML = html;
    chatArea.appendChild(msgDiv);
}

function scrollToBottom() {
    chatArea.scrollTop = chatArea.scrollHeight;
}

// Initial scroll
window.onload = function() {
    scrollToBottom();
    
    // Auto-hide alerts after 4 seconds
    const alerts = document.querySelectorAll(".alert");
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.animation = "fadeOut 0.5s ease-out forwards";
            setTimeout(() => alert.remove(), 500);
        }, 4000);
    });
};
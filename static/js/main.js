function openLogin() {

    document.getElementById("login").style.display = "block";

    document.getElementById("overlay").style.display = "block";
}

function closeLogin() {

    document.getElementById("login").style.display = "none";

    document.getElementById("overlay").style.display = "none";
}

function openRegister() {

    document.getElementById("login").style.display = "none";

    document.getElementById("register").style.display = "block";

    document.getElementById("overlay").style.display = "block";
}

function closeRegister() {

    document.getElementById("register").style.display = "none";

    document.getElementById("overlay").style.display = "none";
}
function showToast(message,type="info"){

    const toast=document.getElementById("toast");

    toast.className="toast "+type;

    toast.textContent=message;

    toast.classList.add("show");

    setTimeout(()=>{
        toast.classList.remove("show");
    },3000);

}
const passwordInput = document.getElementById("password");

if (passwordInput) {

    passwordInput.addEventListener("input", function () {

        const password = passwordInput.value;

        const strengthBox = document.getElementById("password-strength");

        let score = 0;

        if (password.length >= 8) score++;

        if (/[A-Z]/.test(password)) score++;

        if (/[a-z]/.test(password)) score++;

        if (/[0-9]/.test(password)) score++;

        if (/[!@#$%^&*(),.?":{}|<>]/.test(password)) score++;

        if (password.length === 0) {

            strengthBox.innerHTML = "";

            return;
        }

        if (score <= 2) {

            strengthBox.innerHTML = "🔴 Weak Password";

            strengthBox.style.color = "#dc2626";

        } else if (score === 3 || score === 4) {

            strengthBox.innerHTML = "🟡 Medium Password";

            strengthBox.style.color = "#d97706";

        } else {

            strengthBox.innerHTML = "🟢 Strong Password";

            strengthBox.style.color = "#15803d";
        }

    });

}
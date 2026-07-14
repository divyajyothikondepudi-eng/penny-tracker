// ================= SIDEBAR TOGGLE =================

function toggleSidebar(){

    let sidebar = document.getElementById("sidebar");

    if(window.innerWidth <= 768){

        sidebar.classList.toggle("closed");

    }else{

        let content = document.getElementById("content");

        sidebar.classList.toggle("closed");
        content.classList.toggle("expanded");

    }
}
function toggleProfileDropdown(){

    let dropdown =
        document.getElementById("profileDropdown");

    if(dropdown.style.display === "block"){

        dropdown.style.display = "none";
    }

    else{

        dropdown.style.display = "block";
    }
}
function openProfilePopup(){

    document.getElementById(
        "profilePopup"
    ).style.display = "flex";

    document.getElementById(
        "profileDropdown"
    ).style.display = "none";
}

function closeProfilePopup(){

    document.getElementById(
        "profilePopup"
    ).style.display = "none";
}
function openSettingsPopup(){

    document.getElementById("settingsPopup").style.display = "flex";

    document.getElementById("profileDropdown").style.display = "none";

    sessionStorage.setItem("settingsPopupOpen","true");
}

function closeSettingsPopup(){

    document.getElementById("settingsPopup").style.display = "none";

    sessionStorage.removeItem("settingsPopupOpen");
}
function showSettingsTab(tab){

    document.getElementById(
        "notificationsTab"
    ).style.display = "none";

    document.getElementById(
        "appearanceTab"
    ).style.display = "none";

    document.getElementById(
        "securityTab"
    ).style.display = "none";

    document.getElementById(
        tab + "Tab"
    ).style.display = "block";
}

const darkToggle = document.getElementById("darkModeToggle");

if(darkToggle){

    darkToggle.checked =
        localStorage.getItem("theme")==="dark";

    darkToggle.addEventListener("change",function(){

        if(this.checked){

            document.body.classList.add("dark-mode");

            localStorage.setItem("theme","dark");

        }

        else{

            document.body.classList.remove("dark-mode");

            localStorage.setItem("theme","light");

        }

    });

}
const profileImageInput =
document.getElementById(
    "profileImageInput"
);

if(profileImageInput){

    profileImageInput.addEventListener(
        "change",
        function(){

            if(this.files.length > 0){

                document.getElementById(
                    "uploadForm"
                ).submit();
            }
        }
    );
}

function openPhotoMenu(){

    document.getElementById("photoMenuPopup").style.display="flex";

}

function closePhotoMenu(){

    document.getElementById("photoMenuPopup").style.display="none";

}
const params = new URLSearchParams(window.location.search);

if (params.get("profile") === "1") {

    openProfilePopup();

    window.history.replaceState(
        {},
        document.title,
        window.location.pathname
    );

}

window.addEventListener("load",function(){

    if(window.innerWidth <= 768){

        document
            .getElementById("sidebar")
            .classList.add("closed");

    }

});





/* ===========================================
   CHANGE PASSWORD VALIDATION
=========================================== */

document.addEventListener("DOMContentLoaded", function () {

    const currentPassword = document.getElementById("current_password");
    const newPassword = document.getElementById("new_password");
    const confirmPassword = document.getElementById("confirm_password");

    const currentError = document.getElementById("current_password_error");
    const newError = document.getElementById("new_password_error");
    const confirmError = document.getElementById("confirm_password_error");

    if (!currentPassword || !newPassword || !confirmPassword) {
        return;
    }

    function validateNewPassword() {

        const password = newPassword.value;

        if (password.length === 0) {

            newError.textContent = "";
            return true;

        }

        if (password.length < 8) {

            newError.textContent = "Password must contain at least 8 characters.";
            return false;

        }

        if (!/[A-Z]/.test(password)) {

            newError.textContent = "Password must contain at least one uppercase letter.";
            return false;

        }

        if (!/[a-z]/.test(password)) {

            newError.textContent = "Password must contain at least one lowercase letter.";
            return false;

        }

        if (!/[0-9]/.test(password)) {

            newError.textContent = "Password must contain at least one number.";
            return false;

        }

        if (!/[!@#$%^&*(),.?":{}|<>_\-+=/\\[\]]/.test(password)) {

            newError.textContent = "Password must contain at least one special character.";
            return false;

        }

        newError.textContent = "";
        return true;

    }

    function validateConfirmPassword() {

        if (confirmPassword.value.length === 0) {

            confirmError.textContent = "";
            return true;

        }

        if (confirmPassword.value !== newPassword.value) {

            confirmError.textContent = "Passwords do not match.";
            return false;

        }

        confirmError.textContent = "";
        return true;

    }

    newPassword.addEventListener("input", function () {

        validateNewPassword();
        validateConfirmPassword();

    });

    confirmPassword.addEventListener("input", function () {

        validateConfirmPassword();

    });

    const form = newPassword.closest("form");

    form.addEventListener("submit", function (e) {

        let valid = true;

        if (!validateNewPassword()) {
            valid = false;
        }

        if (!validateConfirmPassword()) {
            valid = false;
        }

        if (!valid) {
            e.preventDefault();
        }

    });

});

document.addEventListener("DOMContentLoaded", function () {

    const hasCurrentError =
        document.getElementById("current_password_error")?.textContent.trim() !== "";

    const hasNewError =
        document.getElementById("new_password_error")?.textContent.trim() !== "";

    const hasConfirmError =
        document.getElementById("confirm_password_error")?.textContent.trim() !== "";

    if (hasCurrentError || hasNewError || hasConfirmError) {

        openSettingsPopup();

        showSettingsTab("security");

    }

});

function showToast(message, type = "info") {

    const toast = document.getElementById("toast");

    if (!toast) return;

    toast.className = "toast " + type;

    toast.textContent = message;

    toast.classList.add("show");

    setTimeout(function () {

        toast.classList.remove("show");

    }, 4000);

}
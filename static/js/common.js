// ================= SIDEBAR TOGGLE =================
function toggleSidebar(){

    let sidebar = document.getElementById("sidebar");
    let content = document.getElementById("content");

    sidebar.classList.toggle("closed");
    content.classList.toggle("expanded");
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

    document.getElementById(
        "settingsPopup"
    ).style.display = "flex";

    document.getElementById(
        "profileDropdown"
    ).style.display = "none";
}

function closeSettingsPopup(){

    document.getElementById(
        "settingsPopup"
    ).style.display = "none";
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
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
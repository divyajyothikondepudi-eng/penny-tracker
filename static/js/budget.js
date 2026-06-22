// =========================
// PROGRESS BAR
// =========================

document.addEventListener("DOMContentLoaded", function(){

    let bars = document.querySelectorAll(".progress-fill");

    bars.forEach(function(bar){

        let width = bar.getAttribute("data-width");

        if(width){
            bar.style.width = width + "%";
        }

    });

});


// =========================
// ADD BUDGET
// =========================

function openAddPopup(){

    document.getElementById("budgetPopup").style.display = "flex";

    document.getElementById("budgetForm").action = "/add_budget";

    document.getElementById("popupTitle").innerText = "Add Budget";

    document.getElementById("budgetId").value = "";

    document.getElementById("categoryField").value = "";

    document.getElementById("amountField").value = "";
}


// =========================
// EDIT BUDGET
// =========================

function openEditPopup(id, category, amount){

    document.getElementById("budgetPopup").style.display = "flex";

    document.getElementById("budgetForm").action = "/edit_budget";

    document.getElementById("popupTitle").innerText = "Edit Budget";

    document.getElementById("budgetId").value = id;

    document.getElementById("categoryField").value = category;

    document.getElementById("amountField").value = amount;
}


// =========================
// CLOSE POPUP
// =========================

function closePopup(){

    document.getElementById("budgetPopup").style.display = "none";
}


// =========================
// DELETE POPUP
// =========================

function openDeletePopup(id){

    document.getElementById("deletePopup").style.display = "flex";

    document.getElementById("deleteLink").href =
        "/delete_budget/" + id;
}

function closeDeletePopup(){

    document.getElementById("deletePopup").style.display = "none";
}
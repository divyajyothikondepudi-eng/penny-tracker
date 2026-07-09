
// ================= OPEN ADD POPUP =================
function openAddPopup(){

    const popup = document.getElementById("incomePopup");

    popup.classList.add("show");

    document.getElementById("incomeForm").action = "/add_income";

    document.getElementById("popupTitle").innerText = "Add Income";

    document.getElementById("incomeId").value = "";
    document.getElementById("amountField").value = "";
    document.getElementById("sourceField").value = "";
    document.getElementById("dateField").value = "";
    document.getElementById("descField").value = "";

    let today = new Date().toISOString().split('T')[0];
    document.getElementById("dateField").value = today;
}


// ================= OPEN EDIT POPUP =================
function openEditPopup(id, amount, source, date, description){

    const popup = document.getElementById("incomePopup");

    popup.classList.add("show");

    document.getElementById("incomeForm").action = "/edit_income";

    document.getElementById("popupTitle").innerText = "Edit Income";

    document.getElementById("incomeId").value = id;
    document.getElementById("amountField").value = amount;
    document.getElementById("sourceField").value = source;
    document.getElementById("dateField").value = date;
    document.getElementById("descField").value = description || "";
}


// ================= CLOSE POPUP =================
function closePopup(){

    document.getElementById("incomePopup").classList.remove("show");
}


// ================= DELETE POPUP =================
function openDeletePopup(id){

    document.getElementById("deletePopup").classList.add("show");

    document.getElementById("deleteLink").href = "/delete_income/" + id;
}

function closeDeletePopup(){

    document.getElementById("deletePopup").classList.remove("show");
}


// ================= VIEW MORE =================
function toggleViewMore(){

    let div = document.getElementById("moreRecords");

    if(div.style.display === "none" || div.style.display === ""){
        div.style.display = "block";
    } else {
        div.style.display = "none";
    }
}


document.getElementById("applyFilterBtn")
    .addEventListener("click", applyIncomeFilter);
// =====================================
// APPLY INCOME FILTER
// =====================================

function applyIncomeFilter(){

    let params = new URLSearchParams();

    const day = document.getElementById("dayPicker").value;

    const month = document.getElementById("monthPicker").value;

    const year = document.getElementById("yearPicker").value;

    const start = document.getElementById("startDate").value;

    const end = document.getElementById("endDate").value;

    const source = document.getElementById("extraPicker").value;

    // ----------------------------
    // Date Filters
    // ----------------------------

    if(start && end){

        params.append("start", start);
        params.append("end", end);

    }

    else if(day){

        params.append("day", day);

    }

    else if(month){

        params.append("month", month);

        if(year){

            params.append("year", year);

        }

    }

    else if(year){

        params.append("year", year);

    }

    // ----------------------------
    // Source
    // ----------------------------

    if(source){

        params.append("source", source);

    }

    window.location.href =
        "/income?" + params.toString();

}
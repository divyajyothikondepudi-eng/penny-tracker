function openAddPopup(){

    const popup = document.getElementById("expensePopup");
    popup.classList.add("show");

    document.getElementById("expenseForm").action = "/add_expense";

    document.getElementById("popupTitle").innerText = "Add Expense";

    document.getElementById("expenseId").value = "";
    document.getElementById("amountField").value = "";
    document.getElementById("categoryField").value = "";
    document.getElementById("dateField").value = "";
    document.getElementById("descField").value = "";

    let today = new Date().toISOString().split('T')[0];
    document.getElementById("dateField").value = today;
}

function openEditPopup(id, amount, category, date, description){

    const popup = document.getElementById("expensePopup");
    popup.classList.add("show");

    document.getElementById("expenseForm").action = "/edit_expense";

    document.getElementById("popupTitle").innerText = "Edit Expense";

    document.getElementById("expenseId").value = id;
    document.getElementById("amountField").value = amount;
    document.getElementById("categoryField").value = category;
    document.getElementById("dateField").value = date;
    document.getElementById("descField").value = description || "";
}

function closePopup(){
    document.getElementById("expensePopup").classList.remove("show");
}

function openDeletePopup(id){
    document.getElementById("deletePopup").classList.add("show");
    document.getElementById("deleteLink").href = "/delete_expense/" + id;
}

function closeDeletePopup(){
    document.getElementById("deletePopup").classList.remove("show");
}

function toggleViewMore(){
    let div = document.getElementById("moreRecords");
    div.style.display = (div.style.display === "block") ? "none" : "block";
}
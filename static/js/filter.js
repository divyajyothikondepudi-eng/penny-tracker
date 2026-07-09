// =====================================
// COMMON FILTER MODAL
// =====================================

const filterModal = document.getElementById("filterModal");

function openFilterModal(){

    filterModal.style.display = "flex";

}

function closeFilterModal(){

    filterModal.style.display = "none";

}

// Close when clicking outside

window.addEventListener("click", function(event){

    if(event.target === filterModal){

        closeFilterModal();

    }

});


// =====================================
// FILTER PANELS
// =====================================

const filterOptions =
document.querySelectorAll(
    "#filterModal .filter-option"
);

function showFilter(button,type){

    document.getElementById("dayFilter").style.display = "none";
    document.getElementById("monthFilter").style.display = "none";
    document.getElementById("yearFilter").style.display = "none";
    document.getElementById("customFilter").style.display = "none";
    document.getElementById("extraFilter").style.display = "none";

    filterOptions.forEach(btn =>
        btn.classList.remove("active")
    );

    button.classList.add("active");

    switch(type){

        case "day":

            document.getElementById("dayFilter").style.display = "block";
            break;

        case "month":

            document.getElementById("monthFilter").style.display = "block";
            break;

        case "year":

            document.getElementById("yearFilter").style.display = "block";
            break;

        case "custom":

            document.getElementById("customFilter").style.display = "block";
            break;

        case "extra":

            document.getElementById("extraFilter").style.display = "block";
            break;

    }

}


// =====================================
// YEAR DROPDOWN
// =====================================

const yearPicker = document.getElementById("yearPicker");

if (yearPicker) {

    const currentYear = new Date().getFullYear();

    const memberSince =
        parseInt(document.body.dataset.memberSince);

    yearPicker.innerHTML = "";

    for (let year = currentYear;
         year >= memberSince;
         year--) {

        const option = document.createElement("option");

        option.value = year;
        option.textContent = year;

        yearPicker.appendChild(option);
    }

}
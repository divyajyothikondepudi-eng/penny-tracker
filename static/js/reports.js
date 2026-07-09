console.log("Reports JS Loaded");

console.log("Labels:", pieLabels);
console.log("Values:", pieValues);

const canvas = document.getElementById("expensePieChart");

console.log("Canvas:", canvas);

if (canvas) {

    new Chart(canvas, {

        type: "pie",

        data: {

            labels: pieLabels,

            datasets: [{

                data: pieValues,

                backgroundColor: [

                    "#4F46E5",
                    "#10B981",
                    "#F59E0B",
                    "#EF4444",
                    "#8B5CF6",
                    "#06B6D4"

                ],

                borderWidth: 1

            }]
        },

        options: {

            responsive: true,

            plugins: {

                legend: {

                    position: "right"

                }

            }

        }

    });

}
const trendCanvas = document.getElementById("incomeExpenseChart");

if (trendCanvas) {

    new Chart(trendCanvas, {

        type: "bar",

        data: {

            labels: trendLabels,

            datasets: [

                {

                    label: "Income",

                    data: incomeValues,

                    backgroundColor: "#10B981"

                },

                {

                    label: "Expense",

                    data: expenseValues,

                    backgroundColor: "#EF4444"

                }

            ]

        },

        options: {

            responsive: true,

            plugins: {

                legend: {

                    position: "top"

                }

            }

        }

    });

}
// =====================================

// FILTER MODAL

// =====================================



const filterModal = document.getElementById("filterModal");



function openFilterModal(){



    filterModal.style.display = "flex";



}



function closeFilterModal(){



    filterModal.style.display = "none";



}



// Close when clicking outside



window.onclick = function(event){



    if(event.target === filterModal){



        closeFilterModal();



    }



}

// =====================================

// FILTER PANELS

// =====================================



const options = document.querySelectorAll(".filter-option");

function showFilter(button,type){

    document.getElementById("dayFilter").style.display="none";
    document.getElementById("monthFilter").style.display="none";
    document.getElementById("yearFilter").style.display="none";
    document.getElementById("customFilter").style.display="none";

    options.forEach(btn=>btn.classList.remove("active"));

    button.classList.add("active");

    if(type==="day"){

        document.getElementById("dayFilter").style.display="block";

    }

    else if(type==="month"){

        document.getElementById("monthFilter").style.display="block";

    }

    else if(type==="year"){

        document.getElementById("yearFilter").style.display="block";

    }

    else{

        document.getElementById("customFilter").style.display="block";

    }

}

// =====================================

// YEAR DROPDOWNS

// =====================================



const currentYear = new Date().getFullYear();



const yearPicker = document.getElementById("yearPicker");


// Temporary starting year

// Later Flask will send member_since



const memberSince = 2024;



for(let year=currentYear; year>=memberSince; year--){



    const option1=document.createElement("option");



    option1.value=year;



    option1.textContent=year;



    yearPicker.appendChild(option1);





}

// =====================================

// APPLY FILTER

// =====================================


function applyFilter(){

    let url = "/reports?";

    const day = document.getElementById("dayPicker").value;

    const month = document.getElementById("monthPicker").value;

    const year = document.getElementById("yearPicker").value;

    const start = document.getElementById("startDate").value;

    const end = document.getElementById("endDate").value;


    // Custom Range

    if(start && end){

        url += `start=${start}&end=${end}`;

    }

    // Day

    else if(day){

        url += `day=${day}`;

    }

    // Month

    // Month
    else if(month){

        url += `month=${month}`;

        if(year){

            url += `&year=${year}`;

    }

}

    // Year

    else if(year){

        url += `year=${year}`;

    }

    window.location.href = url;

}
/* =========================
   DOWNLOAD DROPDOWN
========================= */

function toggleDownloadMenu() {

    const menu = document.getElementById("downloadMenu");

    if (menu.style.display === "block") {

        menu.style.display = "none";

    } else {

        menu.style.display = "block";

    }

}
/* =========================
   CLOSE DOWNLOAD MENU
========================= */

window.addEventListener("click", function (event) {

    const dropdown = document.querySelector(".download-dropdown");

    const menu = document.getElementById("downloadMenu");

    if (!dropdown.contains(event.target)) {

        menu.style.display = "none";

    }

});
/* =========================
   DOWNLOAD EXCEL
========================= */
function downloadExcel(){

    window.location.href = "/download/excel" + window.location.search;

}

function downloadPDF(){

    window.location.href = "/download/pdf" + window.location.search;

}

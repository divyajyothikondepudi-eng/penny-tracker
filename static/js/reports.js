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
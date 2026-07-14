import tempfile
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from datetime import datetime

from matplotlib.ticker import FuncFormatter



# GET CHART DATA

def get_chart_data(

    cursor,

    income_where,
    expense_where,

    income_params,
    expense_params,

    filter_day,
    filter_month,
    filter_year

):

    # =====================
    # PIE CHART
    # =====================

    cursor.execute(f"""

        SELECT

            category,

            SUM(amount) AS total

        FROM expense

        WHERE {expense_where}

        GROUP BY category

        ORDER BY total DESC

    """, expense_params)

    pie_data = cursor.fetchall()

    pie_labels = []
    pie_values = []

    for row in pie_data:

        pie_labels.append(
            row["category"]
        )

        pie_values.append(
            row["total"]
        )

    # =====================
    # GROUPING
    # =====================

    if filter_year and not filter_month and not filter_day:

        group_by = "TO_CHAR(date,'YYYY-MM')"
        order_by = "TO_CHAR(date,'YYYY-MM')"

    else:

        group_by = "date"
        order_by = "date"

    # =====================
    # INCOME TREND
    # =====================

    cursor.execute(f"""

        SELECT

            {group_by} AS period,

            SUM(amount) AS total

        FROM income

        WHERE {income_where}

        GROUP BY {group_by}

        ORDER BY {order_by}

    """, income_params)

    income_data = cursor.fetchall()

    # =====================
    # EXPENSE TREND
    # =====================

    cursor.execute(f"""

        SELECT

            {group_by} AS period,

            SUM(amount) AS total

        FROM expense

        WHERE {expense_where}

        GROUP BY {group_by}

        ORDER BY {order_by}

    """, expense_params)

    expense_data = cursor.fetchall()

    income_dict = {}
    expense_dict = {}

    for row in income_data:

        income_dict[
            row["period"]
        ] = row["total"]

    for row in expense_data:

        expense_dict[
            row["period"]
        ] = row["total"]

    all_periods = sorted(

        list(

            set(income_dict.keys()) |

            set(expense_dict.keys())

        )

    )

    trend_labels = []
    income_values = []
    expense_values = []

    for period in all_periods:

        if filter_year and not filter_month and not filter_day:

            label = datetime.strptime(

                period,
                "%Y-%m"

            ).strftime("%b")

        else:

            label = datetime.strptime(

                str(period),
                "%Y-%m-%d"

            ).strftime("%d %b")

        trend_labels.append(label)

        income_values.append(

            income_dict.get(period, 0)

        )

        expense_values.append(

            expense_dict.get(period, 0)

        )

    return {

        "pie_labels": pie_labels,

        "pie_values": pie_values,

        "trend_labels": trend_labels,

        "income_values": income_values,

        "expense_values": expense_values

    }


# CREATE PIE CHART


def create_pie_chart(
    pie_labels,
    pie_values
):

    fig, ax = plt.subplots(figsize=(9, 6))

    # Show percentages only if slice >= 5%
    def autopct_format(percent):

        if percent >= 5:
            return f"{percent:.1f}%"

        return ""

    wedges, texts, autotexts = ax.pie(

        pie_values,

        autopct=autopct_format,

        startangle=90,

        pctdistance=0.72,

        colors=[
            "#4F46E5",  # Indigo
            "#10B981",  # Green
            "#F59E0B",  # Amber
            "#EF4444",  # Red
            "#8B5CF6",  # Purple
            "#06B6D4",  # Cyan
            "#EC4899",  # Pink
            "#84CC16"   # Lime
        ],

        wedgeprops={
            "edgecolor": "white",
            "linewidth": 1.5
        }

    )

    # Improve percentage labels
    for text in autotexts:

        text.set_fontsize(10)
        text.set_weight("bold")
        text.set_color("white")

    ax.set_title(
        "Category Breakdown",
        fontsize=15,
        weight="bold",
        pad=15
    )

    ax.legend(

        wedges,

        pie_labels,

        title="Categories",

        loc="center left",

        bbox_to_anchor=(1.02, 0.5),

        fontsize=10,

        title_fontsize=11,

        frameon=False

    )

    ax.axis("equal")

    plt.tight_layout()

    temp_file = tempfile.NamedTemporaryFile(

        delete=False,

        suffix=".png"

    )

    plt.savefig(

        temp_file.name,

        dpi=250,

        bbox_inches="tight"

    )

    plt.close(fig)

    return temp_file.name

# TREND GRAPHS


def create_trend_chart(
    trend_labels,
    income_values,
    expense_values
):

    fig, ax = plt.subplots(figsize=(11,4.8))

    # =====================
    # INCOME
    # =====================

    ax.plot(
        trend_labels,
        income_values,
        marker="o",
        markersize=8,
        linewidth=3,
        color="#10B981",
        label="Income"
    )

    # =====================
    # EXPENSE
    # =====================

    ax.plot(
        trend_labels,
        expense_values,
        marker="o",
        markersize=8,
        linewidth=3,
        color="#EF4444",
        label="Expense"
    )

    # =====================
    # TITLE
    # =====================

    ax.set_title("")

    # =====================
    # AXIS LABELS
    # =====================

    ax.set_xlabel(
        "Period",
        fontsize=11
    )

    ax.set_ylabel(
        "Amount (₹)",
        fontsize=11
    )

    # =====================
    # Y-AXIS FORMAT
    # =====================

    ax.yaxis.set_major_formatter(
        FuncFormatter(
            lambda x, pos: f"₹{int(x):,}"
        )
    )

    # =====================
    # GRID
    # =====================

    ax.grid(
    linestyle=":",
    linewidth=0.8,
    alpha=0.35
    )

    # =====================
    # LEGEND
    # =====================

    ax.legend(
    loc="upper right",
    frameon=True,
    fontsize=10
    )
    # =====================
    # X LABELS
    # =====================

    plt.xticks(
        rotation=35,
        ha="right"
    )

    plt.tight_layout(pad=2)

    # =====================
    # SAVE IMAGE
    # =====================

    temp_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".png"
    )

    plt.savefig(
        temp_file.name,
        dpi=250,
        bbox_inches="tight"
    )

    plt.close(fig)

    return temp_file.name
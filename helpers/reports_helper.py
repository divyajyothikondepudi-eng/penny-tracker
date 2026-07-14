from helpers.filter_helper import (
    build_reports_filter_conditions,
    get_reports_filter_label
)

from helpers.finance_helper import calculate_summary

from helpers.chart_helper import (
    get_chart_data,
    create_pie_chart,
    create_trend_chart
)

from database.db import get_db_connection


# REPORTS PAGE

def get_reports_data(user_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    (
        income_where,
        expense_where,
        budget_where,

        income_params,
        expense_params,
        budget_params,

        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end

    ) = build_reports_filter_conditions(user_id)

    # =========================
    # SUMMARY
    # =========================

    summary = calculate_summary(

        cursor,

        income_where,
        expense_where,
        budget_where,

        income_params,
        expense_params,
        budget_params

    )

    # =========================
    # FILTER LABEL
    # =========================

    current_filter = get_reports_filter_label(

        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end

    )

    # =========================
    # CHART DATA
    # =========================

    charts = get_chart_data(

        cursor,

        income_where,
        expense_where,

        income_params,
        expense_params,

        filter_day,
        filter_month,
        filter_year

    )

    # =========================
    # CREATE CHART IMAGES
    # =========================

    pie_chart = create_pie_chart(

        charts["pie_labels"],
        charts["pie_values"]

    )

    trend_chart = create_trend_chart(

        charts["trend_labels"],
        charts["income_values"],
        charts["expense_values"]

    )

    conn.close()

    return {

        **summary,

        **charts,

        "current_filter": current_filter,

        "pie_chart": pie_chart,

        "trend_chart": trend_chart

    }
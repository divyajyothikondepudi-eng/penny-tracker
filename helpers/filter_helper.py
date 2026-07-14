from flask import request
from datetime import datetime
from calendar import month_name



# INCOME FILTER CONDITIONS


def build_income_filter_conditions(user_id):

    filter_day = request.args.get("day")
    filter_month = request.args.get("month")
    filter_year = request.args.get("year")
    filter_start = request.args.get("start")
    filter_end = request.args.get("end")
    filter_source = request.args.get("source")

    current_year = datetime.now().year
    current_month = datetime.now().month

    conditions = ["user_id=%s"]
    params = [user_id]

    # ----------------------------
    # Date Filters
    # ----------------------------

    if filter_start and filter_end:

        conditions.append("date BETWEEN %s AND %s")
        params.extend([filter_start, filter_end])

    elif filter_day:

        conditions.append("date=%s")
        params.append(filter_day)

    elif filter_month:

        if not filter_year:
            filter_year = current_year

        conditions.append("EXTRACT(MONTH FROM date)=%s")
        conditions.append("EXTRACT(YEAR FROM date)=%s")

        params.append(int(filter_month))
        params.append(int(filter_year))

    elif filter_year:

        conditions.append("EXTRACT(YEAR FROM date)=%s")
        params.append(int(filter_year))

    else:

        conditions.append("EXTRACT(MONTH FROM date)=%s")
        conditions.append("EXTRACT(YEAR FROM date)=%s")

        params.append(current_month)
        params.append(current_year)

    # ----------------------------
    # Source Filter
    # ----------------------------

    if filter_source:

        conditions.append("source=%s")
        params.append(filter_source)

    where_clause = " AND ".join(conditions)

    return (

        where_clause,
        params,

        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end,
        filter_source

    )



# CURRENT FILTER LABEL


def get_income_filter_label(

    filter_day,
    filter_month,
    filter_year,
    filter_start,
    filter_end,
    filter_source

):

    current_year = datetime.now().year
    current_month = datetime.now().month

    if filter_start and filter_end:

        label = f"{filter_start} → {filter_end}"

    elif filter_day:

        label = filter_day

    elif filter_month:

        year = filter_year if filter_year else current_year

        label = f"{month_name[int(filter_month)]} {year}"

    elif filter_year:

        label = str(filter_year)

    else:

        label = f"{month_name[current_month]} {current_year}"

    if filter_source:

        label += f" • {filter_source}"

    return f"Showing: {label}"



# EXPENSE FILTERS


def build_expense_filter_conditions(user_id):

    filter_day = request.args.get("day")
    filter_month = request.args.get("month")
    filter_year = request.args.get("year")
    filter_start = request.args.get("start")
    filter_end = request.args.get("end")
    filter_category = request.args.get("category")

    current_year = datetime.now().year
    current_month = datetime.now().month

    conditions = ["user_id=%s"]
    params = [user_id]

    if filter_start and filter_end:

        conditions.append("date BETWEEN %s AND %s")
        params.extend([filter_start, filter_end])

    elif filter_day:

        conditions.append("date=%s")
        params.append(filter_day)

    elif filter_month:

        if not filter_year:
            filter_year = current_year

        conditions.append("EXTRACT(MONTH FROM date)=%s")
        conditions.append("EXTRACT(YEAR FROM date)=%s")

        params.append(int(filter_month))
        params.append(int(filter_year))

    elif filter_year:

        conditions.append("EXTRACT(YEAR FROM date)=%s")
        params.append(int(filter_year))

    else:

        conditions.append("EXTRACT(MONTH FROM date)=%s")
        conditions.append("EXTRACT(YEAR FROM date)=%s")

        params.append(current_month)
        params.append(current_year)

    if filter_category:

        conditions.append("category=%s")
        params.append(filter_category)

    where_clause = " AND ".join(conditions)

    return (

        where_clause,
        params,

        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end,
        filter_category

    )


# EXPENSE FILTER LABEL


def get_expense_filter_label(

    filter_day,
    filter_month,
    filter_year,
    filter_start,
    filter_end,
    filter_category

):

    current_year = datetime.now().year
    current_month = datetime.now().month

    if filter_start and filter_end:

        label = f"{filter_start} → {filter_end}"

    elif filter_day:

        label = filter_day

    elif filter_month:

        year = filter_year if filter_year else current_year

        label = f"{month_name[int(filter_month)]} {year}"

    elif filter_year:

        label = str(filter_year)

    else:

        label = f"{month_name[current_month]} {current_year}"

    if filter_category:

        label += f" • {filter_category}"

    return f"Showing: {label}"


# BUDGET FILTERS



def build_budget_filter_conditions(user_id):

    filter_day = request.args.get("day")
    filter_month = request.args.get("month")
    filter_year = request.args.get("year")
    filter_start = request.args.get("start")
    filter_end = request.args.get("end")

    current_year = datetime.now().year
    current_month = datetime.now().month

    conditions = ["user_id=%s"]
    params = [user_id]

    if filter_start and filter_end:

        start = datetime.strptime(filter_start, "%Y-%m-%d")
        end = datetime.strptime(filter_end, "%Y-%m-%d")

        conditions.append(
            "(budget_year > %s OR (budget_year=%s AND budget_month>=%s))"
        )

        params.extend([
            start.year,
            start.year,
            start.month
        ])

        conditions.append(
            "(budget_year < %s OR (budget_year=%s AND budget_month<=%s))"
        )

        params.extend([
            end.year,
            end.year,
            end.month
        ])

    elif filter_day:

        d = datetime.strptime(filter_day, "%Y-%m-%d")

        conditions.append("budget_month=%s")
        conditions.append("budget_year=%s")

        params.extend([
            d.month,
            d.year
        ])

    elif filter_month:

        if not filter_year:
            filter_year = current_year

        conditions.append("budget_month=%s")
        conditions.append("budget_year=%s")

        params.extend([
            int(filter_month),
            int(filter_year)
        ])

    elif filter_year:

        conditions.append("budget_year=%s")
        params.append(int(filter_year))

    else:

        conditions.append("budget_month=%s")
        conditions.append("budget_year=%s")

        params.extend([
            current_month,
            current_year
        ])

    return (
        " AND ".join(conditions),
        params,
        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end
    )

# FILTER LABEL

from calendar import month_name

def get_budget_filter_label(

    filter_day,
    filter_month,
    filter_year,
    filter_start,
    filter_end

):

    current_year = datetime.now().year
    current_month = datetime.now().month

    if filter_start and filter_end:

        label = f"{filter_start} → {filter_end}"

    elif filter_day:

        label = filter_day

    elif filter_month:

        year = filter_year if filter_year else current_year

        label = f"{month_name[int(filter_month)]} {year}"

    elif filter_year:

        label = str(filter_year)

    else:

        label = f"{month_name[current_month]} {current_year}"

    return f"Showing: {label}"


# REPORTS FILTERS

def build_reports_filter_conditions(user_id):

    filter_day = request.args.get("day")
    filter_month = request.args.get("month")
    filter_year = request.args.get("year")
    filter_start = request.args.get("start")
    filter_end = request.args.get("end")

    current_year = datetime.now().year
    current_month = datetime.now().month

    income_conditions = ["user_id=%s"]
    expense_conditions = ["user_id=%s"]
    budget_conditions = ["user_id=%s"]

    income_params = [user_id]
    expense_params = [user_id]
    budget_params = [user_id]

    # -----------------------
    # Custom Range
    # -----------------------

    if filter_start and filter_end:

        income_conditions.append("date BETWEEN %s AND %s")
        expense_conditions.append("date BETWEEN %s AND %s")

        income_params.extend([filter_start, filter_end])
        expense_params.extend([filter_start, filter_end])

        start = datetime.strptime(filter_start, "%Y-%m-%d")
        end = datetime.strptime(filter_end, "%Y-%m-%d")

        budget_conditions.append(
            "(budget_year > %s OR (budget_year=%s AND budget_month>=%s))"
        )

        budget_params.extend([
            start.year,
            start.year,
            start.month
        ])

        budget_conditions.append(
            "(budget_year < %s OR (budget_year=%s AND budget_month<=%s))"
        )

        budget_params.extend([
            end.year,
            end.year,
            end.month
        ])

    # -----------------------
    # Day
    # -----------------------

    elif filter_day:

        income_conditions.append("date=%s")
        expense_conditions.append("date=%s")

        income_params.append(filter_day)
        expense_params.append(filter_day)

        d = datetime.strptime(filter_day, "%Y-%m-%d")

        budget_conditions.append("budget_month=%s")
        budget_conditions.append("budget_year=%s")

        budget_params.extend([
            d.month,
            d.year
        ])

    # -----------------------
    # Month
    # -----------------------

    elif filter_month:

        if not filter_year:
            filter_year = current_year

        income_conditions.append("EXTRACT(MONTH FROM date)=%s")
        expense_conditions.append("EXTRACT(MONTH FROM date)=%s")

        income_conditions.append("EXTRACT(YEAR FROM date)=%s")
        expense_conditions.append("EXTRACT(YEAR FROM date)=%s")

        income_params.extend([
            int(filter_month),
            int(filter_year)
        ])

        expense_params.extend([
            int(filter_month),
            int(filter_year)
        ])

        budget_conditions.append("budget_month=%s")
        budget_conditions.append("budget_year=%s")

        budget_params.extend([
            int(filter_month),
            int(filter_year)
        ])

    # -----------------------
    # Year
    # -----------------------

    elif filter_year:

        income_conditions.append("EXTRACT(YEAR FROM date)=%s")
        expense_conditions.append("EXTRACT(YEAR FROM date)=%s")

        income_params.append(int(filter_year))
        expense_params.append(int(filter_year))

        budget_conditions.append("budget_year=%s")
        budget_params.append(int(filter_year))

    # -----------------------
    # Default Current Month
    # -----------------------

    else:

        income_conditions.append("EXTRACT(MONTH FROM date)=%s")
        expense_conditions.append("EXTRACT(MONTH FROM date)=%s")

        income_conditions.append("EXTRACT(YEAR FROM date)=%s")
        expense_conditions.append("EXTRACT(YEAR FROM date)=%s")

        income_params.extend([
            current_month,
            current_year
        ])

        expense_params.extend([
            current_month,
            current_year
        ])

        budget_conditions.append("budget_month=%s")
        budget_conditions.append("budget_year=%s")

        budget_params.extend([
            current_month,
            current_year
        ])

    return (

        " AND ".join(income_conditions),
        " AND ".join(expense_conditions),
        " AND ".join(budget_conditions),

        income_params,
        expense_params,
        budget_params,

        filter_day,
        filter_month,
        filter_year,
        filter_start,
        filter_end

    )
# REPORTS SHOWING LABEL

def get_reports_filter_label(

    filter_day,
    filter_month,
    filter_year,
    filter_start,
    filter_end

):

    current_year = datetime.now().year
    current_month = datetime.now().month

    if filter_start and filter_end:

        label = f"{filter_start} → {filter_end}"

    elif filter_day:

        label = filter_day

    elif filter_month:

        year = filter_year if filter_year else current_year

        label = f"{month_name[int(filter_month)]} {year}"

    elif filter_year:

        label = str(filter_year)

    else:

        label = f"{month_name[current_month]} {current_year}"

    return f"Showing: {label}"


# FILE NAME
from calendar import month_name
from datetime import datetime


def get_export_filename(
    filter_day,
    filter_month,
    filter_year,
    filter_start,
    filter_end,
    extension
):

    current_year = datetime.now().year
    current_month = datetime.now().month

    if filter_start and filter_end:

        return f"PennyTracker_{filter_start}_to_{filter_end}.{extension}"

    elif filter_day:

        return f"PennyTracker_{filter_day}.{extension}"

    elif filter_month:

        year = filter_year if filter_year else current_year

        return f"PennyTracker_{month_name[int(filter_month)]}{year}.{extension}"

    elif filter_year:

        return f"PennyTracker_{filter_year}.{extension}"

    return f"PennyTracker_{month_name[current_month]}{current_year}.{extension}"
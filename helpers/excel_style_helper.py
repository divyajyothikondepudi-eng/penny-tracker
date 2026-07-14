from openpyxl.styles import (
    Font,
    PatternFill,
    Alignment,
    Border,
    Side
)
from openpyxl.utils import get_column_letter

# STYLE HEADER

def style_table_header(sheet, cells):

    header_fill = PatternFill(
        fill_type="solid",
        start_color="2563EB",
        end_color="2563EB"
    )

    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )

    for cell in cells:

        sheet[cell].font = Font(
            bold=True,
            color="FFFFFF",
            size=11
        )

        sheet[cell].fill = header_fill

        sheet[cell].alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

        sheet[cell].border = thin_border

    header_row = sheet[cells[0]].row

    sheet.row_dimensions[header_row].height = 22

# PREPARE 
def prepare_worksheet(sheet):

    # Freeze Header
    sheet.freeze_panes = "A2"

    # Hide default Excel gridlines
    sheet.sheet_view.showGridLines = False

    # Default row height
    sheet.sheet_view.zoomScale = 100

# COLUMN
def set_column_widths(sheet, widths):

    for column, width in widths.items():

        sheet.column_dimensions[
            get_column_letter(column)
        ].width = width


# CURRENCY
def format_currency_column(
    sheet,
    column,
    start_row=2
):

    for row in range(
        start_row,
        sheet.max_row + 1
    ):

        sheet.cell(
            row=row,
            column=column
        ).number_format = '₹#,##0.00'

# BORDERS

def apply_table_borders(
    sheet,
    start_row=2
):

    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )

    for row in sheet.iter_rows(
        min_row=start_row,
        max_row=sheet.max_row,
        max_col=sheet.max_column
    ):

        for cell in row:

            cell.border = thin_border


# ALIGNMENT
from openpyxl.styles import Alignment

def set_column_alignment(
    sheet,
    center_columns=None,
    left_columns=None,
    right_columns=None,
    start_row=2
):

    center_columns = center_columns or []
    left_columns = left_columns or []
    right_columns = right_columns or []

    for row in range(start_row, sheet.max_row + 1):

        for column in center_columns:

            sheet.cell(
                row=row,
                column=column
            ).alignment = Alignment(
                horizontal="center",
                vertical="center"
            )

        for column in left_columns:

            sheet.cell(
                row=row,
                column=column
            ).alignment = Alignment(
                horizontal="left",
                vertical="top"
            )

        for column in right_columns:

            sheet.cell(
                row=row,
                column=column
            ).alignment = Alignment(
                horizontal="right",
                vertical="center"
            )

# WRAP TEXT

def wrap_text_column(
    sheet,
    column,
    start_row=2
):

    for row in range(start_row, sheet.max_row + 1):

        cell = sheet.cell(
            row=row,
            column=column
        )

        cell.alignment = Alignment(
            horizontal=cell.alignment.horizontal,
            vertical="top",
            wrap_text=True
        )


def style_report_title(sheet, cell):

    sheet[cell].font = Font(
        bold=True,
        size=18
    )

    sheet[cell].alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

def style_report_info(sheet):

    sheet["A2"].font = Font(
        italic=True,
        size=11
    )

    sheet["A3"].font = Font(
        italic=True,
        size=10
    )
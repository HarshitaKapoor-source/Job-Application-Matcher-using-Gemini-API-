import os
import json
import math
import zipfile
from xml.sax.saxutils import escape

try:
    from google import genai  # type: ignore[import-not-found]
    from google.genai import types  # type: ignore[import-not-found]
except ModuleNotFoundError as exc:
    raise ImportError(
        "Missing dependency 'google-genai'. Install it with: pip install google-genai"
    ) from exc


# Add your skills here
MY_SKILLS = "Python, SQL, Excel, pandas, basic machine learning"

# Connect to Gemini
MODEL = "gemini-3.5-flash-lite"
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


# Read all job descriptions from jobs.txt
def get_jobs():
    with open("jobs.txt", "r", encoding="utf-8") as file:
        jobs = file.read().split("=====")

    return [job.strip() for job in jobs if job.strip()]


# Save the job analysis in an Excel file
def save_report(rows):
    columns = ["title", "company", "required_skills", "missing_skills", "match_percent"]

    def numeric_value(value):
        try:
            number = float(value)
            return number if math.isfinite(number) else 0
        except (TypeError, ValueError):
            return 0

    rows = sorted(rows, key=lambda row: numeric_value(row.get("match_percent")), reverse=True)

    def column_name(index):
        name = ""
        while index:
            index, remainder = divmod(index - 1, 26)
            name = chr(65 + remainder) + name
        return name

    sheet_rows = []
    for row_number, values in enumerate([columns] + rows, start=1):
        cells = []
        for column_number, column in enumerate(columns, start=1):
            value = column if row_number == 1 else values.get(column, "")
            reference = f"{column_name(column_number)}{row_number}"
            if row_number > 1 and column == "match_percent":
                cells.append(f'<c r="{reference}"><v>{numeric_value(value)}</v></c>')
            else:
                safe_value = escape(str(value), {'"': "&quot;", "'": "&apos;"})
                cells.append(
                    f'<c r="{reference}" t="inlineStr"><is><t xml:space="preserve">'
                    f'{safe_value}</t></is></c>'
                )
        sheet_rows.append(f'<row r="{row_number}">{"".join(cells)}</row>')

    worksheet = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<sheetData>{"".join(sheet_rows)}</sheetData></worksheet>'
    )
    with zipfile.ZipFile("report.xlsx", "w", zipfile.ZIP_DEFLATED) as workbook:
        workbook.writestr(
            "[Content_Types].xml",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            '</Types>',
        )
        workbook.writestr(
            "_rels/.rels",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '</Relationships>',
        )
        workbook.writestr(
            "xl/workbook.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheets><sheet name="Report" sheetId="1" r:id="rId1"/></sheets></workbook>',
        )
        workbook.writestr(
            "xl/_rels/workbook.xml.rels",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
            '</Relationships>',
        )
        workbook.writestr("xl/worksheets/sheet1.xml", worksheet)

    return f"Saved {len(rows)} jobs to report.xlsx."


# Tell Gemini which Python functions it can use
tools = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="get_jobs",
                description="Read all job postings from jobs.txt.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={}
                )
            ),
            types.FunctionDeclaration(
                name="save_report",
                description="Save the job analysis rows in report.xlsx.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "rows": types.Schema(
                            type=types.Type.ARRAY,
                            items=types.Schema(
                                type=types.Type.OBJECT,
                                properties={
                                    "title": types.Schema(type=types.Type.STRING),
                                    "company": types.Schema(type=types.Type.STRING),
                                    "required_skills": types.Schema(type=types.Type.STRING),
                                    "missing_skills": types.Schema(type=types.Type.STRING),
                                    "match_percent": types.Schema(type=types.Type.NUMBER)
                                },
                                required=[
                                    "title",
                                    "company",
                                    "required_skills",
                                    "missing_skills",
                                    "match_percent"
                                ]
                            )
                        )
                    },
                    required=["rows"]
                )
            )
        ]
    )
]


# Ask Gemini to compare the job descriptions with your skills
prompt = f"""
My skills: {MY_SKILLS}

Read all job postings using get_jobs.
For every job, identify the title, company and required skills.
Compare the required skills with my skills.
List the skills I am missing.

Calculate match_percent using:
(number of matched required skills / total required skills) * 100.

If no required skills are found, use 0.

Save the results using save_report.
Include these fields:
title, company, required_skills, missing_skills, match_percent.

Analyse every job posting and do not skip any.
"""


# Gemini may ask the program to run one of the functions above.
chat = client.chats.create(
    model=MODEL,
    config=types.GenerateContentConfig(tools=tools)
)

response = chat.send_message(prompt)

while True:
    function_call = None

    # Check whether Gemini requested a function.
    for part in response.candidates[0].content.parts:
        if part.function_call:
            function_call = part.function_call
            break

    # If no function was requested, Gemini has finished.
    if function_call is None:
        print(response.text)
        break

    # Run the function requested by Gemini.
    if function_call.name == "get_jobs":
        result = get_jobs()

    elif function_call.name == "save_report":
        rows = function_call.args["rows"]
        result = save_report(rows)

    else:
        result = "Function not found."

    # Send the function result back to Gemini.
    response = chat.send_message(
        types.Part.from_function_response(
            name=function_call.name,
            response={"result": result}
        )
    )

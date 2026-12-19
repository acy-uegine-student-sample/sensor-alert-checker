import csv
import html
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
CSV_FILE = SCRIPT_DIR / "sensor_log.csv"
REPORT_FILE = SCRIPT_DIR / "report.html"
THRESHOLD = 58
BAR_BASE_TEMPERATURE = 45


def build_report(records, temperatures, highest_row, exceeded_count):
    """Create a self-contained HTML dashboard next to this script."""
    record_count = len(temperatures)
    average_temperature = (
        sum(temperatures) / record_count if record_count else None
    )

    if highest_row is None:
        highest_text = "기록 없음"
        highest_time = "-"
        highest_card = "기록 없음"
    else:
        highest_temperature = highest_row[1]
        highest_time = highest_row[0]
        highest_text = f"{highest_temperature:.1f}도"
        highest_card = f"{highest_temperature:.1f}도 · {highest_time}"

    chart_items = []
    table_rows = []
    chart_max_temperature = max(max(temperatures), THRESHOLD) if temperatures else THRESHOLD
    chart_range = max(1.0, chart_max_temperature - BAR_BASE_TEMPERATURE)
    threshold_position = (THRESHOLD - BAR_BASE_TEMPERATURE) / chart_range * 100
    threshold_line_top = 30 + (1 - threshold_position / 100) * 170

    for time, temperature in records:
        safe_time = html.escape(str(time), quote=True)
        safe_temperature = f"{temperature:.1f}"
        bar_height = max(0, min(100, (temperature - BAR_BASE_TEMPERATURE) / chart_range * 100))
        bar_class = "bar alert" if temperature > THRESHOLD else "bar"

        chart_items.append(
            f"""
            <div class="chart-item">
              <div class="bar-value">{safe_temperature}°</div>
              <div class="bar-area">
                <div class="{bar_class}" style="height: {bar_height:.1f}%"
                     title="{safe_time}: {safe_temperature}도"></div>
              </div>
              <div class="bar-time">{safe_time}</div>
            </div>
            """
        )

        status = (
            '<span class="status alert-text">경보</span>'
            if temperature > THRESHOLD
            else '<span class="status normal-text">정상</span>'
        )
        table_rows.append(
            f"<tr><td>{safe_time}</td><td>{safe_temperature}도</td>"
            f"<td>{status}</td></tr>"
        )

    average_text = (
        f"{average_temperature:.1f}도"
        if average_temperature is not None
        else "기록 없음"
    )
    chart_html = (
        "\n".join(chart_items)
        if chart_items
        else '<p class="empty">표시할 기록이 없습니다.</p>'
    )
    table_html = (
        "\n".join(table_rows)
        if table_rows
        else '<tr><td colspan="3" class="empty">표시할 기록이 없습니다.</td></tr>'
    )

    report = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>우리 공장 온도 관제판</title>
  <style>
    :root {{
      color-scheme: light;
      --blue: #2563eb;
      --blue-dark: #1e40af;
      --blue-light: #eff6ff;
      --red: #dc2626;
      --text: #172554;
      --muted: #64748b;
      --line: #e2e8f0;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 36px 20px 56px;
      background: #f8fafc;
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI",
                   "Malgun Gothic", sans-serif;
    }}
    main {{ max-width: 1100px; margin: 0 auto; }}
    header {{ margin-bottom: 28px; }}
    .eyebrow {{
      margin: 0 0 8px;
      color: var(--blue);
      font-size: 13px;
      font-weight: 700;
      letter-spacing: .08em;
    }}
    h1 {{ margin: 0; font-size: clamp(26px, 4vw, 36px); }}
    .subtitle {{ margin: 9px 0 0; color: var(--muted); }}
    .cards {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }}
    .card, .panel {{
      background: white;
      border: 1px solid var(--line);
      border-radius: 16px;
      box-shadow: 0 4px 14px rgba(15, 23, 42, .04);
    }}
    .card {{ padding: 20px; }}
    .card-label {{ color: var(--muted); font-size: 14px; }}
    .card-value {{
      margin-top: 12px;
      color: var(--blue-dark);
      font-size: clamp(21px, 2.5vw, 28px);
      font-weight: 750;
      overflow-wrap: anywhere;
    }}
    .card-value.small {{ font-size: clamp(17px, 2vw, 22px); }}
    .panel {{ padding: 24px; margin-bottom: 24px; }}
    h2 {{ margin: 0 0 20px; font-size: 20px; }}
    .chart {{
      display: flex;
      align-items: stretch;
      gap: 10px;
      position: relative;
      min-height: 245px;
      overflow-x: auto;
      padding: 8px 4px 0;
    }}
    .chart-item {{
      display: flex;
      flex: 1 0 58px;
      flex-direction: column;
      align-items: center;
      min-width: 0;
    }}
    .bar-value {{ margin-bottom: 8px; color: var(--muted); font-size: 12px; }}
    .bar-area {{
      display: flex;
      align-items: flex-end;
      justify-content: center;
      width: 100%;
      height: 170px;
      border-bottom: 1px solid var(--line);
      background: linear-gradient(to top, #f8fafc, #fff);
    }}
    .bar {{
      width: min(34px, 72%);
      min-height: 0;
      border-radius: 7px 7px 0 0;
      background: var(--blue);
    }}
    .bar.alert {{ background: var(--red); }}
    .threshold-line {{
      position: absolute;
      z-index: 2;
      left: 4px;
      right: 4px;
      height: 0;
      border-top: 2px dashed var(--red);
      pointer-events: none;
    }}
    .threshold-label {{
      position: absolute;
      top: -20px;
      right: 0;
      padding: 2px 6px;
      border-radius: 4px;
      background: white;
      color: var(--red);
      font-size: 11px;
      font-weight: 700;
    }}
    .bar-time {{ margin-top: 9px; color: var(--muted); font-size: 12px; }}
    .legend {{
      display: flex;
      gap: 18px;
      margin-top: 18px;
      color: var(--muted);
      font-size: 13px;
    }}
    .legend span {{ display: inline-flex; align-items: center; gap: 7px; }}
    .dot {{ width: 10px; height: 10px; border-radius: 3px; background: var(--blue); }}
    .dot.red {{ background: var(--red); }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; text-align: left; }}
    th, td {{ padding: 14px 12px; border-bottom: 1px solid var(--line); }}
    th {{ color: var(--muted); background: #f8fafc; font-size: 13px; }}
    tbody tr:last-child td {{ border-bottom: 0; }}
    .status {{ font-size: 13px; font-weight: 700; }}
    .alert-text {{ color: var(--red); }}
    .normal-text {{ color: var(--blue); }}
    .empty {{ padding: 24px; color: var(--muted); text-align: center; }}
    footer {{ color: var(--muted); font-size: 12px; text-align: right; }}
    @media (max-width: 760px) {{
      body {{ padding: 24px 14px 40px; }}
      .cards {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }}
      .card {{ padding: 16px; }}
      .panel {{ padding: 18px 14px; }}
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <p class="eyebrow">SENSOR MONITORING</p>
      <h1>우리 공장 온도 관제판</h1>
      <p class="subtitle">센서 온도 기록과 경보 현황을 한눈에 확인합니다.</p>
    </header>

    <section class="cards" aria-label="주요 현황">
      <article class="card">
        <div class="card-label">기록 수</div>
        <div class="card-value">{record_count}건</div>
      </article>
      <article class="card">
        <div class="card-label">평균 온도</div>
        <div class="card-value">{average_text}</div>
      </article>
      <article class="card">
        <div class="card-label">가장 높은 온도와 시간</div>
        <div class="card-value small">{html.escape(highest_card)}</div>
      </article>
      <article class="card">
        <div class="card-label">경보 수 · 58도 초과</div>
        <div class="card-value">{exceeded_count}건</div>
      </article>
    </section>

    <section class="panel">
      <h2>시간별 온도</h2>
      <div class="chart" role="img" aria-label="시간 순서별 온도 막대 그래프">
        {chart_html}
        <div class="threshold-line" style="top: {threshold_line_top:.1f}px">\n          <span class="threshold-label">58도 기준</span>\n        </div>
      </div>
      <div class="legend">
        <span><i class="dot"></i>정상 (58도 이하)</span>
        <span><i class="dot red"></i>경보 (58도 초과)</span>
      </div>
    </section>

    <section class="panel">
      <h2>전체 기록</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>시간</th><th>온도</th><th>상태</th></tr></thead>
          <tbody>{table_html}</tbody>
        </table>
      </div>
    </section>
    <footer>경보 기준: {THRESHOLD}도 초과</footer>
  </main>
</body>
</html>
"""
    Path(REPORT_FILE).write_text(report, encoding="utf-8")


def main():
    temperatures = []
    records = []
    highest_row = None
    exceeded_count = 0

    with open(CSV_FILE, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            temperature_text = row.get("온도", "")
            if temperature_text is None or not temperature_text.strip():
                continue

            temperature = float(temperature_text)
            temperatures.append(temperature)
            records.append((row["시간"], temperature))

            if highest_row is None or temperature > float(highest_row["온도"]):
                highest_row = row

            if temperature > THRESHOLD:
                exceeded_count += 1

    print("우리 공장 온도 관제판")

    record_count = len(temperatures)
    print(f"기록 수: {record_count}건")

    if record_count:
        average_temperature = sum(temperatures) / record_count
        print(f"평균 온도: {average_temperature:.1f}도")
        print(
            f"가장 높은 온도: {float(highest_row['온도']):.1f}도 "
            f"({highest_row['시간']})"
        )
    else:
        print("평균 온도: 기록 없음")
        print("가장 높은 온도: 기록 없음")

    print(f"기준값({THRESHOLD}도) 초과 횟수: {exceeded_count}회")

    sorted_records = sorted(records, key=lambda record: record[0])
    print("시간 온도 막대:")
    for time, temperature in sorted_records:
        bar_length = max(0, int(temperature) - BAR_BASE_TEMPERATURE)
        alert_label = " 경보" if temperature > THRESHOLD else ""
        print(f"{time} {temperature:.1f}도 {'■' * bar_length}{alert_label}")

    build_report(sorted_records, temperatures, (
        (highest_row["시간"], float(highest_row["온도"]))
        if highest_row is not None
        else None
    ), exceeded_count)


if __name__ == "__main__":
    main()

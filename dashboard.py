import csv

CSV_FILE = "sensor_log.csv"
THRESHOLD = 58
BAR_BASE_TEMPERATURE = 45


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

    print("시간 온도 막대:")
    for time, temperature in sorted(records, key=lambda record: record[0]):
        bar_length = max(0, int(temperature) - BAR_BASE_TEMPERATURE)
        alert_label = " 경보" if temperature > THRESHOLD else ""
        print(f"{time} {temperature:.1f}도 {'■' * bar_length}{alert_label}")


if __name__ == "__main__":
    main()

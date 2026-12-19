import csv

CSV_FILE = "sensor_log.csv"
THRESHOLD = 58
BAR_BASE_TEMPERATURE = 45


def main():
    records = []

    with open(CSV_FILE, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            temperature_text = row["온도"].strip()
            if not temperature_text:
                continue

            records.append((row["시간"], float(temperature_text)))

    temperatures = [temperature for _, temperature in records]
    record_count = len(records)

    print("창원 1공장 온도 상황실")

    if record_count:
        average_temperature = sum(temperatures) / record_count
        highest_time, highest_temperature = max(records, key=lambda record: record[1])
        exceeded_count = sum(temperature > THRESHOLD for temperature in temperatures)

        print(f"기록 수: {record_count}건")
        print(f"평균 온도: {average_temperature:.1f}도")
        print(f"가장 높은 온도: {highest_temperature:.1f}도 ({highest_time})")
        print(f"기준값({THRESHOLD}도) 초과 횟수: {exceeded_count}회")
    else:
        print("기록 수: 0건")
        print("평균 온도: 기록 없음")
        print("가장 높은 온도: 기록 없음")
        print(f"기준값({THRESHOLD}도) 초과 횟수: 0회")

    print("시간 온도 막대:")
    for time, temperature in sorted(records, key=lambda record: record[0]):
        bar_length = max(0, int(temperature) - BAR_BASE_TEMPERATURE)
        alert_label = " 경보" if temperature > THRESHOLD else ""
        print(f"{time} {temperature:.1f}도 {'■' * bar_length}{alert_label}")


if __name__ == "__main__":
    main()

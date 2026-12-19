import csv

CSV_FILE = "sensor_log.csv"
THRESHOLD = 58


def main():
    temperatures = []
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


if __name__ == "__main__":
    main()
